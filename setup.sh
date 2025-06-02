#!/bin/bash

echo "🚀 HeyPico LLM Maps Setup Script"
echo "================================"

# Check prerequisites
command -v docker >/dev/null 2>&1 || { echo "❌ Docker required but not installed. Aborting." >&2; exit 1; }
command -v docker-compose >/dev/null 2>&1 || { echo "❌ Docker Compose required but not installed. Aborting." >&2; exit 1; }

# Create directories
echo "📁 Creating project structure..."
mkdir -p backend frontend

# Check if .env exists
if [ ! -f backend/.env ]; then
    echo "⚠️  Please create backend/.env file with your API keys!"
    echo "   GOOGLE_MAPS_API_KEY=your_key_here"
    echo "   OLLAMA_BASE_URL=http://ollama:11434"
    exit 1
fi

# Update Google Maps API key in HTML
read -p "Enter your Google Maps API Key: " MAPS_KEY
sed -i "s/YOUR_GOOGLE_MAPS_API_KEY/$MAPS_KEY/g" frontend/index.html

# Pull and run Ollama
echo "🤖 Setting up Ollama..."
docker-compose up -d ollama

# Wait for Ollama to be ready
echo "⏳ Waiting for Ollama to start..."
sleep 10

# Pull a model
echo "📥 Pulling Llama2 model (this may take a while)..."
docker exec heypico-ollama ollama pull llama2

# Start all services
echo "🚀 Starting all services..."
docker-compose up -d

echo "✅ Setup complete!"
echo ""
echo "📌 Access points:"
echo "   - Web Interface: http://localhost"
echo "   - API: http://localhost:8000"
echo "   - API Docs: http://localhost:8000/docs"
echo ""
echo "🔍 Check logs with: docker-compose logs -f"