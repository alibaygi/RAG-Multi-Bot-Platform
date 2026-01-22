"""
URL content fetching and processing for RAG chatbot
Fetches web content and converts it to documents for ingestion
"""
import os
import requests
from typing import List, Optional
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from langchain_core.documents import Document
from langchain_openai import OpenAIEmbeddings
from langchain_postgres import PGVector
from docling.document_converter import DocumentConverter
from docling.chunking import HybridChunker
from transformers import AutoTokenizer
from dotenv import load_dotenv

load_dotenv()

# PostgreSQL Configuration
POSTGRES_USER = os.getenv("POSTGRES_USER")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD")
POSTGRES_DB = os.getenv("POSTGRES_DB")
POSTGRES_PORT = os.getenv("POSTGRES_PORT")

CONNECTION_STRING = f"postgresql+psycopg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@localhost:{POSTGRES_PORT}/{POSTGRES_DB}"

# Initialize embeddings
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")


def fetch_url_content(url: str, max_words: int = 10000) -> str:
    """
    Fetch content from a URL and extract text
    
    Args:
        url: URL to fetch
        max_words: Maximum number of words to extract (default: 10000)
        
    Returns:
        Extracted text content
    """
    try:
        # Send GET request with headers
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse HTML content
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Clean up text
        lines = (line.strip() for line in text.splitlines())
        chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
        text = '\n'.join(chunk for chunk in chunks if chunk)
        
        # Limit to max words
        words = text.split()
        if len(words) > max_words:
            text = ' '.join(words[:max_words])
        
        return text
    
    except Exception as e:
        raise Exception(f"Error fetching URL content: {str(e)}")


def process_url_to_documents(
    url: str,
    max_words: int = 10000,
    max_tokens: int = 512
) -> List[Document]:
    """
    Fetch URL content and convert to LangChain documents with chunking
    
    Args:
        url: URL to process
        max_words: Maximum words to extract from URL
        max_tokens: Maximum tokens per chunk
        
    Returns:
        List of LangChain Document objects
    """
    try:
        # Fetch content
        content = fetch_url_content(url, max_words)
        
        if not content or len(content.strip()) < 100:
            raise Exception("Insufficient content extracted from URL")
        
        # Save to temporary file for Docling processing
        temp_dir = Path("documents/temp")
        temp_dir.mkdir(parents=True, exist_ok=True)
        
        # Create temporary markdown file
        domain = urlparse(url).netloc
        temp_file = temp_dir / f"{domain.replace('.', '_')}_temp.md"
        
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(f"# Content from {url}\n\n{content}")
        
        # Process with Docling
        converter = DocumentConverter()
        result = converter.convert(str(temp_file))
        
        # Get markdown content
        markdown_content = result.document.export_to_markdown()
        
        # Initialize tokenizer and chunker
        tokenizer = AutoTokenizer.from_pretrained("sentence-transformers/all-MiniLM-L6-v2")
        chunker = HybridChunker(
            tokenizer=tokenizer,
            max_tokens=max_tokens,
            merge_peers=True
        )
        
        # Chunk the content
        chunk_iter = chunker.chunk(dl_doc=result.document)
        chunks = list(chunk_iter)
        
        # Convert to LangChain documents
        documents = []
        for chunk in chunks:
            doc = Document(
                page_content=chunk.text,
                metadata={
                    "source": url,
                    "type": "url",
                    "chunk_index": chunk.meta.doc_items[0].self_ref.split('#')[-1] if chunk.meta.doc_items else "0"
                }
            )
            documents.append(doc)
        
        # Clean up temporary file
        if temp_file.exists():
            temp_file.unlink()
        
        return documents
    
    except Exception as e:
        raise Exception(f"Error processing URL: {str(e)}")


def ingest_url_to_vectorstore(
    url: str,
    max_words: int = 10000,
    max_tokens: int = 512
) -> dict:
    """
    Process URL and ingest into vector database
    
    Args:
        url: URL to process and ingest
        max_words: Maximum words to extract
        max_tokens: Maximum tokens per chunk
        
    Returns:
        Dictionary with ingestion results
    """
    try:
        # Process URL to documents
        documents = process_url_to_documents(url, max_words, max_tokens)
        
        if not documents:
            raise Exception("No content extracted from URL")
        
        # Initialize vector store
        vectorstore = PGVector(
            embeddings=embeddings,
            collection_name="rag_documents",
            connection=CONNECTION_STRING,
            use_jsonb=True,
        )
        
        # Add documents to vector store
        vectorstore.add_documents(documents)
        
        # Calculate embeddings count
        embeddings_count = len(documents)
        
        return {
            "success": True,
            "url": url,
            "chunks": len(documents),
            "embeddings": embeddings_count,
            "message": f"Successfully ingested content: {len(documents)} chunks, {embeddings_count} embeddings generated"
        }
    
    except Exception as e:
        return {
            "success": False,
            "url": url,
            "error": str(e),
            "message": f"Error ingesting URL: {str(e)}"
        }
