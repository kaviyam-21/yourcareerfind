import pytest
import asyncio
from httpx import AsyncClient
from backend.main import app

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.mark.asyncio
async def test_health_endpoint(client: AsyncClient):
    """Test health check endpoint"""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert data["status"] == "healthy"

@pytest.mark.asyncio  
async def test_chat_endpoint(client: AsyncClient):
    """Test main chat endpoint"""
    request_data = {
        "message": "I'm a computer science student interested in data science careers",
        "user_context": {
            "experience_level": "entry",
            "skills": ["Python", "Statistics"],
            "interests": ["Machine Learning", "Data Analysis"]
        }
    }
    
    response = await client.post("/chat", json=request_data)
    assert response.status_code == 200
    
    data = response.json()
    assert "roles" in data
    assert len(data["roles"]) >= 2
    assert len(data["roles"]) <= 3
    
    # Validate role structure
    for role in data["roles"]:
        assert "title" in role
        assert "fit_reason" in role
        assert "confidence_score" in role
        assert "top_skills" in role
        assert "roadmap" in role
        assert "resume_snippet" in role
        
        # Validate roadmap structure
        roadmap = role["roadmap"]
        assert "thirty_days" in roadmap
        assert "sixty_days" in roadmap
        assert "ninety_days" in roadmap

@pytest.mark.asyncio
async def test_invalid_chat_request(client: AsyncClient):
    """Test chat endpoint with invalid data"""
    request_data = {
        "message": "hi"  # Too short
    }
    
    response = await client.post("/chat", json=request_data)
    assert response.status_code == 422  # Validation error

@pytest.mark.asyncio
async def test_roles_endpoint(client: AsyncClient):
    """Test available roles endpoint"""
    response = await client.get("/roles")
    assert response.status_code == 200
    
    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0