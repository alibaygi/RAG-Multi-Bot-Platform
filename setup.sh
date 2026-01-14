#!/bin/bash

# Startup script for Full-Stack Agentic RAG Application

echo "🚀 Starting Full-Stack Agentic RAG Application"
echo "=============================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found!${NC}"
    echo "Please create a .env file with your configuration."
    echo "See .env.example for reference."
    exit 1
fi

# Start PostgreSQL with Docker
echo -e "\n${BLUE}📦 Starting PostgreSQL with pgvector...${NC}"
docker compose up -d

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL to be ready..."
sleep 5

# Check if pgvector extension is enabled
echo -e "\n${BLUE}🔧 Checking pgvector extension...${NC}"
CONTAINER_NAME=$(docker ps --filter "ancestor=pgvector/pgvector:pg17" --format "{{.Names}}" | head -n 1)

if [ -z "$CONTAINER_NAME" ]; then
    echo -e "${YELLOW}⚠️  Could not find PostgreSQL container${NC}"
else
    echo "Found container: $CONTAINER_NAME"
    docker exec -it $CONTAINER_NAME psql -U raguser -d ragdb -c "CREATE EXTENSION IF NOT EXISTS vector;" 2>/dev/null
    echo -e "${GREEN}✓ pgvector extension ready${NC}"
fi

# Check if virtual environment exists
if [ ! -d ".venv" ]; then
    echo -e "\n${YELLOW}⚠️  Virtual environment not found${NC}"
    echo -e "${BLUE}Creating virtual environment...${NC}"
    python3 -m venv .venv
fi

# Activate virtual environment and install dependencies
echo -e "\n${BLUE}📦 Installing Python dependencies...${NC}"
source .venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Install frontend dependencies
echo -e "\n${BLUE}📦 Installing frontend dependencies...${NC}"
cd frontend
if [ ! -d "node_modules" ]; then
    npm install
else
    echo "node_modules exists, skipping install"
fi
cd ..
echo -e "${GREEN}✓ Frontend dependencies installed${NC}"

# Instructions
echo -e "\n${GREEN}=============================================="
echo "✅ Setup Complete!"
echo "==============================================\n"
echo -e "${BLUE}Next steps:${NC}"
echo ""
echo -e "1. ${YELLOW}Activate the virtual environment:${NC}"
echo -e "   ${GREEN}source .venv/bin/activate${NC}"
echo ""
echo -e "2. ${YELLOW}Start the backend (in one terminal):${NC}"
echo -e "   ${GREEN}uvicorn backend.app:app --reload${NC}"
echo -e "   Backend will run at: ${BLUE}http://localhost:8000${NC}"
echo ""
echo -e "3. ${YELLOW}Start the frontend (in another terminal):${NC}"
echo -e "   ${GREEN}cd frontend && npm run dev${NC}"
echo -e "   Frontend will run at: ${BLUE}http://localhost:5173${NC}"
echo ""
echo -e "4. ${YELLOW}Open your browser:${NC}"
echo -e "   ${BLUE}http://localhost:5173${NC}"
echo ""
echo -e "📖 See ${BLUE}FULLSTACK_README.md${NC} for detailed documentation"
echo ""
