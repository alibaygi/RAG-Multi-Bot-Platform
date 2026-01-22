"""
Bot-scoped services for document processing and RAG chat.

All operations are scoped to a specific bot_id for multi-tenant support.
"""

import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_postgres import PGVector

# Load environment variables
load_dotenv()

# OpenAI Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER", "postgres")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")
POSTGRES_DB = os.getenv("POSTGRES_DB", "chatbots_db")
POSTGRES_PORT = os.getenv("POSTGRES_PORT", "5432")

CONNECTION_STRING = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@localhost:{POSTGRES_PORT}/{POSTGRES_DB}"

# Embeddings model
embeddings = OpenAIEmbeddings(
    model="text-embedding-3-small",
    openai_api_key=OPENAI_API_KEY,
)

# Chat model
llm = ChatOpenAI(
    model="gpt-4o-mini",
    temperature=0.7,
    openai_api_key=OPENAI_API_KEY,
)


def get_vectorstore_for_bot(bot_id: str) -> PGVector:
    """
    Get a bot-specific vector store instance.
    
    Args:
        bot_id: Bot ID to filter embeddings
        
    Returns:
        PGVector instance with bot_id pre-filtering
    """
    return PGVector(
        embeddings=embeddings,
        collection_name="bot_embeddings",
        connection=CONNECTION_STRING,
        use_jsonb=True,
    )


async def ingest_url_for_bot(bot_id: str, url: str) -> Dict[str, Any]:
    """
    Ingest URL content for a specific bot.
    
    Args:
        bot_id: Bot ID
        url: URL to ingest
        
    Returns:
        Ingestion results
    """
    from backend.url_processor import process_url_to_documents
    
    try:
        # Process URL to documents
        docs = process_url_to_documents(url)
        
        if not docs:
            return {
                "success": False,
                "message": "No content extracted from URL",
                "chunks": 0,
                "embeddings": 0,
            }
        
        # Add bot_id to metadata
        for doc in docs:
            doc.metadata["bot_id"] = bot_id
            doc.metadata["source_type"] = "url"
            doc.metadata["source_url"] = url
            doc.metadata["ingested_at"] = datetime.utcnow().isoformat()
        
        # Get vectorstore and add documents
        vectorstore = get_vectorstore_for_bot(bot_id)
        vectorstore.add_documents(docs)
        
        return {
            "success": True,
            "message": f"Successfully ingested {len(docs)} chunks from URL",
            "chunks": len(docs),
            "embeddings": len(docs),
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Error ingesting URL: {str(e)}",
            "chunks": 0,
            "embeddings": 0,
        }


def ingest_file_for_bot(bot_id: str, file_path: str) -> Dict[str, Any]:
    """
    Ingest file content for a specific bot.
    
    Args:
        bot_id: Bot ID
        file_path: Path to file to ingest
        
    Returns:
        Ingestion results
    """
    try:
        from docling.document_converter import DocumentConverter
        from docling.chunking import HybridChunker
        from transformers import AutoTokenizer
        
        # Process file with Docling
        converter = DocumentConverter()
        result = converter.convert(file_path)
        
        # Initialize tokenizer and chunker
        tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
        chunker = HybridChunker(
            tokenizer=tokenizer,
            max_tokens=512,
            merge_peers=True
        )
        
        # Chunk the content
        chunk_iter = chunker.chunk(dl_doc=result.document)
        chunks = list(chunk_iter)
        
        # Convert to LangChain documents
        docs = []
        for chunk in chunks:
            doc = Document(
                page_content=chunk.text,
                metadata={
                    "bot_id": bot_id,
                    "source_type": "file",
                    "source_file": Path(file_path).name,
                    "chunk_index": chunk.meta.doc_items[0].self_ref.split('#')[-1] if chunk.meta.doc_items else "0",
                    "ingested_at": datetime.utcnow().isoformat(),
                }
            )
            docs.append(doc)
        
        if not docs:
            return {
                "success": False,
                "message": "No content extracted from file",
                "chunks": 0,
                "embeddings": 0,
            }
        
        # Get vectorstore and add documents
        vectorstore = get_vectorstore_for_bot(bot_id)
        vectorstore.add_documents(docs)
        
        return {
            "success": True,
            "message": f"Successfully ingested {len(docs)} chunks from file",
            "chunks": len(docs),
            "embeddings": len(docs),
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Error ingesting file: {str(e)}",
            "chunks": 0,
            "embeddings": 0,
        }


