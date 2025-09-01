#!/usr/bin/env python3
"""
Initialize Chroma vector database for FindYourCareer
Run this script first to set up the vector database structure
"""

import os
import sys
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import logging
from dotenv import load_dotenv

# Add backend to Python path
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_database():
    """Initialize Chroma database and collection"""
    
    # Configuration
    persist_dir = os.getenv('CHROMA_PERSIST_DIR', './chroma_db')
    embedding_model_name = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    collection_name = "career_roles"
    
    logger.info(f"Setting up database at: {persist_dir}")
    
    # Ensure directory exists
    os.makedirs(persist_dir, exist_ok=True)
    
    # Initialize Chroma client
    client = chromadb.PersistentClient(
        path=persist_dir,
        settings=Settings(anonymized_telemetry=False)
    )
    
    # Load embedding model to verify it works
    logger.info(f"Loading embedding model: {embedding_model_name}")
    try:
        embedding_model = SentenceTransformer(embedding_model_name)
        test_embedding = embedding_model.encode(["test sentence"])
        logger.info(f"Embedding model loaded successfully. Dimension: {len(test_embedding[0])}")
    except Exception as e:
        logger.error(f"Failed to load embedding model: {e}")
        return False
    
    # Create or get collection
    try:
        collection = client.get_collection(name=collection_name)
        logger.info(f"Collection '{collection_name}' already exists with {collection.count()} documents")
    except ValueError:
        # Collection doesn't exist, create it
        collection = client.create_collection(
            name=collection_name,
            metadata={
                "description": "Career roles and job descriptions for FindYourCareer RAG",
                "embedding_model": embedding_model_name,
                "created_at": "2025-09-01"
            }
        )
        logger.info(f"Created new collection: {collection_name}")
    
    logger.info("Database setup completed successfully!")
    logger.info(f"Next step: Run 'python scripts/ingest_data.py' to populate with career data")
    
    return True

if __name__ == "__main__":
    success = setup_database()
    sys.exit(0 if success else 1)