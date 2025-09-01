from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class ExperienceLevel(str, Enum):
    ENTRY = "entry"
    MID = "mid"
    SENIOR = "senior"
    EXECUTIVE = "executive"

class UserContext(BaseModel):
    experience_level: Optional[ExperienceLevel] = None
    current_role: Optional[str] = None
    skills: List[str] = []
    interests: List[str] = []
    education: Optional[str] = None
    location: Optional[str] = None

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=10, max_length=2000)
    user_context: Optional[UserContext] = None

class RoadmapItem(BaseModel):
    task: str
    description: str
    resources: List[str] = []

class Roadmap(BaseModel):
    thirty_days: List[RoadmapItem]
    sixty_days: List[RoadmapItem]
    ninety_days: List[RoadmapItem]

class CareerRole(BaseModel):
    title: str
    fit_reason: str
    confidence_score: float = Field(..., ge=0.0, le=1.0)
    top_skills: List[str]
    roadmap: Roadmap
    resume_snippet: str
    sources: List[str]

class CareerResponse(BaseModel):
    roles: List[CareerRole] = Field(..., min_items=2, max_items=3)
    reasoning: str
    metadata: Dict[str, Any] = {}