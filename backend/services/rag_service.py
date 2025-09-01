import chromadb
from chromadb.config import Settings
import pandas as pd
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
import logging
import os

from backend.utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class RAGService:
    def __init__(self):
        self.chroma_client = None
        self.collection = None
        self.embedding_model = None
        self.collection_name = "career_roles"

    async def initialize(self):
        """Initialize Chroma database and embedding model"""
        logger.info("Initializing RAG service...")
        
        # Initialize Chroma client with persistence
        self.chroma_client = chromadb.PersistentClient(
            path=settings.chroma_persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Load embedding model
        self.embedding_model = SentenceTransformer(settings.embedding_model)
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection(name=self.collection_name)
            logger.info(f"Loaded existing collection: {self.collection_name}")
        except ValueError:
            # Collection doesn't exist, create it
            self.collection = self.chroma_client.create_collection(
                name=self.collection_name,
                metadata={"description": "Career roles and descriptions for RAG"}
            )
            logger.info(f"Created new collection: {self.collection_name}")
            
            # If empty, trigger data ingestion
            if self.collection.count() == 0:
                logger.info("Collection is empty, ingesting sample data...")
                await self._ingest_sample_data()

    async def retrieve_relevant_docs(self, query: str, k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve relevant documents for a given query"""
        if not self.collection:
            raise RuntimeError("RAG service not initialized")

        # Generate query embedding
        query_embedding = self.embedding_model.encode([query]).tolist()[0]
        
        # Query the collection
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=k,
            include=['documents', 'metadatas', 'distances']
        )
        
        # Format results
        docs = []
        for i, (doc, metadata, distance) in enumerate(zip(
            results['documents'][0],
            results['metadatas'][0],
            results['distances'][0]
        )):
            docs.append({
                'content': doc,
                'title': metadata.get('title', f'Document {i+1}'),
                'source': metadata.get('source', 'Unknown'),
                'relevance_score': 1 - distance,  # Convert distance to similarity
                'metadata': metadata
            })
        
        logger.info(f"Retrieved {len(docs)} relevant documents for query: {query[:50]}...")
        return docs

    async def _ingest_sample_data(self):
        """Ingest sample career data if collection is empty"""
        sample_data = [
            {
                "title": "Data Scientist",
                "content": "Data Scientists analyze complex data to help organizations make informed decisions. Key skills include Python, R, SQL, machine learning, statistics, and data visualization. Typical responsibilities include data collection, cleaning, analysis, model building, and presenting insights to stakeholders.",
                "source": "O*NET",
                "category": "Technology",
                "experience_level": "entry_to_senior"
            },
            {
                "title": "Software Engineer",
                "content": "Software Engineers design, develop, and maintain software applications and systems. Core skills include programming languages (Python, Java, JavaScript), software architecture, debugging, testing, and version control. Work involves coding, code review, system design, and collaboration with cross-functional teams.",
                "source": "ESCO",
                "category": "Technology",
                "experience_level": "entry_to_senior"
            },
            {
                "title": "Product Manager",
                "content": "Product Managers oversee product development from conception to launch. Essential skills include market research, user experience design, project management, data analysis, and stakeholder communication. Responsibilities include defining product roadmaps, coordinating with engineering teams, and analyzing user feedback.",
                "source": "O*NET",
                "category": "Business",
                "experience_level": "mid_to_senior"
            },
            {
                "title": "UX Designer",
                "content": "UX Designers create intuitive and engaging user experiences for digital products. Key skills include user research, wireframing, prototyping, usability testing, and design tools (Figma, Sketch). Work involves conducting user interviews, creating design mockups, and collaborating with developers and product teams.",
                "source": "ESCO",
                "category": "Design",
                "experience_level": "entry_to_senior"
            },
            {
                "title": "Marketing Manager",
                "content": "Marketing Managers develop and execute marketing strategies to promote products and services. Core skills include digital marketing, content creation, analytics, campaign management, and brand strategy. Responsibilities include market research, campaign development, budget management, and performance analysis.",
                "source": "O*NET",
                "category": "Business",
                "experience_level": "mid_to_senior"
            },
            {
                "title": "Data Analyst",
                "content": "Data Analysts collect, process, and analyze data to support business decisions. Key skills include Excel, SQL, Python/R, data visualization, and statistical analysis. Work involves creating reports, building dashboards, identifying trends, and presenting findings to stakeholders.",
                "source": "ESCO",
                "category": "Analytics",
                "experience_level": "entry_to_mid"
            }
        ]
        
        # Generate embeddings and upsert
        documents = [item["content"] for item in sample_data]
        embeddings = self.embedding_model.encode(documents).tolist()
        
        self.collection.upsert(
            documents=documents,
            embeddings=embeddings,
            metadatas=sample_data,
            ids=[f"role_{i}" for i in range(len(sample_data))]
        )
        
        logger.info(f"Ingested {len(sample_data)} sample career roles")

    async def get_all_role_titles(self) -> List[str]:
        """Get all available career role titles"""
        if not self.collection:
            return []
        
        results = self.collection.get(include=['metadatas'])
        return [meta.get('title', 'Unknown') for meta in results['metadatas']]

async def upsert_documents(self, documents: List[Dict[str, Any]]):
        """Upsert new documents into the vector database"""
        if not self.collection:
            raise RuntimeError("RAG service not initialized")
        
        contents = [doc["content"] for doc in documents]
        embeddings = self.embedding_model.encode(contents).tolist()
        
        self.collection.upsert(
            documents=contents,
            embeddings=embeddings,
            metadatas=[{k: v for k, v in doc.items() if k != "content"} for doc in documents],
            ids=[f"doc_{i}_{hash(doc['content'])}" for i, doc in enumerate(documents)]
        )
        
        logger.info(f"Upserted {len(documents)} documents")

    async def get_collection_stats(self) -> Dict[str, Any]:
        """Get statistics about the current collection"""
        if not self.collection:
            return {"error": "Collection not initialized"}
        
        count = self.collection.count()
        sample = self.collection.peek(limit=3)
        
        return {
            "total_documents": count,
            "sample_titles": [meta.get('title', 'Unknown') for meta in sample.get('metadatas', [])],
            "collection_name": self.collection_name
        }