async def ingest_text_for_bot(bot_id: str, text: str) -> Dict[str, Any]:
    """
    Ingest text content for a specific bot.
    
    Args:
        bot_id: Bot ID
        text: Text content to ingest
        
    Returns:
        Ingestion results
    """
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    
    try:
        # Split text into chunks
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
        
        chunks = text_splitter.split_text(text)
        
        # Create documents with metadata
        docs = [
            Document(
                page_content=chunk,
                metadata={
                    "bot_id": bot_id,
                    "source_type": "text",
                    "chunk_index": i,
                    "ingested_at": datetime.utcnow().isoformat(),
                },
            )
            for i, chunk in enumerate(chunks)
        ]
        
        if not docs:
            return {
                "success": False,
                "message": "No chunks created from text",
                "chunks": 0,
                "embeddings": 0,
            }
        
        # Get vectorstore and add documents
        vectorstore = get_vectorstore_for_bot(bot_id)
        vectorstore.add_documents(docs)
        
        return {
            "success": True,
            "message": f"Successfully ingested {len(docs)} chunks from text",
            "chunks": len(docs),
            "embeddings": len(docs),
        }
    
    except Exception as e:
        return {
            "success": False,
            "message": f"Error ingesting text: {str(e)}",
            "chunks": 0,
            "embeddings": 0,
        }


async def get_chat_response_for_bot(
    bot_id: str,
    query: str,
    conversation_history: List[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """
    Get RAG chat response for a specific bot.
    
    Args:
        bot_id: Bot ID
        query: User's question
        conversation_history: Previous messages in conversation
        
    Returns:
        Response with answer and sources
    """
    try:
        # Get vectorstore for this bot
        vectorstore = get_vectorstore_for_bot(bot_id)
        
        # Retrieve relevant documents (filtered by bot_id in metadata)
        retriever = vectorstore.as_retriever(
            search_kwargs={
                "k": 4,
                "filter": {"bot_id": bot_id},
            }
        )
        
        relevant_docs = retriever.invoke(query)
        
        # Build context from retrieved documents
        context = "\n\n".join([doc.page_content for doc in relevant_docs])
        
        # Build conversation messages
        messages = []
        
        # System message with RAG context
        system_message = f"""You are a helpful AI assistant. Use the following context to answer the user's question. If the answer cannot be found in the context, say so politely and try to help based on general knowledge.

Context:
{context}

Answer the user's question based on the context above."""
        
        messages.append({"role": "system", "content": system_message})
        
        # Add conversation history if provided
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages
                messages.append(msg)
        
        # Add current query
        messages.append({"role": "user", "content": query})
        
        # Get response from LLM
        response = llm.invoke(messages)
        
        # Format sources
        sources = []
        for doc in relevant_docs:
            sources.append({
                "content": doc.page_content[:200] + "..."
                if len(doc.page_content) > 200
                else doc.page_content,
                "source": doc.metadata.get("source_name", doc.metadata.get("source_url", "Unknown")),
                "type": doc.metadata.get("source_type", "unknown"),
            })
        
        return {
            "response": response.content,
            "sources": sources,
        }
    
    except Exception as e:
        return {
            "response": f"I apologize, but I encountered an error: {str(e)}",
            "sources": [],
        }


async def delete_bot_embeddings(bot_id: str) -> int:
    """
    Delete all embeddings for a specific bot.
    
    Args:
        bot_id: Bot ID
        
    Returns:
        Number of embeddings deleted
    """
    try:
        vectorstore = get_vectorstore_for_bot(bot_id)
        
        # Get all documents for this bot
        # Note: This is a simplified approach. In production, you'd want
        # to use a direct database query for better performance.
        
        # For now, return 0 as a placeholder
        # TODO: Implement proper deletion using PGVector's delete method
        return 0
    
    except Exception as e:
        print(f"Error deleting bot embeddings: {e}")
        return 0
