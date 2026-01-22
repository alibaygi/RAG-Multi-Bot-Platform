# 🤖 RAG Multi-Bot Platform

A complete **multi-bot chatbot platform** with **FastAPI backend**, **React admin dashboard**, and **embeddable widget** for intelligent document chat using RAG (Retrieval-Augmented Generation).

> **👉 Quick Navigation:**  
> [🎯 Prerequisites](#-prerequisites) • [🚀 Quick Start](#-quick-start) • [🌐 Widget](#-embeddable-widget) • [📡 API](#-api-endpoints) • [⚙️ Configuration](#-configuration)

## ✨ Features

- 🤖 **Create unlimited chatbots** - each with isolated knowledge
- 🔐 **Admin dashboard** - manage all bots from one interface  
- 📋 **Unique embed codes** - each bot has its own credentials
- 🔒 **Bot isolation** - separate vector embeddings per bot
- 📤 **Upload documents** - PDF, DOCX, MD, HTML, TXT, MP3, WAV
- 🌐 **Ingest from URLs** - Extract content from any website
- 🤖 **Chat with AI** - Intelligent answers with source citations
- 📊 **Document management** - Upload, list, delete per bot
- 🌐 **Embeddable widget** - Add to any website with 2 lines of code
- 📈 **Usage tracking** - Monitor conversations per bot

**Tech Stack:**
- **Backend**: FastAPI + LangChain + PostgreSQL (pgvector) + SQLite
- **Admin Dashboard**: React + Vite
- **Widget**: React with Shadow DOM isolation
- **AI**: OpenAI GPT-4o-mini + text-embedding-3-small
- **Document Processing**: Docling
- **Package Management**: uv (fast Python package installer)

## 🏗️ Architecture

```
┌─────────────┐         ┌──────────────┐         ┌─────────────┐
│   React     │────────▶│   FastAPI    │────────▶│  PostgreSQL │
│   Admin     │  HTTP   │   Backend    │  SQL    │  + pgvector │
│  Dashboard  │         │              │         └─────────────┘
└─────────────┘         └──────────────┘
                              │                   ┌─────────────┐
┌─────────────┐               │                   │   SQLite    │
│  Embeddable │───────────────┤──────────────────▶│ Bot Configs │
│   Widget    │  HTTP         │                   │ Conversations│
│(Any Website)│               │                   └─────────────┘
└─────────────┘         ┌─────▼──────┐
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
- **PostgreSQL + pgvector**: Vector database for embeddings (with bot_id filtering)
- **SQLite**: Bot configurations, conversations, and admin sessions
- **OpenAI**: Embeddings (text-embedding-3-small) and LLM (gpt-4o-mini)
- **FastAPI**: REST API backend with automatic documentation
- **React**: Modern admin dashboard and embeddable widget
- **uv**: Ultra-fast Python package installer and resolver

## 📋 Prerequisites

- **Python**: 3.13 or higher
- **Node.js**: 18+ and npm
- **Docker**: For running PostgreSQL with pgvector
- **OpenAI API Key**: For embeddings and language model
- **uv**: Fast Python package installer (recommended)

---

## 🚀 Quick Start

### Step 1: Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or with pip
pip install uv
```

### Step 2: Setup Environment

**Create `.env` file:**
```bash
OPENAI_API_KEY="your-openai-api-key-here"
RAW_DOCUMENTS_DIR="documents/raw"
POSTGRES_USER=raguser
POSTGRES_PASSWORD=ragpass
POSTGRES_DB=ragdb
POSTGRES_PORT=5555
```

### Step 3: Start Database

```bash
docker compose up -d
```

### Step 4: Install Python Dependencies

```bash
# Install dependencies with uv (fast!)
uv sync
or 
uv pip install -r requirements.txt
```
```bash

source .venv/bin/activate

```
### Step 5: Start Multi-Bot Backend

**Terminal 1:**
```bash
python main_multibot.py
```

✅ Backend ready at: **http://localhost:8000**  
📖 API docs: **http://localhost:8000/docs**

### Step 6: Start Admin Dashboard

**Terminal 2:**
```bash
cd admin
npm install
npm run dev
```

✅ Admin Dashboard ready at: **http://localhost:5174**

### Step 7: Login & Create Your First Bot! 🎉

1. **Open** http://localhost:5174
2. **Login** with default credentials:
   - Username: `admin`
   - Password: `admin123`
3. **Click "Create Bot"**
4. **Fill in details:**
   - Bot name
   - Knowledge source (URL or text)
5. **Click "Ingest Content"** to process
6. **Test** with 💬 icon
7. **Get embed code** with 📋 icon

**Try asking your bot:**
- "What are the main topics?"
- "Summarize the key points"
- "What does this say about X?"

---

## 🤖 Multi-Bot Platform Features

### Platform Capabilities

### Platform Capabilities

**Admin Dashboard:**
- 🔐 Secure login (change password in [backend/auth.py](backend/auth.py))
- 🤖 Create/edit/delete unlimited bots
- 📊 Bot testing interface
- 📋 Copy embed codes for each bot
- 🎨 Customize colors, messages, positions per bot

**Bot Isolation:**
- Each bot has unique `bot_id` + `api_key`
- Separate vector embeddings (filtered by `bot_id`)
- Independent conversations and message history
- Usage tracking per bot

**Embed Multiple Bots:**
```html
<!-- Bot 1 on your homepage -->
<script src="http://localhost:5173/widget.js"></script>
<script>
  RagChatWidget.init({
    botId: "bot-id-1",
    apiKey: "api-key-1",
    apiUrl: "http://localhost:8000"
  });
</script>

<!-- Bot 2 on your docs page (different website) -->
<script src="http://localhost:5173/widget.js"></script>
<script>
  RagChatWidget.init({
    botId: "bot-id-2",
    apiKey: "api-key-2",
    apiUrl: "http://localhost:8000"
  });
</script>
```

### Database Architecture

**SQLite** (`data/chatbots.db`):
- Bot configurations and settings
- Conversations and message history
- Admin authentication sessions

**PostgreSQL + pgvector**:
- Document embeddings with `bot_id` filtering
- Vector similarity search per bot
- Scalable and performant

### Key Files

- [main_multibot.py](main_multibot.py) - Multi-bot FastAPI server
- [backend/models.py](backend/models.py) - Bot, Conversation, Message, AdminSession models
- [backend/routes/admin.py](backend/routes/admin.py) - Admin API (bot CRUD, auth)
- [backend/routes/public.py](backend/routes/public.py) - Public API (chat with bot_id)
- [backend/bot_services.py](backend/bot_services.py) - Bot-scoped RAG services
- [admin/](admin/) - React admin dashboard

---

## 📡 API Endpoints

### Health Check
- `GET /health` - Service health status with database stats

### Admin API (Authentication Required)
- `POST /api/admin/login` - Admin login
- `GET /api/admin/bots` - List all bots
- `POST /api/admin/bots` - Create new bot
- `PUT /api/admin/bots/{id}` - Update bot
- `DELETE /api/admin/bots/{id}` - Delete bot
- `POST /api/admin/bots/{id}/ingest` - Ingest content for specific bot
- `POST /api/admin/bots/{id}/test` - Test chat with bot

### Public API (Bot Credentials Required)
- `POST /api/public/chat` - Chat with specific bot (requires botId + apiKey)

**Example Chat Request:**
```bash
curl -X POST http://localhost:8000/api/public/chat \
  -H "Content-Type: application/json" \
  -d '{
    "botId": "your-bot-id",
    "apiKey": "your-api-key",
    "message": "Hello, what can you help me with?"
  }'
```

**Interactive API Documentation:**
- Swagger UI: **http://localhost:8000/docs**
- ReDoc: **http://localhost:8000/redoc**

---

## 🌐 Embeddable Widget

Turn your chatbots into embeddable widgets that work on **any website** with just 2 lines of code! Perfect for customer support, documentation help, or interactive assistance.

### ✨ Widget Features

- 🎨 **Fully Customizable** - Colors, position, messages, bot name
- 🔒 **CSS Isolation** - Shadow DOM prevents conflicts with host site
- 💾 **Conversation Persistence** - Messages saved in localStorage
- 📱 **Mobile Responsive** - Works perfectly on all devices
- ⚡ **Lightweight** - Only ~50KB gzipped
- 🌐 **Universal** - Embed on any HTML page
- 🤖 **Multi-Bot Support** - Each widget connects to specific bot

### 🚀 Widget Setup

#### Step 1: Build the Widget

**Terminal 3:**
```bash
cd widget
npm install
npm run build
```

**Output:** Creates `widget/dist/widget.js` - your embeddable file.

**Quick Build Script:**
```bash
# Or use the automated setup script from project root
./setup-widget.sh
```

#### Step 2: Test Locally with Demo Page

The `widget/demo.html` file is a simple test website where you can paste your bot's embed code and see it in action.

**Quick Test Steps:**

1. **Ensure backend is running:**
   ```bash
   # Terminal 1
   python main_multibot.py
   ```

2. **Ensure admin dashboard is running:**
   ```bash
   # Terminal 2
   cd admin && npm run dev
   ```

3. **Create a bot and get embed code:**
   - Go to http://localhost:5174
   - Login with admin/admin123
   - Create a bot and upload content
   - Click **"Get Embed Code"** button (📋 icon)
   - Embed code is copied to clipboard!

4. **Paste embed code into demo.html:**
   - Open `widget/demo.html` in your code editor
   - Find the section: `<!-- PASTE YOUR EMBED CODE FROM ADMIN DASHBOARD HERE -->`
   - Paste the embed code you copied
   - Save the file

5. **Open demo in browser:**
   ```bash
   # macOS
   open widget/demo.html
   
   # Linux
   xdg-open widget/demo.html
   
   # Or simply open the file in your browser
   ```

6. **Test your bot!** - Click the chat button in bottom-right corner

**Example embed code:**
```html
<script src="dist/widget.js"></script>
<script>
  window.RagChatWidget.init({
    botId: "your-bot-id",
    apiKey: "your-api-key",
    apiUrl: "http://localhost:8000"
  });
</script>
```

#### Step 3: Embed on Your Website

Get the embed code from the admin dashboard or use this template:

```html
<!-- Add before </body> -->
<script src="https://your-cdn.com/widget.js"></script>
<script>
  RagChatWidget.init({
    botId: 'your-bot-id',
    apiKey: 'your-api-key',
    apiUrl: 'https://your-api.com',
    accentColor: '#3B82F6',
    position: 'bottom-right',
    botName: 'AI Assistant'
  })
</script>
```

**Configuration Options:**
- `botId` (required) - Your bot's unique ID
- `apiKey` (required) - Your bot's API key
- `apiUrl` (required) - Your backend URL
- `accentColor` - Brand color (hex)
- `position` - `'bottom-right'`, `'bottom-left'`, `'bottom-center'`
- `botName` - Bot display name
- `welcomeMessage` - Greeting text
- `buttonText` - Button label
- `showButtonText` - Show/hide label

See [widget/README.md](widget/README.md) for full documentation.

---

## ⚙️ Configuration

### Environment Variables

Edit [.env](.env) file:
```bash
# OpenAI Configuration
OPENAI_API_KEY="sk-..."

# PostgreSQL Configuration (for vector embeddings)
POSTGRES_USER=raguser
POSTGRES_PASSWORD=ragpass
POSTGRES_DB=ragdb
POSTGRES_PORT=5555

# Document Processing
RAW_DOCUMENTS_DIR="documents/raw"
```

### Admin Credentials

**Default login** (change in production!):
- Username: `admin`
- Password: `admin123`

**To change password**, edit [backend/auth.py](backend/auth.py):
```python
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "your-new-password"  # Change this!
```

### Document Processing

Edit [load_chunk_embed_ingest.py](load_chunk_embed_ingest.py) to adjust chunking:
```python
chunker = HybridChunker(
    tokenizer=tokenizer,
    max_tokens=512,  # Adjust chunk size (default: 512)
    merge_peers=True  # Merge related chunks
)
```

### Retrieval Parameters

Modify number of retrieved documents in [tools.py](tools.py):
```python
retrieved_docs = vectorstore.similarity_search(query, k=3)  # Change k value
```

---

## 🐛 Troubleshooting

### Database Connection Error
```bash
# Check PostgreSQL is running
docker ps

# Enable pgvector extension
docker exec -it <container_name> psql -U raguser -d ragdb -c "CREATE EXTENSION vector;"

# Clean and restart
docker-compose down -v
docker-compose up -d
```

### Admin Dashboard Won't Load
```bash
# Check both services are running
curl http://localhost:8000/health
curl http://localhost:5174

# Restart if needed
# Terminal 1: python main_multibot.py
# Terminal 2: cd admin && npm run dev
```

### Port Conflicts
```bash
# Kill processes on ports
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:5174 | xargs kill -9  # Admin dashboard

# Or change ports in main_multibot.py and admin/vite.config.js
```

### Widget Not Loading
1. Make sure backend is running: http://localhost:8000
2. Build widget: `cd widget && npm run build`
3. Check browser console for errors
4. Verify botId and apiKey are correct

### OpenAI API Errors
- Verify API key in `.env`
- Check credit balance at https://platform.openai.com
- Ensure API key has correct permissions

### uv Installation Issues
```bash
# Install uv if not already installed
curl -LsSf https://astral.sh/uv/install.sh | sh

# Or use pip
pip install uv

# Verify installation
uv --version
```

---

## 🚀 Deployment

### Widget Deployment
```bash
# 1. Build the widget
cd widget && npm run build

# 2. Upload widget/dist/widget.js to your CDN
# (Netlify, Vercel, AWS S3, CloudFlare, or your own server)

# 3. Update apiUrl in embed code to your production backend
```

### Backend Deployment
```bash
# Install production server
uv pip install gunicorn

# Run with Gunicorn (4 workers)
gunicorn main_multibot:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

### Admin Dashboard Deployment
```bash
cd admin && npm run build
# Serve dist/ folder with nginx or any static hosting service
```

### Production Checklist
- [ ] Change admin password in [backend/auth.py](backend/auth.py)
- [ ] Use strong database passwords
- [ ] Enable HTTPS/SSL
- [ ] Configure CORS for your domains
- [ ] Secure OpenAI API key (environment variables)
- [ ] Set up database backups (PostgreSQL + SQLite)
- [ ] Configure rate limiting
- [ ] Monitor API usage and costs
- [ ] Set up logging and error tracking

---

## 📚 Project Structure

```
rag_chatbot_widget/
├── main_multibot.py        # Multi-bot FastAPI server
├── load_chunk_embed_ingest.py  # Document processing script
├── agent.py                # LangChain agent logic
├── tools.py                # RAG tools
├── requirements.txt        # Python dependencies
├── pyproject.toml          # Python project config
├── docker-compose.yml      # PostgreSQL setup
├── .env                    # Environment variables
├── backend/
│   ├── models.py           # SQLAlchemy models
│   ├── schemas.py          # Pydantic schemas
│   ├── database.py         # Database connections
│   ├── auth.py             # Authentication
│   ├── bot_services.py     # Bot-scoped services
│   ├── url_processor.py    # URL ingestion
│   └── routes/
│       ├── admin.py        # Admin API routes
│       └── public.py       # Public API routes
├── admin/                  # React admin dashboard
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── App.jsx
│       └── pages/
│           ├── Login.jsx
│           ├── Dashboard.jsx
│           ├── BotForm.jsx
│           └── BotTest.jsx
├── widget/                 # Embeddable widget
│   ├── package.json
│   ├── vite.config.js
│   ├── demo.html
│   └── src/
│       ├── index.jsx
│       └── components/
│           ├── ChatButton.jsx
│           ├── ChatWidget.jsx
│           ├── ChatWindow.jsx
│           ├── MessageInput.jsx
│           └── MessageList.jsx
├── data/
│   ├── chatbots.db         # SQLite database
│   └── avatars/            # Bot avatar images
├── documents/
│   ├── raw/                # Place documents here
│   ├── processed/          # Processed documents
│   └── uploads/            # Uploaded files
└── notebooks/              # Jupyter notebooks
    ├── part_one_docking_langchaindoc_postgres.ipynb
    └── part_two_agentic_rag.ipynb
```

---

## 📖 Resources

- [Docling](https://github.com/DS4SD/docling) - Document parsing
- [LangChain](https://python.langchain.com/) - RAG framework
- [FastAPI](https://fastapi.tiangolo.com/) - Web framework
- [pgvector](https://github.com/pgvector/pgvector) - Vector database
- [OpenAI](https://platform.openai.com/docs) - AI models
- [uv](https://github.com/astral-sh/uv) - Fast Python package installer

---

**Built with FastAPI, React, LangChain, and OpenAI** 🚀