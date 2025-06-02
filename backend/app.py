from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Dict, Optional
import os
import googlemaps
import json
import re
from datetime import datetime
from dotenv import load_dotenv
import httpx
import asyncio
from collections import defaultdict
import time

load_dotenv()

app = FastAPI()

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Google Maps client
gmaps = googlemaps.Client(key=os.getenv('GOOGLE_MAPS_API_KEY'))

# Rate limiting
rate_limit_storage = defaultdict(list)
RATE_LIMIT = int(os.getenv('RATE_LIMIT_PER_MINUTE', 60))

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[Dict]] = []

class LocationInfo(BaseModel):
    name: str
    address: str
    lat: float
    lng: float
    place_id: str
    rating: Optional[float] = None
    price_level: Optional[int] = None
    opening_hours: Optional[Dict] = None

class ChatResponse(BaseModel):
    message: str
    locations: Optional[List[LocationInfo]] = []
    map_center: Optional[Dict[str, float]] = None

def check_rate_limit(ip: str) -> bool:
    """Simple rate limiting implementation"""
    current_time = time.time()
    minute_ago = current_time - 60
    
    # Clean old entries
    rate_limit_storage[ip] = [
        timestamp for timestamp in rate_limit_storage[ip] 
        if timestamp > minute_ago
    ]
    
    if len(rate_limit_storage[ip]) >= RATE_LIMIT:
        return False
    
    rate_limit_storage[ip].append(current_time)
    return True

def extract_location_intent(message: str) -> Dict:
    """Extract location search intent from user message"""
    location_keywords = [
        'restoran', 'restaurant', 'kafe', 'cafe', 'coffee',
        'makan', 'eat', 'food', 'kuliner',
        'hotel', 'penginapan', 'stay',
        'wisata', 'tourist', 'attraction', 'tempat',
        'mall', 'shopping', 'belanja',
        'gym', 'fitness', 'olahraga',
        'rumah sakit', 'hospital', 'klinik', 'clinic'
    ]
    
    # Check if message contains location intent
    message_lower = message.lower()
    for keyword in location_keywords:
        if keyword in message_lower:
            return {
                "has_location_intent": True,
                "keyword": keyword,
                "original_message": message
            }
    
    return {"has_location_intent": False}

async def query_ollama(prompt: str, model: str = "llama2:latest") -> str:
    """Query Ollama API with better error handling"""
    try:
        ollama_url = os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')
        
        async with httpx.AsyncClient() as client:
            # Check if Ollama is running first
            try:
                health = await client.get(f"{ollama_url}/api/tags", timeout=2.0)
                if health.status_code != 200:
                    raise Exception("Ollama not ready")
            except:
                print("Ollama not running, using fallback")
                return get_fallback_response(prompt)
            
            # Try to generate response
            response = await client.post(
                f"{ollama_url}/api/generate",
                json={
                    "model": model,  # Removed :latest
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "max_tokens": 500
                    }
                },
                timeout=30.0
            )
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", get_fallback_response(prompt))
            else:
                print(f"Ollama returned status {response.status_code}")
                return get_fallback_response(prompt)
                
    except Exception as e:
        print(f"Ollama error: {str(e)}")
        return get_fallback_response(prompt)

def get_fallback_response(prompt: str) -> str:
    """Provide context-aware fallback responses"""
    prompt_lower = prompt.lower()
    
    if any(word in prompt_lower for word in ['restoran', 'restaurant', 'makan', 'food']):
        return "Berikut adalah restoran-restoran terbaik yang saya temukan. Semuanya memiliki rating tinggi dan ulasan positif dari pengunjung. Silakan pilih sesuai selera Anda!"
    elif any(word in prompt_lower for word in ['kafe', 'cafe', 'coffee']):
        return "Saya menemukan beberapa kafe populer di area ini. Ada yang cocok untuk bekerja, ada yang instagramable, dan ada yang terkenal dengan kopinya yang nikmat."
    elif any(word in prompt_lower for word in ['hotel', 'penginapan']):
        return "Ini adalah pilihan akomodasi terbaik di area tersebut. Perhatikan rating dan fasilitas yang ditawarkan sebelum memilih."
    elif any(word in prompt_lower for word in ['wisata', 'tourist']):
        return "Tempat-tempat wisata menarik ini sangat direkomendasikan. Jangan lupa cek jam buka dan tiket masuk ya!"
    else:
        return "Saya menemukan beberapa tempat menarik untuk Anda. Silakan lihat detailnya di peta dan pilih yang paling sesuai."
