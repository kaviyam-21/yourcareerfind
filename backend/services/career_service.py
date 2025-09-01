import asyncio
import json
from typing import List, Dict, Any, AsyncGenerator
import logging
from datetime import datetime

from backend.models.career_models import CareerResponse, CareerRole, Roadmap, RoadmapItem, UserContext
from backend.services.llm_service import LLMService
from backend.services.rag_service import RAGService
from backend.models.prompts import SYSTEM_PROMPT, FEW_SHOT_EXAMPLES, RESPONSE_TEMPLATE

logger = logging.getLogger(__name__)

class CareerService:
    def __init__(self):
        self.llm_service = LLMService()
        self.rag_service = RAGService()
        self.initialized = False

    async def initialize(self):
        """Initialize all services"""
        if self.initialized:
            return
        
        logger.info("Initializing CareerService...")
        await self.llm_service.initialize()
        await self.rag_service.initialize()
        self.initialized = True
        logger.info("CareerService initialized successfully")

    async def process_chat(self, message: str, user_context: UserContext = None) -> CareerResponse:
        """Process a chat message and return structured career guidance"""
        if not self.initialized:
            await self.initialize()

        # Retrieve relevant career data
        retrieved_docs = await self.rag_service.retrieve_relevant_docs(message, k=5)
        
        # Build context-aware prompt
        prompt = self._build_prompt(message, user_context, retrieved_docs)
        
        # Get LLM response
        llm_response = await self.llm_service.generate_response(prompt)
        
        # Parse and validate response
        career_response = self._parse_llm_response(llm_response, retrieved_docs)
        
        return career_response

    async def stream_chat(self, message: str, user_context: UserContext = None) -> AsyncGenerator[Dict[str, Any], None]:
        """Stream chat responses for real-time UI updates"""
        if not self.initialized:
            await self.initialize()

        # Start with retrieval status
        yield {"type": "status", "message": "Retrieving relevant career data..."}
        
        retrieved_docs = await self.rag_service.retrieve_relevant_docs(message, k=5)
        yield {"type": "status", "message": "Generating recommendations..."}
        
        prompt = self._build_prompt(message, user_context, retrieved_docs)
        
        # Stream LLM response
        async for chunk in self.llm_service.stream_response(prompt):
            yield {"type": "content", "chunk": chunk}
        
        yield {"type": "complete"}

    def _build_prompt(self, message: str, user_context: UserContext, retrieved_docs: List[Dict]) -> str:
        """Build the complete prompt with system instructions, context, and examples"""
        
        # Format retrieved documents
        context_docs = "\n".join([
            f"- {doc['title']}: {doc['content'][:200]}..."
            for doc in retrieved_docs
        ])
        
        # Format user context
        context_str = ""
        if user_context:
            context_str = f"""
User Context:
- Experience: {user_context.experience_level or 'Not specified'}
- Current Role: {user_context.current_role or 'Not specified'}
- Skills: {', '.join(user_context.skills) if user_context.skills else 'Not specified'}
- Interests: {', '.join(user_context.interests) if user_context.interests else 'Not specified'}
- Education: {user_context.education or 'Not specified'}
"""

        prompt = f"""{SYSTEM_PROMPT}

{FEW_SHOT_EXAMPLES}

Retrieved Career Information:
{context_docs}

{context_str}

User Query: {message}

Please provide career recommendations in the exact JSON format specified above."""

        return prompt

    def _parse_llm_response(self, response: str, retrieved_docs: List[Dict]) -> CareerResponse:
        """Parse LLM response into structured CareerResponse"""
        try:
            # Extract JSON from response (handle cases where model adds extra text)
            start_idx = response.find('{')
            end_idx = response.rfind('}') + 1
            json_str = response[start_idx:end_idx]
            
            response_data = json.loads(json_str)
            
            # Convert to CareerResponse model
            roles = []
            for role_data in response_data.get('roles', []):
                roadmap = Roadmap(
                    thirty_days=[RoadmapItem(**item) for item in role_data['roadmap']['thirty_days']],
                    sixty_days=[RoadmapItem(**item) for item in role_data['roadmap']['sixty_days']],
                    ninety_days=[RoadmapItem(**item) for item in role_data['roadmap']['ninety_days']]
                )
                
                role = CareerRole(
                    title=role_data['title'],
                    fit_reason=role_data['fit_reason'],
                    confidence_score=role_data.get('confidence_score', 0.8),
                    top_skills=role_data['top_skills'],
                    roadmap=roadmap,
                    resume_snippet=role_data['resume_snippet'],
                    sources=[doc['title'] for doc in retrieved_docs[:3]]  # Add source attribution
                )
                roles.append(role)
            
            return CareerResponse(
                roles=roles,
                reasoning=response_data.get('reasoning', 'Career recommendations based on your profile and interests'),
                metadata={
                    "generated_at": datetime.now().isoformat(),
                    "retrieval_docs_count": len(retrieved_docs),
                    "model_used": "local" if self.llm_service.use_local else "cloud"
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {e}")
            # Return fallback response
            return self._create_fallback_response(retrieved_docs)

    def _create_fallback_response(self, retrieved_docs: List[Dict]) -> CareerResponse:
        """Create a fallback response when parsing fails"""
        fallback_role = CareerRole(
            title="Technology Professional",
            fit_reason="Based on current technology trends and transferable skills",
            confidence_score=0.6,
            top_skills=["Problem solving", "Communication", "Technical learning", "Adaptability", "Project management"],
            roadmap=Roadmap(
                thirty_days=[
                    RoadmapItem(task="Identify target technology area", description="Research emerging tech fields", resources=["TechCrunch", "Coursera"])
                ],
                sixty_days=[
                    RoadmapItem(task="Complete foundational course", description="Build core technical skills", resources=["Udemy", "Pluralsight"])
                ],
                ninety_days=[
                    RoadmapItem(task="Build portfolio project", description="Create demonstrable work examples", resources=["GitHub", "Portfolio sites"])
                ]
            ),
            resume_snippet="Technology professional with strong problem-solving skills and commitment to continuous learning",
            sources=[doc['title'] for doc in retrieved_docs[:2]]
        )
        
        return CareerResponse(
            roles=[fallback_role],
            reasoning="Generated fallback recommendation due to processing limitations",
            metadata={"fallback": True, "generated_at": datetime.now().isoformat()}
        )

    async def get_available_roles(self) -> List[str]:
        """Get list of available career roles from vector database"""
        return await self.rag_service.get_all_role_titles()