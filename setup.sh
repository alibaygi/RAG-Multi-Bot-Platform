#!/bin/bash

# Startup script for RAG Multi-Bot Platform

echo "🤖 RAG Multi-Bot Platform - Setup"
echo "=============================================="

# Colors for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check if .env exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found!${NC}"
    echo "Please create a .env file with your configuration."
    echo "See README.md for reference."
    exit 1
fi

# Check if uv is installed
if ! command_exists uv; then
    echo -e "${YELLOW}⚠️  uv is not installed!${NC}"
    echo -e "${BLUE}Installing uv...${NC}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    echo -e "${GREEN}✓ uv installed${NC}"
    echo "Please restart your terminal or run: source $HOME/.cargo/env"
    exit 0
fi

echo -e "${GREEN}✓ uv $(uv --version) detected${NC}"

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

# Install Python dependencies with uv
echo -e "\n${BLUE}📦 Installing Python dependencies with uv...${NC}"
uv pip install -r requirements.txt
echo -e "${GREEN}✓ Python dependencies installed${NC}"

# Install admin dashboard dependencies
echo -e "\n${BLUE}📦 Installing admin dashboard dependencies...${NC}"
cd admin
if [ ! -d "node_modules" ]; then
    npm install
else
    echo "node_modules exists, skipping install"
fi
cd ..
echo -e "${GREEN}✓ Admin dashboard dependencies installed${NC}"

# Instructions
echo -e "\n${GREEN}=============================================="
echo "✅ Setup Complete!"
echo "==============================================\n"
echo -e "${BLUE}Next steps:${NC}"
echo ""
echo -e "1. ${YELLOW}Start the multi-bot backend (Terminal 1):${NC}"
echo -e "   ${GREEN}python main_multibot.py${NC}"
echo -e "   Backend will run at: ${BLUE}http://localhost:8000${NC}"
echo ""
echo -e "2. ${YELLOW}Start the admin dashboard (Terminal 2):${NC}"
echo -e "   ${GREEN}cd admin && npm run dev${NC}"
echo -e "   Dashboard will run at: ${BLUE}http://localhost:5174${NC}"
echo ""
echo -e "3. ${YELLOW}Login to admin dashboard:${NC}"
echo -e "   Username: ${GREEN}admin${NC}"
echo -e "   Password: ${GREEN}admin123${NC}"
echo ""
echo -e "4. ${YELLOW}Create your first bot and start chatting!${NC}"
echo ""
echo -e "📖 See ${BLUE}README.md${NC} for detailed documentation"
echo ""
