# 1. Clone/create the project

mkdir heypico-llm-maps && cd heypico-llm-maps

# 2. Create all files as shown above

# 3. Make setup script executable

chmod +x setup.sh

# 4. Create .env file with your API keys

echo "GOOGLE_MAPS_API_KEY=your_google_maps_key" > backend/.env
echo "OLLAMA_BASE_URL=http://ollama:11434" >> backend/.env
echo "RATE_LIMIT_PER_MINUTE=60" >> backend/.env

# 5. Run setup

./setup.sh

# 6. Alternative: Manual setup

docker-compose up -d
docker exec heypico-ollama ollama pull llama2

# 7. View logs

docker-compose logs -f

# 8. Stop services

docker-compose down
