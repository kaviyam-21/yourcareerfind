# 🚀 FindYourCareer Quick Start Guide

Get your AI career guidance chatbot running in 5 minutes!

## Prerequisites

- **Python 3.11+**
- **Node.js 20+**
- **8GB+ RAM** (for local model inference)

## Option 1: Automated Setup (Recommended)

### Windows
```bash
# Run the automated setup script
scripts\setup.bat
```

### macOS/Linux
```bash
# Make script executable and run
chmod +x scripts/setup.sh
./scripts/setup.sh
```

## Option 2: Manual Setup

### 1. Clone & Setup Environment
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup Frontend
```bash
cd frontend
npm install
cd ..
```

### 3. Initialize Database
```bash
python scripts/setup_db.py
python scripts/ingest_data.py
```

### 4. Configure Model

**Option A: Local Model (Recommended for i5 laptops)**
```bash
# Download quantized model
mkdir -p models/quantized
wget https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF/resolve/main/phi-3-mini-4k-instruct.Q4_K_M.gguf -O models/quantized/phi3-mini.gguf
```

**Option B: Hugging Face API**
1. Get API token from [Hugging Face](https://huggingface.co/settings/tokens)
2. Create `.env` file:
```env
USE_LOCAL_MODEL=false
HF_API_TOKEN=your_token_here
```

### 5. Start the Application

**Terminal 1: Backend**
```bash
uvicorn backend.main:app --reload --port 8000
```

**Terminal 2: Frontend**
```bash
cd frontend && npm run dev
```

### 6. Access the Application

Visit `http://localhost:5173` in your browser!

## 🎯 First Use

1. **Describe your background**: "I'm a recent CS graduate with Python experience"
2. **Add your profile**: Fill in skills, interests, and experience level
3. **Get recommendations**: Receive 2-3 career paths with detailed roadmaps
4. **Follow the roadmap**: Use the 30/60/90-day action plans

## 🔧 Troubleshooting

### Common Issues

**"Model not found" error**
- Download a quantized model to `models/quantized/`
- Or set `USE_LOCAL_MODEL=false` in `.env`

**"Database error"**
- Run `python scripts/setup_db.py` to reinitialize

**"Frontend not loading"**
- Ensure backend is running on port 8000
- Check CORS settings in `.env`

**"Poor performance on i5"**
- Use quantized models (4-bit or 8-bit)
- Reduce embedding dimensions
- Close other applications

### Getting Help

- Check the [full README](README.md)
- Review [system prompts](docs/system_prompts.md)
- Open an issue on GitHub

## 🎉 What's Next?

- **Fine-tune the model**: Use the [QLoRA notebook](notebooks/qlora_finetune.ipynb)
- **Add more data**: Download full O*NET and ESCO datasets
- **Deploy to production**: Use Docker or cloud platforms
- **Customize prompts**: Modify `backend/models/prompts.py`

---

**Happy career planning! 🎯**
