# 🚀 Full-Stack Agentic RAG Application with Docling, LangChain & PostgreSQL

A complete full-stack application featuring a **FastAPI backend** and **React frontend** for intelligent document chat using RAG (Retrieval-Augmented Generation). Also includes a CLI interface for quick testing.

> **Quick Navigation:**  
> [🎯 Overview](#-overview) • [🚀 Quick Start](#-quick-start---full-stack-web-application) • [💻 CLI Mode](#-alternative-cli-mode-quick-testing) • [📡 API Endpoints](#-api-endpoints) • [🐛 Troubleshooting](#-troubleshooting) • [📚 Learn More](#-learn-more--resources)

## 📖 Overview

This application allows users to:
- 📤 **Upload documents** via beautiful web interface (PDF, DOCX, MD, HTML, TXT, MP3, WAV)
- 🤖 **Chat with documents** using AI-powered question answering
- 🔍 **Get intelligent answers** with source citations
- 📊 **Manage documents** and view database statistics
- 💻 **Use CLI mode** for quick document queries

**Tech Stack:**
- **Backend**: FastAPI + LangChain + PostgreSQL (pgvector)
- **Frontend**: React + Vite with modern UI
- **AI**: OpenAI GPT-4o-mini + text-embedding-3-small
- **Document Processing**: Docling (supports multiple formats including audio)

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   React     │────────▶│   FastAPI    │────────▶│  PostgreSQL │
│  Frontend   │  HTTP   │   Backend    │  SQL    │  + pgvector │
└─────────────┘         └──────────────┘         └─────────────┘
                              │
                              │
                        ┌─────▼──────┐
                        │  LangChain │
                        │   Agent    │
                        └─────┬──────┘
                              │
                        ┌─────▼──────┐
                        │  OpenAI    │
                        │  GPT-4o    │
                        └────────────┘
```

**Key Components:**
- **Docling**: Advanced document parser supporting multiple formats
- **LangChain**: Framework for building the agent and orchestrating RAG workflow
- **PostgreSQL + pgvector**: Vector database running in Docker
- **OpenAI**: Embeddings (text-embedding-3-small) and LLM (gpt-4o-mini)
- **FastAPI**: REST API backend with automatic documentation
- **React**: Modern, responsive frontend interface

## 📋 Prerequisites

- **Python**: 3.13 or higher
- **Node.js**: 18+ and npm (for frontend)
- **Docker**: For running PostgreSQL with pgvector
- **OpenAI API Key**: For embeddings and language model
- **Poetry** or **uv**: For dependency management (optional but recommended)

---

## 🚀 Quick Start - Full-Stack Web Application

### 1️⃣ Clone and Setup Environment

```bash
git clone <your-repo-url>
cd rag_langchain_docling_postgres
```

Create `.env` file:

```bash
# OpenAI Configuration
OPENAI_API_KEY="your-openai-api-key-here"

# Document Processing
RAW_DOCUMENTS_DIR="documents/raw"

# PostgreSQL Configuration
POSTGRES_USER=raguser
POSTGRES_PASSWORD=ragpass
POSTGRES_DB=ragdb
POSTGRES_PORT=5555

# Optional: LangSmith Tracing
LANGSMITH_TRACING=true
LANGSMITH_API_KEY="your-langsmith-key"
LANGSMITH_PROJECT="agentic-rag"
```

### 2️⃣ Start PostgreSQL Database

```bash
docker compose up -d
```

Enable pgvector extension:

```bash
docker exec -it <container_name> psql -U raguser -d ragdb -c "CREATE EXTENSION IF NOT EXISTS vector;"
```

Find `<container_name>` using `docker ps`.

### 3️⃣ Setup Python Environment

Create and activate virtual environment:

```bash
uv sync
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
# .venv\Scripts\activate  # On Windows
```

Install dependencies:

```bash
pip install -r requirements.txt
# or
uv sync
```

### 4️⃣ Start Backend Server

**Terminal 1 - Backend:**
```bash
uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: **http://localhost:8000**  
API documentation: **http://localhost:8000/docs**

### 5️⃣ Setup and Start Frontend

**Terminal 2 - Frontend:**
```bash
source .venv/bin/activate
cd frontend
npm install
npm run dev
```

Frontend will be available at: **http://localhost:5173**

### 6️⃣ Use the Application! 🎉

1. Open **http://localhost:5173** in your browser
2. Click the **Upload** button in the sidebar
3. Select documents (PDF, DOCX, MD, HTML, TXT, MP3, WAV)
4. Start chatting with your documents!

**Example Questions:**
- "What are the main topics discussed in these documents?"
- "Summarize the key findings"
- "What recommendations are made?"
- "Compare the information from different sources"

---

## 💻 Alternative: CLI Mode (Quick Testing)

If you prefer command-line interaction or want to test quickly without the web interface:

### 1. Process Documents (One-time)

```bash
python load_chunk_embed_ingest.py
# or
uv run load_chunk_embed_ingest.py
```

This will process all documents in `documents/raw/` and store them in the database.

### 2. Run CLI Chat Interface

```bash
python main.py
# or
uv run main.py
```

You'll see an interactive prompt:

```
============================================================
Welcome to the Agentic RAG Application!
============================================================
Ask questions about your financial documents and reports.
Type 'exit' or 'quit' to end the session.

Your question: What is the mission of the company?
```

---

## 📡 API Endpoints

The FastAPI backend provides the following REST endpoints:

### Health & Stats
- `GET /` - Health check
- `GET /health` - Detailed health status with database stats
- `GET /api/stats` - Database statistics (document count, chunks, etc.)

### Document Management
- `POST /api/upload` - Upload and process documents (multipart/form-data)
- `GET /api/documents` - List all uploaded documents
- `DELETE /api/documents/{filename}` - Delete a specific document

### Chat
- `POST /api/chat` - Send a message and get AI response with sources

**Interactive API Documentation:**
- Swagger UI: **http://localhost:8000/docs**
- ReDoc: **http://localhost:8000/redoc**

## � Troubleshooting

### Database Issues

**Connection Error / Password Authentication Failed:**
```bash
# Ensure you're using psycopg (v3), not psycopg2
pip install psycopg

# Check PostgreSQL is running
docker ps

# Verify connection string in .env
```

**Missing pgvector Extension:**
```bash
docker exec -it <container_name> psql -U raguser -d ragdb -c "CREATE EXTENSION vector;"
```

**Version Incompatibility:**
```bash
# Clean Docker volume and restart
docker-compose down -v
docker-compose up -d
```

### Backend Issues

**Port Already in Use (8000):**
```bash
# Change port when starting backend
uvicorn backend.app:app --port 8001

# Or edit backend/app.py
```

**Import Errors:**
```bash
# Make sure you're in the project root and venv is activated
source .venv/bin/activate
pip install -r requirements.txt
```

### Frontend Issues

**Port Already in Use (5173):**
```bash
# Edit frontend/vite.config.js and change the port
```

**CORS Errors:**
```bash
# Ensure backend CORS settings include frontend URL
# Check backend/app.py CORSMiddleware configuration
# Default: ["http://localhost:5173", "http://localhost:3000"]
```

**Module Not Found:**
```bash
cd frontend
npm install
```

### Document Processing Issues

**Files Not Processing:**
- Check file format is supported (PDF, DOCX, MD, HTML, TXT, MP3, WAV)
- Verify OpenAI API key is valid and has credits
- Check backend terminal for detailed error logs
- Ensure documents directory exists and is readable

**Audio Files Failing:**
- Requires FFmpeg for audio processing
- Install: `brew install ffmpeg` (macOS) or equivalent for your OS

---

## 🧪 Development & Testing

### Run in Development Mode

**Backend with auto-reload:**
```bash
uvicorn backend.app:app --reload
```

**Frontend with HMR (Hot Module Replacement):**
```bash
cd frontend
npm run dev
```

### Test the API

Use the interactive API docs:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Or use curl:
```bash
# Health check
curl http://localhost:8000/health

# Upload file
curl -X POST -F "files=@document.pdf" http://localhost:8000/api/upload

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is this about?"}'

# Get stats
curl http://localhost:8000/api/stats
```

### Learning Resources - Jupyter Notebooks

For step-by-step learning and experimentation:
- [part_one_docking_langchaindoc_postgres.ipynb](notebooks/part_one_docking_langchaindoc_postgres.ipynb) - Document processing pipeline
- [part_two_agentic_rag.ipynb](notebooks/part_two_agentic_rag.ipynb) - Agentic RAG implementation

---

## 🚀 Production Deployment

### Backend Deployment

```bash
# Install production server
pip install gunicorn

# Run with Gunicorn (4 workers)
gunicorn backend.app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Frontend Deployment

```bash
cd frontend
npm run build

# Serve the dist/ folder with nginx, Apache, or any static file server
```

### Environment Variables for Production

Update `.env` for production:
- Use strong, unique database passwords
- Set appropriate CORS origins (your frontend domain)
- Enable HTTPS
- Configure proper logging
- Set up monitoring and error tracking

### Docker Deployment (Optional)

Consider creating a multi-container Docker setup:
- Backend container (FastAPI)
- Frontend container (nginx serving static files)
- Database container (PostgreSQL with pgvector)
- Use docker-compose for orchestration

---

## 📁 Project Structure

```
rag_langchain_docling_postgres/
├── backend/
│   ├── __init__.py
│   ├── app.py              # FastAPI application with REST endpoints
│   └── services.py         # Business logic for processing & chat
├── frontend/
│   ├── src/
│   │   ├── App.jsx         # Main React component
│   │   ├── App.css         # Modern gradient UI styles
│   │   ├── main.jsx        # Entry point
│   │   └── index.css       # Global styles
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── README.md
├── documents/
│   ├── raw/                # Place initial documents here
│   └── uploads/            # User-uploaded files (via web UI)
├── notebooks/
│   ├── part_one_docking_langchaindoc_postgres.ipynb
│   └── part_two_agentic_rag.ipynb
├── agent.py                # LangChain agent configuration
├── tools.py                # RAG retrieval tool definition
├── load_chunk_embed_ingest.py  # Document processing pipeline
├── main.py                 # CLI interface
├── docker-compose.yml      # PostgreSQL + pgvector + Adminer
├── setup.sh                # Automated setup script
├── requirements.txt        # Python dependencies
├── pyproject.toml          # Project metadata & dependencies
├── .env                    # Environment variables (create from .env.example)
└── README.md               # This file
```

## 🔧 Configuration & Customization

### Backend Configuration

Edit `backend/app.py` to:
- **Change CORS origins**: Update `allow_origins` in CORSMiddleware
- **Modify API routes**: Add new endpoints or change existing ones
- **Adjust upload limits**: Configure max file size

### Frontend Configuration

Edit `frontend/vite.config.js` to:
- **Change proxy settings**: Point to different backend URL
- **Modify dev server port**: Change from default 5173

### Document Processing

Edit `load_chunk_embed_ingest.py` to:
```python
all_chunks = process_documents_to_langchain(
    documents_dir=raw_docs_dir,
    max_tokens=512  # Adjust chunk size (default: 512)
)
```

Or edit the HybridChunker configuration:
```python
chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=512,  # Adjust chunk size
    merge_peers=True  # Merge related chunks
)
```

### Retrieval Parameters

Modify the number of retrieved documents in `tools.py`:
```python
retrieved_docs = vectorstore.similarity_search(query, k=3)  # Change k value
```

### Database Connection

The vector store connection is configured using environment variables in `.env`:
```bash
CONNECTION_STRING = "postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@localhost:{POSTGRES_PORT}/{POSTGRES_DB}"
```

## 📝 Adding Your Own Documents

### Method 1: Web Interface (Recommended)

1. Open **http://localhost:5173**
2. Click the Upload button
3. Select your files
4. Documents are automatically processed and embedded

### Method 2: Place in Directory

1. Place documents (PDF, MD, DOCX, HTML, TXT, MP3, WAV) in `documents/raw/`
2. Ensure `RAW_DOCUMENTS_DIR` in `.env` points to the correct directory
3. Run the processing script:
   ```bash
   python load_chunk_embed_ingest.py
   # or
   uv run load_chunk_embed_ingest.py
   ```
4. Documents will be automatically parsed, chunked, embedded, and stored in PostgreSQL

## � Inspecting Your Vector Database

### Using Adminer Web Interface

Access the database console at [http://localhost:8080](http://localhost:8080) to:
- View all embedded document chunks
- Inspect metadata and vector embeddings
- Run custom SQL queries
- Verify data integrity

### Using SQL Queries

Connect via Adminer or psql and run:

```sql
-- Count total documents
SELECT COUNT(*) FROM langchain_pg_embedding;

