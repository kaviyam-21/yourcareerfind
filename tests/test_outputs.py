import pytest
import json
from backend.models.career_models import CareerResponse, CareerRole, Roadmap, RoadmapItem

def test_career_response_validation():
    """Test CareerResponse model validation"""
    
    # Valid response data
    valid_data = {
        "roles": [
            {
                "title": "Data Scientist",
                "fit_reason": "Strong analytical background aligns with data science requirements",
                "confidence_score": 0.85,
                "top_skills": ["Python", "Statistics", "Machine Learning", "SQL", "Visualization"],
                "roadmap": {
                    "thirty_days": [
                        {
                            "task": "Learn Python basics", 
                            "description": "Complete Python fundamentals course",
                            "resources": ["Coursera", "Python.org"]
                        }
                    ],
                    "sixty_days": [
                        {
                            "task": "Build first project",
                            "description": "Create a data analysis project", 
                            "resources": ["Kaggle", "GitHub"]
                        }
                    ],
                    "ninety_days": [
                        {
                            "task": "Apply for roles",
                            "description": "Target junior data scientist positions",
                            "resources": ["LinkedIn", "AngelList"] 
                        }
                    ]
                },
                "resume_snippet": "Aspiring data scientist with Python skills and project portfolio",
                "sources": ["O*NET Data Science", "Industry Report"]
            }
        ],
        "reasoning": "Recommendation based on analytical interests and technical aptitude",
        "metadata": {"generated_at": "2025-09-01T10:00:00"}
    }
    
    # Should validate successfully
    response = CareerResponse(**valid_data)
    assert len(response.roles) == 1
    assert response.roles[0].title == "Data Scientist"

def test_invalid_confidence_score():
    """Test validation of confidence score bounds"""
    
    with pytest.raises(ValueError):
        CareerRole(
            title="Test Role",
            fit_reason="Test reason", 
            confidence_score=1.5,  # Invalid: > 1.0
            top_skills=["skill1", "skill2"],
            roadmap=Roadmap(thirty_days=[], sixty_days=[], ninety_days=[]),
            resume_snippet="Test snippet",
            sources=[]
        )

def test_minimum_roles_requirement():
    """Test that response requires at least 2 roles"""
    
    with pytest.raises(ValueError):
        CareerResponse(
            roles=[],  # Invalid: minimum 2 roles required
            reasoning="Test reasoning"
        )

def test_roadmap_item_structure():
    """Test roadmap item validation"""
    
    # Valid roadmap item
    item = RoadmapItem(
        task="Learn Python",
        description="Complete Python fundamentals",
        resources=["Coursera", "Python.org"]
    )
    
    assert item.task == "Learn Python"
    assert len(item.resources) == 2

def test_output_format_compliance():
    """Test that outputs match expected resume-friendly format"""
    
    sample_response = {
        "roles": [
            {
                "title": "Data Scientist",
                "fit_reason": "Technical background aligns with data science requirements", 
                "confidence_score": 0.88,
                "top_skills": ["Python", "Statistics", "ML", "SQL", "Visualization"],
                "roadmap": {
                    "thirty_days": [{"task": "Learn pandas", "description": "Master data manipulation", "resources": ["DataCamp"]}],
                    "sixty_days": [{"task": "Build project", "description": "Create portfolio piece", "resources": ["Kaggle"]}], 
                    "ninety_days": [{"task": "Apply for jobs", "description": "Target entry-level roles", "resources": ["LinkedIn"]}]
                },
                "resume_snippet": "Data science professional with Python and machine learning expertise",
                "sources": ["O*NET"]
            },
            {
                "title": "Software Engineer", 
                "fit_reason": "Programming skills transfer well to software development",
                "confidence_score": 0.82,
                "top_skills": ["Programming", "Algorithms", "Testing", "Git", "Problem Solving"],
                "roadmap": {
                    "thirty_days": [{"task": "Learn frameworks", "description": "Master web frameworks", "resources": ["Docs"]}],
                    "sixty_days": [{"task": "Build apps", "description": "Create portfolio apps", "resources": ["GitHub"]}],
                    "ninety_days": [{"task": "Interview prep", "description": "Practice coding interviews", "resources": ["LeetCode"]}]
                },
                "resume_snippet": "Software engineer with full-stack development and problem-solving skills",
                "sources": ["ESCO"]
            }
        ],
        "reasoning": "Both roles leverage technical background with clear progression paths"
    }
    
    response = CareerResponse(**sample_response)
    
    # Test resume snippet format (should be concise and professional)
    for role in response.roles:
        snippet = role.resume_snippet
        assert len(snippet) > 20  # Substantial content
        assert len(snippet) < 150  # Concise
        assert not snippet.startswith("I am")  # Professional third-person format
        assert "." in snippet or snippet.endswith("skills") or snippet.endswith("experience")  # Proper format

def test_json_serialization():
    """Test that responses can be serialized to JSON"""
    
    sample_data = {
        "roles": [
            {
                "title": "Test Role",
                "fit_reason": "Test fit",
                "confidence_score": 0.8,
                "top_skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
                "roadmap": {
                    "thirty_days": [{"task": "task1", "description": "desc1", "resources": ["res1"]}],
                    "sixty_days": [{"task": "task2", "description": "desc2", "resources": ["res2"]}],
                    "ninety_days": [{"task": "task3", "description": "desc3", "resources": ["res3"]}]
                },
                "resume_snippet": "Professional with relevant skills",
                "sources": ["source1"]
            },
            {
                "title": "Test Role 2", 
                "fit_reason": "Test fit 2",
                "confidence_score": 0.75,
                "top_skills": ["skill1", "skill2", "skill3", "skill4", "skill5"],
                "roadmap": {
                    "thirty_days": [{"task": "task1", "description": "desc1", "resources": []}],
                    "sixty_days": [{"task": "task2", "description": "desc2", "resources": []}],
                    "ninety_days": [{"task": "task3", "description": "desc3", "resources": []}]
                },
                "resume_snippet": "Professional with complementary skills",
                "sources": []
            }
        ],
        "reasoning": "Test reasoning"
    }
    
    response = CareerResponse(**sample_data)
    
    # Should serialize to JSON without errors
    json_str = response.model_dump_json()
    assert isinstance(json_str, str)
    
    # Should deserialize back to same data
    parsed = json.loads(json_str)
    assert parsed["roles"][0]["title"] == "Test Role"