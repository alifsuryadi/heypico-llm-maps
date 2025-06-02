import requests
import json

BASE_URL = "http://localhost:8000"

def test_health():
    response = requests.get(f"{BASE_URL}/api/health")
    print("Health Check:", response.json())

def test_chat():
    payload = {
        "message": "Cari restoran sushi terbaik di Jakarta Selatan"
    }
    response = requests.post(f"{BASE_URL}/api/chat", json=payload)
    print("Chat Response:", json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    test_health()
    test_chat()