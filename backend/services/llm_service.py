import os
import asyncio
import subprocess
import json
from typing import Optional, AsyncGenerator
import logging
from huggingface_hub import InferenceClient
from backend.utils.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

class LLMService:
    def __init__(self):
        self.use_local = settings.use_local_model
        self.local_model_path = settings.local_model_path
        self.hf_model_name = settings.hf_model_name
        self.hf_client = None
        self.llama_cpp_process = None

    async def initialize(self):
        """Initialize the appropriate LLM backend"""
        if self.use_local:
            await self._initialize_local_model()
        else:
            await self._initialize_cloud_model()

    async def _initialize_local_model(self):
        """Initialize local llama.cpp inference"""
        if not os.path.exists(self.local_model_path):
            raise FileNotFoundError(f"Local model not found: {self.local_model_path}")
        
        logger.info(f"Initializing local model: {self.local_model_path}")
        # Test model loading
        test_result = await self._test_local_inference()
        if not test_result:
            raise RuntimeError("Failed to initialize local model")

    async def _initialize_cloud_model(self):
        """Initialize Hugging Face Inference API client"""
        if not settings.hf_api_token:
            raise ValueError("HF_API_TOKEN required for cloud inference")
        
        self.hf_client = InferenceClient(
            model=self.hf_model_name,
            token=settings.hf_api_token
        )
        logger.info(f"Initialized cloud model: {self.hf_model_name}")

    async def generate_response(self, prompt: str) -> str:
        """Generate response using configured LLM backend"""
        if self.use_local:
            return await self._generate_local_response(prompt)
        else:
            return await self._generate_cloud_response(prompt)

    async def _generate_local_response(self, prompt: str) -> str:
        """Generate response using local llama.cpp"""
        cmd = [
            "llama-cpp-python", "-m", self.local_model_path,
            "--prompt", prompt,
            "--max-tokens", "1000",
            "--temperature", "0.7",
            "--top-p", "0.9",
            "--stop", "<|end|>",
            "--format", "json"
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                logger.error(f"llama.cpp error: {stderr.decode()}")
                raise RuntimeError("Local model inference failed")
            
            return stdout.decode().strip()
            
        except Exception as e:
            logger.error(f"Local inference error: {e}")
            raise

    async def _generate_cloud_response(self, prompt: str) -> str:
        """Generate response using Hugging Face Inference API"""
        try:
            response = await asyncio.to_thread(
                self.hf_client.text_generation,
                prompt,
                max_new_tokens=1000,
                temperature=0.7,
                top_p=0.9,
                return_full_text=False
            )
            return response
        except Exception as e:
            logger.error(f"Cloud inference error: {e}")
            raise

    async def stream_response(self, prompt: str) -> AsyncGenerator[str, None]:
        """Stream response tokens for real-time UI updates"""
        if self.use_local:
            # For local models, simulate streaming by chunking the response
            response = await self._generate_local_response(prompt)
            words = response.split()
            for i in range(0, len(words), 3):  # Chunk by 3 words
                chunk = " ".join(words[i:i+3]) + " "
                yield chunk
                await asyncio.sleep(0.1)  # Simulate streaming delay
        else:
            # Use HF streaming API
            try:
                stream = await asyncio.to_thread(
                    self.hf_client.text_generation,
                    prompt,
                    max_new_tokens=1000,
                    temperature=0.7,
                    stream=True
                )
                for token in stream:
                    yield token.token.text
            except Exception as e:
                logger.error(f"Streaming error: {e}")
                yield f"Error: {str(e)}"

    async def _test_local_inference(self) -> bool:
        """Test local model inference"""
        try:
            test_prompt = "Hello, respond with 'OK' if you can understand this."
            response = await self._generate_local_response(test_prompt)
            return "OK" in response.upper()
        except:
            return False