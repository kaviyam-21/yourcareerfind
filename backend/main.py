from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import asyncio
import json
from typing import AsyncGenerator
import os
from dotenv import load_dotenv

from backend.models.career_models import ChatRequest, CareerResponse
from backend.services.career_service import CareerService
from backend.utils.config import get_settings

load_dotenv()
settings = get_settings()

app = FastAPI(
    title="FindYourCareer API",
    description="AI-powered career guidance and roadmap generation",
    version="1.0.0"
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
career_service = CareerService()

@app.on_event("startup")
async def startup_event():
    """Initialize services on startup"""
    await career_service.initialize()

@app.get("/health")
async def health_check():
    return {"status": "healthy", "model_type": "local" if settings.use_local_model else "cloud"}

@app.post("/chat", response_model=CareerResponse)
async def chat_endpoint(request: ChatRequest):
    """Main chat endpoint for career guidance"""
    try:
        response = await career_service.process_chat(request.message, request.user_context)
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/chat/stream")
async def chat_stream_endpoint(request: ChatRequest):
    """Streaming chat endpoint for real-time responses"""
    async def generate_stream() -> AsyncGenerator[str, None]:
        try:
            async for chunk in career_service.stream_chat(request.message, request.user_context):
                yield f"data: {json.dumps(chunk)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(generate_stream(), media_type="text/plain")

@app.get("/roles")
async def get_available_roles():
    """Get list of available career roles from RAG database"""
    return await career_service.get_available_roles()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host=settings.api_host, port=settings.api_port)