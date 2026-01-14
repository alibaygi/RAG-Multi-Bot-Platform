"""
FastAPI Backend for Agentic RAG Application
Provides endpoints for file upload, document processing, and chat interactions
"""
import os
import shutil
from pathlib import Path
from typing import List, Optional
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv

from backend.services import (
    process_uploaded_files,
    get_chat_response,
    list_uploaded_documents,
    delete_document,
    get_database_stats
)

# Load environment variables
load_dotenv()

# Create FastAPI app
app = FastAPI(
    title="Agentic RAG API",
    description="Backend API for document upload and intelligent chat",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create upload directory
UPLOAD_DIR = Path("documents/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


# Pydantic models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    sources: List[dict] = []
    conversation_id: str
    timestamp: str


class DocumentInfo(BaseModel):
    filename: str
    file_size: int
    upload_date: str
    processed: bool


class UploadResponse(BaseModel):
    success: bool
    message: str
    files_processed: int
    chunks_created: int


class DatabaseStats(BaseModel):
    total_documents: int
    total_chunks: int
    unique_sources: int


# API Endpoints
@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "online",
        "service": "Agentic RAG API",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    try:
        stats = get_database_stats()
        return {
            "status": "healthy",
            "database": "connected",
            "stats": stats
        }
    except Exception as e:
        return {
            "status": "degraded",
            "database": "error",
            "error": str(e)
        }


@app.post("/api/upload", response_model=UploadResponse)
async def upload_files(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...)
):
    """
    Upload and process documents
    Supports: PDF, DOCX, MD, HTML, TXT, MP3, WAV
    """
    if not files:
        raise HTTPException(status_code=400, detail="No files uploaded")
    
    saved_files = []
    
    try:
        # Save uploaded files
        for file in files:
            file_path = UPLOAD_DIR / file.filename
            
            # Save file to disk
            with open(file_path, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            
            saved_files.append(file_path)
        
        # Process files and ingest into vector database
        result = process_uploaded_files(saved_files)
        
        return UploadResponse(
            success=True,
            message=f"Successfully processed {len(saved_files)} file(s)",
            files_processed=result["files_processed"],
            chunks_created=result["chunks_created"]
        )
    
    except Exception as e:
        # Clean up on error
        for file_path in saved_files:
            if file_path.exists():
                file_path.unlink()
        
        raise HTTPException(
            status_code=500,
            detail=f"Error processing files: {str(e)}"
        )


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Chat with your documents using the agentic RAG system
    """
    if not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty")
    
    try:
        response = get_chat_response(
            query=request.message,
            conversation_id=request.conversation_id
        )
        
        return ChatResponse(
            response=response["answer"],
            sources=response["sources"],
            conversation_id=response["conversation_id"],
            timestamp=datetime.now().isoformat()
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error generating response: {str(e)}"
        )


@app.get("/api/documents", response_model=List[DocumentInfo])
async def get_documents():
    """
    List all uploaded and processed documents
    """
    try:
        documents = list_uploaded_documents()
        return documents
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching documents: {str(e)}"
        )


@app.delete("/api/documents/{filename}")
async def remove_document(filename: str):
    """
    Delete a document from the system
    """
    try:
        success = delete_document(filename)
        if success:
            return {"message": f"Document {filename} deleted successfully"}
        else:
            raise HTTPException(status_code=404, detail="Document not found")
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error deleting document: {str(e)}"
        )


@app.get("/api/stats", response_model=DatabaseStats)
async def get_stats():
    """
    Get database statistics
    """
    try:
        stats = get_database_stats()
        return DatabaseStats(**stats)
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error fetching stats: {str(e)}"
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "backend.app:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
