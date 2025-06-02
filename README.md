# HeyPico AI - Local LLM with Google Maps Integration

## Overview

A local AI assistant that can help users find places and display them on Google Maps. Built with FastAPI, Ollama, and Google Maps API.

## Features

- ✅ Local LLM using Ollama
- ✅ Google Maps integration
- ✅ Real-time place search
- ✅ Interactive map display
- ✅ Directions to locations
- ✅ Rate limiting for API security
- ✅ Modern responsive UI

## Architecture

- **Backend**: Python FastAPI
- **LLM**: Ollama (Llama2)
- **Maps**: Google Maps API
- **Frontend**: Vanilla JavaScript
- **Deployment**: Docker Compose

## Security Best Practices Implemented

1. **API Key Security**: Keys stored in environment variables
2. **Rate Limiting**: 60 requests per minute per IP
3. **CORS Configuration**: Properly configured
4. **Input Validation**: Using Pydantic models
5. **Error Handling**: Comprehensive error handling

## Quick Start

```bash
# Clone repository
git clone https://github.com/alifsuryadi/heypico-llm-maps
cd heypico-llm-maps

# Setup environment
cd backend
copy .env.example .env
cd ..

cd frontend
copy .env.js.example .env.js
cd ..
# Edit backend/.env with your API keys

# Run setup script
chmod +x setup.sh
./setup.sh

# Or manually with Docker Compose
docker-compose up -d
```

## Usage Examples

- "Cari restoran sushi terbaik di Jakarta"
- "Tempat makan seafood di BSD"
- "Kafe aesthetic di Bandung"
- "Hotel dekat Monas"
- "Wisata alam di Bogor"

## API Endpoints

- `POST /api/chat` - Main chat endpoint
- `GET /api/health` - Health check
- `GET /api/directions/{place_id}` - Get directions URL

## Configuration

Edit `backend/.env`:

```env
GOOGLE_MAPS_API_KEY=your_google_maps_api_key
OLLAMA_BASE_URL=http://ollama:11434
RATE_LIMIT_PER_MINUTE=60
```

## Development

### Prerequisites

1. Install Ollama
   > (if you don't have Ollama)

- Windows: https://ollama.ai/download/windows

- macOS: brew install ollama

- Linux: curl -fsSL https://ollama.ai/install.sh | sh

> Pull model
>
> ```
> ollama pull llama2
> ```

2. Install Open WebUI (optional)

```
pip install open-webui
open-webui serve
```

### Run locally without Docker

```
cd backend
copy .env.example .env
pip install -r requirements.txt
uvicorn app:app --reload
```

### Run frontend

```
cd frontend
copy .env.js.example .env.js
python -m http.server 8081
```

## Testing

### Run API tests

```
python test_api.py
```

### Check logs

```
docker-compose logs -f backend
```

## Troubleshooting

- Ollama not responding: Check if model is downloaded

```
docker exec heypico-ollama ollama list
```

- Google Maps not loading: Verify API key and enabled APIs

- Rate limit errors: Adjust RATE_LIMIT_PER_MINUTE in `.env`