-- View sample documents with metadata
SELECT document, cmetadata 
FROM langchain_pg_embedding 
LIMIT 5;

-- Check vector dimensions
SELECT 
  COUNT(*) as total_docs,
  array_length(embedding, 1) as embedding_dimension
FROM langchain_pg_embedding
LIMIT 1;

-- Find documents by source
SELECT document, cmetadata->>'source' as source_file
FROM langchain_pg_embedding
WHERE cmetadata->>'source' LIKE '%company-overview%';
```

## �🐛 Troubleshooting

### Database Connection Errors

**Error**: `password authentication failed`

**Solution**: Ensure you're using `psycopg` (v3), not `psycopg2`:
```bash
pip install psycopg
```

### Missing pgvector Extension

**Error**: `could not access file "$libdir/vector"`

**Solution**: Enable the extension:
```bash
docker exec -it <container_name> psql -U raguser -d ragdb -c "CREATE EXTENSION vector;"
```

### Version Incompatibility

**Error**: `database files are incompatible with server`

**Solution**: Clean the Docker volume and restart:
```bash
docker-compose down -v
docker-compose up -d
```

### Model Not Found

**Error**: Model `gpt-5-mini` not found

**Note**: Check `agent.py` - the model name might need updating to a valid OpenAI model like `gpt-4o-mini` or `gpt-3.5-turbo`.

## 📚 Learn More & Resources

### Documentation
- [Docling](https://github.com/DS4SD/docling) - Document parsing library
- [LangChain](https://python.langchain.com/) - LLM application framework
- [FastAPI](https://fastapi.tiangolo.com/) - Modern Python web framework
- [React](https://react.dev/) - Frontend library
- [pgvector](https://github.com/pgvector/pgvector) - PostgreSQL vector extension
- [OpenAI API](https://platform.openai.com/docs) - AI models and embeddings

### Project Features

**Full-Stack Application:**
- ✅ Modern, responsive React UI with gradient design
- ✅ FastAPI REST API with automatic documentation
- ✅ Real-time document processing
- ✅ Source attribution for answers
- ✅ Document management (upload, list, delete)
- ✅ Database statistics dashboard
- ✅ Interactive API docs (Swagger UI)
- ✅ Docker containerization
- ✅ Production-ready architecture

**RAG Pipeline:**
- ✅ Multi-format document support (PDF, DOCX, MD, HTML, TXT, MP3, WAV)
- ✅ Intelligent chunking with context preservation
- ✅ Vector embeddings with OpenAI
- ✅ Semantic search with pgvector
- ✅ LangChain agent for intelligent responses
- ✅ CLI mode for quick testing

## 🤝 Contributing

This is an educational project. Feel free to:
- Fork and experiment
- Submit issues and pull requests
- Share improvements and ideas
- Use for learning and development

## 📄 License

MIT License - Feel free to use for learning and development

## ✨ Acknowledgments

- Built with [Docling](https://github.com/DS4SD/docling) for document parsing
- Powered by [LangChain](https://github.com/langchain-ai/langchain) for RAG orchestration
- Vector storage with [pgvector](https://github.com/pgvector/pgvector)
- Modern web stack with FastAPI and React

---

**Built with ❤️ using FastAPI, React, LangChain, Docling, and OpenAI**

🌟 **Star this repo if you find it helpful!**
