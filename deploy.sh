#!/bin/bash

echo "🚀 Deploying HeyPico LLM Maps Application"
echo "========================================"

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Docker
if ! command_exists docker; then
    echo "❌ Docker is not installed. Installing..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
    rm get-docker.sh
fi

# Check Docker Compose
if ! command_exists docker-compose; then
    echo "❌ Docker Compose is not installed. Installing..."
    sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
    sudo chmod +x /usr/local/bin/docker-compose
fi

# Create necessary directories
echo "📁 Creating directories..."
mkdir -p backend frontend

# Check for .env file
if [ ! -f backend/.env ]; then
    echo "❌ backend/.env file not found!"
    echo "Creating from template..."
    cp .env.example backend/.env
    echo "⚠️  Please edit backend/.env with your API keys before continuing!"
    exit 1
fi

# Extract API key from env file
GOOGLE_MAPS_KEY=$(grep GOOGLE_MAPS_API_KEY backend/.env | cut -d '=' -f2)

# Update frontend with API key
echo "🔑 Updating frontend with Google Maps API key..."
sed -i "s/YOUR_GOOGLE_MAPS_API_KEY/${GOOGLE_MAPS_KEY}/g" frontend/index.html

# Build and start services
echo "🏗️  Building services..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for Ollama
echo "⏳ Waiting for Ollama to initialize..."
sleep 15

# Pull LLM model
echo "📥 Downloading Llama2 model..."
docker exec heypico-ollama ollama pull llama2

# Check if all services are running
echo "🔍 Checking service status..."
docker-compose ps

# Display access information
echo ""
echo "✅ Deployment Complete!"
echo "======================"
echo "🌐 Web Interface: http://localhost"
echo "🔌 API Endpoint: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/docs"
echo ""
echo "📊 Monitor logs: docker-compose logs -f"
echo "🛑 Stop services: docker-compose down"
echo ""
echo "💡 Test the application by asking about restaurants, cafes, or places to visit!"