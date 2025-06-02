"""
title: Google Maps Integration
author: HeyPico
version: 0.1.0
"""

import requests
import json
from typing import List, Dict, Optional

class Tools:
    def __init__(self):
        self.maps_api_url = "http://maps-api:8000"
        
    def search_places(self, query: str) -> str:
        """
        Search for places using Google Maps and return formatted results with map link.
        
        :param query: Search query for places (e.g., "restoran sushi di Jakarta")
        :return: Formatted response with places and map visualization link
        """
        try:
            # Call our Maps API
            response = requests.post(
                f"{self.maps_api_url}/api/chat",
                json={"message": query},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                if data.get("locations"):
                    # Format response
                    result = f"Saya menemukan {len(data['locations'])} tempat untuk '{query}':\n\n"
                    
                    for i, loc in enumerate(data['locations'], 1):
                        result += f"{i}. **{loc['name']}**\n"
                        result += f"   📍 {loc['address']}\n"
                        if loc.get('rating'):
                            result += f"   ⭐ Rating: {loc['rating']}/5\n"
                        result += "\n"
                    
                    # Add map visualization link
                    map_url = f"http://localhost:8080?locations={json.dumps(data['locations'])}"
                    result += f"\n🗺️ [Lihat di Peta]({map_url})"
                    
                    return result
                else:
                    return f"Maaf, saya tidak menemukan tempat untuk '{query}'."
            else:
                return "Maaf, terjadi kesalahan saat mencari tempat."
                
        except Exception as e:
            return f"Error: {str(e)}"