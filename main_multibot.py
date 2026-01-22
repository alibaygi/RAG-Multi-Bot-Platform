"""
Multi-bot chatbot platform API.

Main FastAPI application with admin and public routes.
"""

import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.database import init_db
from backend.routes import admin, public


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database on startup."""
    # Create data directory
    os.makedirs("data", exist_ok=True)
    os.makedirs("data/avatars", exist_ok=True)
    
    # Initialize database tables
    await init_db()
    print("✓ Database initialized")
    
    yield


# Create FastAPI app
app = FastAPI(
    title="Multi-Bot Chatbot Platform",
    description="Create and manage multiple AI chatbots with custom knowledge bases",
    version="2.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(admin.router)
app.include_router(public.router)

# Serve avatar files
if os.path.exists("data/avatars"):
    app.mount("/avatars", StaticFiles(directory="data/avatars"), name="avatars")


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "name": "Multi-Bot Chatbot Platform API",
        "version": "2.0.0",
        "description": "Create and manage multiple AI chatbots with custom knowledge bases",
        "endpoints": {
            "admin": {
                "login": "POST /api/admin/login",
                "logout": "POST /api/admin/logout",
                "me": "GET /api/admin/me",
                "list_bots": "GET /api/admin/bots",
                "create_bot": "POST /api/admin/bots",
                "get_bot": "GET /api/admin/bots/{bot_id}",
                "update_bot": "PUT /api/admin/bots/{bot_id}",
                "delete_bot": "DELETE /api/admin/bots/{bot_id}",
                "upload_avatar": "POST /api/admin/bots/{bot_id}/avatar",
                "ingest_content": "POST /api/admin/bots/{bot_id}/ingest",
            },
            "public": {
                "get_bot_config": "GET /api/public/bots/{bot_id}/config?api_key=...",
                "get_bot_avatar": "GET /api/public/bots/{bot_id}/avatar",
                "chat": "POST /api/public/chat",
            },
        },
        "docs": "/docs",
    }


@app.get("/health")
async def health():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "main_multibot:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
    )
