# FindYourCareer - AI Career Guidance Chatbot

A production-ready AI-powered career guidance chatbot that provides personalized career recommendations and actionable 30/60/90-day roadmaps using RAG (Retrieval-Augmented Generation) and fine-tuned language models.

## 🚀 Features

- **Intelligent Career Matching**: Analyzes user skills, interests, and background to suggest 2-3 optimal career paths
- **Structured Roadmaps**: Provides detailed 30/60/90-day action plans with specific tasks and resources
- **Resume-Ready Output**: Generates professional resume snippets and skill recommendations
- **Dual LLM Support**: Run locally with quantized models or use Hugging Face Inference API
- **RAG-Powered**: Uses O*NET and ESCO career databases for accurate recommendations
- **Modern UI**: Beautiful React frontend with real-time chat interface
- **Production Ready**: FastAPI backend with proper error handling and validation

## 🏗️ Architecture

```
FindYourCareer/
├── backend/                 # FastAPI backend
│   ├── api/                # API routes
│   ├── models/             # Pydantic models & prompts
│   ├── services/           # Core business logic
│   │   ├── career_service.py    # Main career guidance logic
│   │   ├── llm_service.py       # LLM integration (local/cloud)
│   │   └── rag_service.py       # Vector database & retrieval
│   └── utils/              # Configuration & utilities
├── frontend/               # React + Vite + Tailwind
│   ├── src/
│   │   ├── components/     # React components
│   │   └── styles/         # CSS & Tailwind config
├── data/                   # Career datasets
├── models/                 # Local model storage
├── scripts/                # Data ingestion & setup
├── notebooks/              # Fine-tuning notebooks
└── deployment/             # Docker & Kubernetes configs
```

## 🛠️ Quick Start

### Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **8GB+ RAM** (for local model inference)
- **Docker** (optional, for containerized deployment)

### 1. Clone & Setup

```bash
# Clone the repository
git clone <your-repo-url>
cd findyourcareer

# Create Python virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install Python dependencies
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
# Install frontend dependencies
cd frontend
npm install
cd ..
```

### 3. Initialize Vector Database

```bash
# Setup Chroma database
python scripts/setup_db.py

# Ingest career data (O*NET + ESCO)
python scripts/ingest_data.py
```

### 4. Configure Environment

Create a `.env` file in the root directory:

```env
# Model Configuration
USE_LOCAL_MODEL=true
LOCAL_MODEL_PATH=models/quantized/phi3-mini.gguf
HF_API_TOKEN=your_huggingface_token_here
HF_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct

# Vector Database
CHROMA_PERSIST_DIR=./chroma_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
```

### 5. Start Development Servers

```bash
# Terminal 1: Start FastAPI backend
uvicorn backend.main:app --reload --port 8000

# Terminal 2: Start React frontend
cd frontend && npm run dev
```

Visit `http://localhost:5173` to access the application!

## 🤖 Model Options

### Option A: Local Quantized Model (Recommended for i5 laptops)

1. **Download a quantized model**:
   ```bash
   # Create models directory
   mkdir -p models/quantized
   
   # Download Phi-3-mini quantized model (small, fast)
   wget https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF/resolve/main/phi-3-mini-4k-instruct.Q4_K_M.gguf -O models/quantized/phi3-mini.gguf
   ```

2. **Test local inference**:
   ```bash
   python scripts/test_local_inference.py
   ```

### Option B: Hugging Face Inference API

1. **Get HF API token** from [Hugging Face](https://huggingface.co/settings/tokens)
2. **Update `.env`**:
   ```env
   USE_LOCAL_MODEL=false
   HF_API_TOKEN=your_token_here
   ```

## 📊 Data Sources

The system uses two main career databases:

- **O*NET**: Comprehensive occupational information
- **ESCO**: European Skills/Competences, qualifications and Occupations

Sample data is included in `data/` directory. For production, download full datasets:

```bash
# Download O*NET data
wget https://www.onetcenter.org/dl_files/database/db_28_3_text.zip
unzip db_28_3_text.zip -d data/onet/

# Download ESCO data
wget https://ec.europa.eu/esco/api/download/export?format=xml&language=en -O data/esco.xml
```

## 🎯 Usage Examples

### Example 1: Recent Graduate
```
User: "I'm a recent computer science graduate with Python experience. 
I like solving problems and working with data."

AI Response: Recommends Data Scientist and Software Developer roles 
with specific learning paths and project suggestions.
```

### Example 2: Career Transition
```
User: "I've been in marketing for 5 years but want to transition into tech. 
I don't want to start over completely."

AI Response: Suggests Product Marketing Manager role with roadmap 
leveraging existing marketing skills while building tech knowledge.
```

## 🔧 Fine-tuning with QLoRA

For custom model training, use the provided Colab notebook:

1. **Open `notebooks/qlora_finetune.ipynb`** in Google Colab
2. **Set runtime to GPU** (T4 or better)
3. **Upload your training data** or use the synthetic examples
4. **Run all cells** to fine-tune the model
5. **Download the trained model** and convert to GGUF format

### Training Data Format

```json
{
  "messages": [
    {"role": "system", "content": "You are FindYourCareer, an expert career guidance AI..."},
    {"role": "user", "content": "I'm a recent CS graduate with Python experience..."},
    {"role": "assistant", "content": "{\"roles\": [{\"title\": \"Data Scientist\", ...}]}"}
  ]
}
```

## 🚀 Deployment

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up --build
```

### Production Deployment

```bash
# Build production frontend
cd frontend && npm run build

# Start production backend
uvicorn backend.main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 🧪 Testing

```bash
# Run backend tests
pytest tests/

# Test API endpoints
python scripts/test_local_inference.py

# Test data ingestion
python scripts/ingest_data.py --test
```

## 📈 Performance Optimization

### For i5 Laptops

1. **Use quantized models** (4-bit or 8-bit)
2. **Enable model caching** in `backend/utils/config.py`
3. **Reduce embedding dimensions** for faster retrieval
4. **Use smaller context windows** for local models

### For Production

1. **Scale with multiple workers**
2. **Use Redis for caching**
3. **Implement rate limiting**
4. **Add monitoring and logging**

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

MIT License - see LICENSE file for details

## 🆘 Troubleshooting

### Common Issues

**Q: Local model not loading?**
A: Check model path in `.env` and ensure you have sufficient RAM (8GB+)

**Q: Vector database errors?**
A: Run `python scripts/setup_db.py` to reinitialize the database

**Q: Frontend not connecting to backend?**
A: Check CORS settings and ensure backend is running on port 8000

**Q: Poor response quality?**
A: Try fine-tuning with more training data or switch to a larger model

### Getting Help

- Check the [documentation](docs/)
- Open an issue on GitHub
- Review the [architecture guide](docs/architecture.md)

## 🎉 What's Next?

- [ ] Add more career databases (LinkedIn, Indeed)
- [ ] Implement user authentication and history
- [ ] Add salary information and market trends
- [ ] Create mobile app version
- [ ] Integrate with job boards for direct applications

---

**Built with ❤️ using FastAPI, React, and AI**