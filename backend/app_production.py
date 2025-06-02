from fastapi import FastAPI, HTTPException, Request, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, validator
from typing import List, Dict, Optional
import os
import googlemaps
import json
import re
from datetime import datetime, timedelta
from dotenv import load_dotenv
import httpx
import asyncio
from collections import defaultdict
import time
import redis
import hashlib
from functools import lru_cache

load_dotenv()

app = FastAPI(title="HeyPico AI Assistant", version="1.0.0")

# Security middleware
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["localhost", "127.0.0.1", os.getenv("ALLOWED_HOSTS", "*")]
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

# Initialize Redis for caching (optional)
try:
    redis_client = redis.Redis(host='redis', port=6379, decode_responses=True)
    redis_client.ping()
    CACHE_ENABLED = True
except:
    CACHE_ENABLED = False
    print("Redis not available, caching disabled")

# Initialize Google Maps client
gmaps = googlemaps.Client(
    key=os.getenv('GOOGLE_MAPS_API_KEY'),
    queries_per_second=10  # Rate limit for Google Maps API
)

class ChatRequest(BaseModel):
    message: str
    conversation_history: Optional[List[Dict]] = []
    
    @validator('message')
    def validate_message(cls, v):
        if not v or len(v.strip()) == 0:
            raise ValueError('Message cannot be empty')
        if len(v) > 500:
            raise ValueError('Message too long (max 500 characters)')
        return v.strip()

# Cache decorator
def cache_result(expiration=300):
    def decorator(func):
        async def wrapper(*args, **kwargs):
            if not CACHE_ENABLED:
                return await func(*args, **kwargs)
            
            # Create cache key
            cache_key = f"{func.__name__}:{hashlib.md5(str(args).encode()).hexdigest()}"
            
            # Try to get from cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)
            
            # Execute function
            result = await func(*args, **kwargs)
            
            # Store in cache
            redis_client.setex(cache_key, expiration, json.dumps(result))
            
            return result
        return wrapper
    return decorator

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error", "type": str(type(exc).__name__)}
    )

# Health check with detailed status
@app.get("/api/health")
async def health_check():
    health_status = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "services": {
            "google_maps": "connected" if gmaps else "disconnected",
            "cache": "enabled" if CACHE_ENABLED else "disabled",
            "ollama": "checking..."
        }
    }
    
    # Check Ollama
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{os.getenv('OLLAMA_BASE_URL')}/api/tags", timeout=2.0)
            health_status["services"]["ollama"] = "connected" if response.status_code == 200 else "error"
    except:
        health_status["services"]["ollama"] = "disconnected"
    
    return health_status

# The rest of the production code...
# [Include all the enhanced features like better error handling, caching, monitoring, etc.]