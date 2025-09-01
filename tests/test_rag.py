import pytest
import asyncio
import os
from backend.services.rag_service import RAGService

@pytest.fixture
async def rag_service():
    service = RAGService()
    await service.initialize()
    return service

@pytest.mark.asyncio
async def test_rag_initialization(rag_service):
    """Test RAG service initialization"""
    assert rag_service.collection is not None
    assert rag_service.embedding_model is not None
    
    stats = await rag_service.get_collection_stats()
    assert stats["total_documents"] > 0

@pytest.mark.asyncio
async def test_document_retrieval(rag_service):
    """Test document retrieval functionality"""
    query = "data science machine learning python"
    docs = await rag_service.retrieve_relevant_docs(query, k=3)
    
    assert len(docs) <= 3
    assert len(docs) > 0
    
    # Check document structure
    for doc in docs:
        assert "content" in doc
        assert "title" in doc
        assert "source" in doc
        assert "relevance_score" in doc
        assert 0 <= doc["relevance_score"] <= 1

@pytest.mark.asyncio
async def test_retrieval_relevance(rag_service):
    """Test that retrieval returns relevant results"""
    # Test specific domain queries
    test_cases = [
        ("software engineering programming", ["Software Engineer", "Developer"]),
        ("marketing digital campaigns", ["Marketing", "Digital"]),
        ("data analysis statistics", ["Data", "Analyst", "Statistics"])
    ]
    
    for query, expected_terms in test_cases:
        docs = await rag_service.retrieve_relevant_docs(query, k=2)
        
        # Check that at least one result contains expected terms
        found_relevant = False
        for doc in docs:
            title_lower = doc["title"].lower()
            content_lower = doc["content"].lower()
            
            if any(term.lower() in title_lower or term.lower() in content_lower 
                   for term in expected_terms):
                found_relevant = True
                break
        
        assert found_relevant, f"No relevant results found for query: {query}"

@pytest.mark.asyncio
async def test_document_upsert(rag_service):
    """Test adding new documents to the collection"""
    initial_count = rag_service.collection.count()
    
    new_docs = [
        {
            "title": "Test Role",
            "content": "This is a test career role for testing purposes",
            "source": "Test",
            "category": "Test",
            "experience_level": "entry"
        }
    ]
    
    await rag_service.upsert_documents(new_docs)
    
    new_count = rag_service.collection.count()
    assert new_count > initial_count