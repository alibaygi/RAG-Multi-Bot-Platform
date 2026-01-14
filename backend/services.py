"""
Service layer for document processing and chat functionality
"""
import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
import uuid

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector

# Import from existing modules
from load_chunk_embed_ingest import process_documents_to_langchain
from agent import run_agent
from tools import vectorstore

# Load environment variables
load_dotenv()

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")

CONNECTION_STRING = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@localhost:{POSTGRES_PORT}/{POSTGRES_DB}"

# Document storage
UPLOAD_DIR = Path("documents/uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


def process_uploaded_files(file_paths: List[Path]) -> Dict[str, Any]:
    """
    Process uploaded files and ingest into vector database
    
    Args:
        file_paths: List of file paths to process
        
    Returns:
        Dictionary with processing results
    """
    try:
        # Convert file paths to string directory path
        upload_dir = str(UPLOAD_DIR)
        
        # Process documents using existing pipeline
        langchain_docs = process_documents_to_langchain(
            documents_dir=upload_dir,
            max_tokens=512,
            recursive=False
        )
        
        # Add to vector store
        if langchain_docs:
            vectorstore.add_documents(langchain_docs)
        
        return {
            "files_processed": len(file_paths),
            "chunks_created": len(langchain_docs),
            "success": True
        }
    
    except Exception as e:
        print(f"Error processing files: {e}")
        raise


def get_chat_response(query: str, conversation_id: str = None) -> Dict[str, Any]:
    """
    Get chat response from the agentic RAG system
    
    Args:
        query: User's question
        conversation_id: Optional conversation ID for context
        
    Returns:
        Dictionary with response, sources, and metadata
    """
    try:
        # Generate conversation ID if not provided
        if not conversation_id:
            conversation_id = str(uuid.uuid4())
        
        # Get response from agent
        agent_response = run_agent(query)
        
        # Get relevant documents for source attribution
        retrieved_docs = vectorstore.similarity_search(query, k=3)
        
        # Format sources
        sources = []
        for doc in retrieved_docs:
            sources.append({
                "content": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content,
                "source": doc.metadata.get("source_name", "Unknown"),
                "chunk_index": doc.metadata.get("document_chunk_index", 0)
            })
        
        return {
            "answer": agent_response,
            "sources": sources,
            "conversation_id": conversation_id,
            "timestamp": datetime.now().isoformat()
        }
    
    except Exception as e:
        print(f"Error generating chat response: {e}")
        raise


def list_uploaded_documents() -> List[Dict[str, Any]]:
    """
    List all uploaded documents
    
    Returns:
        List of document information dictionaries
    """
    documents = []
    
    try:
        # List files in upload directory
        for file_path in UPLOAD_DIR.iterdir():
            if file_path.is_file() and not file_path.name.startswith('.'):
                stat = file_path.stat()
                documents.append({
                    "filename": file_path.name,
                    "file_size": stat.st_size,
                    "upload_date": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "processed": True  # Assume processed if in upload dir
                })
        
        return documents
    
    except Exception as e:
        print(f"Error listing documents: {e}")
        return []


def delete_document(filename: str) -> bool:
    """
    Delete a document from the file system
    Note: This does not remove embeddings from the database
    
    Args:
        filename: Name of file to delete
        
    Returns:
        True if successful, False otherwise
    """
    try:
        file_path = UPLOAD_DIR / filename
        
        if file_path.exists():
            file_path.unlink()
            return True
        
        return False
    
    except Exception as e:
        print(f"Error deleting document: {e}")
        return False


def get_database_stats() -> Dict[str, int]:
    """
    Get statistics about the vector database
    
    Returns:
        Dictionary with database statistics
    """
    try:
        import psycopg
        
        # Connect to database
        with psycopg.connect(CONNECTION_STRING) as conn:
            with conn.cursor() as cur:
                # Count total chunks
                cur.execute("SELECT COUNT(*) FROM langchain_pg_embedding")
                total_chunks = cur.fetchone()[0]
                
                # Count unique sources
                cur.execute("""
                    SELECT COUNT(DISTINCT cmetadata->>'source_name') 
                    FROM langchain_pg_embedding
                """)
                unique_sources = cur.fetchone()[0]
        
        return {
            "total_documents": unique_sources,
            "total_chunks": total_chunks,
            "unique_sources": unique_sources
        }
    
    except Exception as e:
        print(f"Error getting database stats: {e}")
        return {
            "total_documents": 0,
            "total_chunks": 0,
            "unique_sources": 0
        }