def search_places(query: str, location: str = "Jakarta") -> List[LocationInfo]:
    """Search places using Google Maps API"""
    try:
        # Set default location
        search_location = (-6.2088, 106.8456)  # Jakarta default
        
        # Geocode location if specified
        if location and location != "Jakarta":
            geocode_result = gmaps.geocode(location)
            if geocode_result:
                lat = geocode_result[0]['geometry']['location']['lat']
                lng = geocode_result[0]['geometry']['location']['lng']
                search_location = (lat, lng)
        
        # Search places - FIXED: using correct parameters
        places_result = gmaps.places(
            query=query,
            location=search_location,  # Changed from location_bias
            radius=10000,  # 10km radius
            language="id"
        )
        
        locations = []
        for place in places_result.get('results', [])[:5]:  # Limit to 5 results
            location_info = LocationInfo(
                name=place['name'],
                address=place.get('formatted_address', ''),
                lat=place['geometry']['location']['lat'],
                lng=place['geometry']['location']['lng'],
                place_id=place['place_id'],
                rating=place.get('rating'),
                price_level=place.get('price_level')
            )
            
            # Get additional details
            try:
                details = gmaps.place(place_id=place['place_id'])
                if details['result'].get('opening_hours'):
                    location_info.opening_hours = {
                        'open_now': details['result']['opening_hours'].get('open_now'),
                        'weekday_text': details['result']['opening_hours'].get('weekday_text', [])
                    }
            except:
                pass
                
            locations.append(location_info)
        
        return locations
    
    except Exception as e:
        print(f"Google Maps error: {e}")
        return []
    
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest, req: Request):
    """Main chat endpoint"""
    # Check rate limit
    client_ip = req.client.host
    if not check_rate_limit(client_ip):
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    
    # Extract location intent
    intent = extract_location_intent(request.message)
    
    locations = []
    map_center = None
    
    if intent["has_location_intent"]:
        # Search for places
        locations = search_places(request.message)
        
        if locations:
            # Calculate map center
            avg_lat = sum(loc.lat for loc in locations) / len(locations)
            avg_lng = sum(loc.lng for loc in locations) / len(locations)
            map_center = {"lat": avg_lat, "lng": avg_lng}
            
            # Create simpler prompt to avoid encoding issues
            location_list = []
            for loc in locations:
                if loc.rating:
                    location_list.append(f"{loc.name} (Rating: {loc.rating})")
                else:
                    location_list.append(loc.name)
            
            # Simpler prompt format
            prompt = f"User mencari: {request.message}\n\nTempat yang ditemukan:\n" + "\n".join(location_list) + "\n\nBerikan rekomendasi singkat."
            
            # Get LLM response
            llm_response = await query_ollama(prompt)
            
            return ChatResponse(
                message=llm_response,
                locations=locations,
                map_center=map_center
            )
    
    # Regular chat without location intent - also use simpler prompt
    simple_prompt = f"User: {request.message}\nAssistant:"
    llm_response = await query_ollama(simple_prompt)
    return ChatResponse(message=llm_response)

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "google_maps": "connected" if gmaps else "disconnected",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/directions/{place_id}")
async def get_directions(place_id: str):
    """Get Google Maps directions URL"""
    try:
        place = gmaps.place(place_id=place_id)
        if place['result']:
            name = place['result']['name']
            lat = place['result']['geometry']['location']['lat']
            lng = place['result']['geometry']['location']['lng']
            
            # Generate Google Maps URL
            maps_url = f"https://www.google.com/maps/dir/?api=1&destination={lat},{lng}&destination_place_id={place_id}"
            
            return {
                "url": maps_url,
                "name": name,
                "coordinates": {"lat": lat, "lng": lng}
            }
    except Exception as e:
        raise HTTPException(status_code=404, detail="Place not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
