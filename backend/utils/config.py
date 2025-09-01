from pydantic_settings import BaseSettings
from typing import List
import os

class Settings(BaseSettings):
    # Model configuration
    use_local_model: bool = True
    local_model_path: str = "models/quantized/phi3-mini.gguf"
    hf_api_token: str = ""
    hf_model_name: str = "microsoft/Phi-3-mini-4k-instruct"
    
    # Vector database
    chroma_persist_dir: str = "./chroma_db"
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    
    # API configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: List[str] = ["http://localhost:3000", "http://localhost:5173"]
    
    # Logging
    log_level: str = "INFO"
    enable_telemetry: bool = False
    
    # Rate limiting
    max_requests_per_minute: int = 30
    
    class Config:
        env_file = ".env"

_settings = None

def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings