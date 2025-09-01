#!/usr/bin/env python3
"""
Test local model inference with llama.cpp
Verifies that the quantized model works correctly
"""

import os
import subprocess
import json
import sys
from dotenv import load_dotenv

load_dotenv()

def test_local_model():
    """Test local model inference"""
    
    model_path = os.getenv('LOCAL_MODEL_PATH', 'models/quantized/phi3-mini.gguf')
    
    if not os.path.exists(model_path):
        print(f"❌ Model file not found: {model_path}")
        print("\nTo download the model:")
        print("mkdir -p models/quantized")
        print("wget https://huggingface.co/microsoft/Phi-3-mini-4k-instruct-gguf/resolve/main/Phi-3-mini-4k-instruct-q4.gguf -O models/quantized/phi3-mini.gguf")
        return False
    
    print(f"Testing local model: {model_path}")
    
    # Test prompt
    test_prompt = """You are a career advisor. A user asks: "I'm interested in data science but have no experience. What should I do?"

Respond in this JSON format:
{
  "recommendation": "Brief recommendation",
  "first_steps": ["step1", "step2", "step3"]
}"""

    # Test with llama-cpp-python CLI
    try:
        cmd = [
            "python", "-m", "llama_cpp.server",
            "--model", model_path,
            "--chat_format", "chatml",
            "--n_ctx", "2048",
            "--temp", "0.7",
            "--max_tokens", "200"
        ]
        
        print("Starting llama.cpp server test...")
        print("Command:", " ".join(cmd))
        
        # For this test, we'll use a simpler approach
        # In production, you'd want to use the actual llama-cpp-python bindings
        
        # Alternative: Direct Python binding test
        try:
            from llama_cpp import Llama
            
            llm = Llama(
                model_path=model_path,
                n_ctx=2048,
                n_threads=4,
                verbose=False
            )
            
            output = llm(
                test_prompt,
                max_tokens=200,
                temperature=0.7,
                top_p=0.9,
                stop=["</s>", "\n\n"]
            )
            
            print("✅ Local model test successful!")
            print("Sample output:")
            print(output['choices'][0]['text'])
            return True
            
        except ImportError:
            print("⚠️  llama-cpp-python not installed with Python bindings")
            print("Install with: pip install llama-cpp-python")
            return False
            
    except Exception as e:
        print(f"❌ Local model test failed: {e}")
        return False

def test_embedding_model():
    """Test sentence transformer embedding model"""
    try:
        from sentence_transformers import SentenceTransformer
        
        model_name = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
        print(f"Testing embedding model: {model_name}")
        
        model = SentenceTransformer(model_name)
        test_sentences = [
            "data science machine learning",
            "software engineering programming",
            "marketing digital campaigns"
        ]
        
        embeddings = model.encode(test_sentences)
        print(f"✅ Embedding model test successful!")
        print(f"Embedding dimension: {embeddings.shape[1]}")
        return True
        
    except Exception as e:
        print(f"❌ Embedding model test failed: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing FindYourCareer Local Components\n")
    
    embedding_success = test_embedding_model()
    print()
    
    model_success = test_local_model()
    print()
    
    if embedding_success and model_success:
        print("✅ All local components working correctly!")
        print("You can now run the full application")
    else:
        print("❌ Some components failed. Check the error messages above.")
        sys.exit(1)