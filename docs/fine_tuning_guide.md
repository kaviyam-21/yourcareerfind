# QLoRA Fine-tuning Guide for FindYourCareer

This guide walks you through the complete process of fine-tuning a language model for career guidance using QLoRA.

## 🎯 Overview

The fine-tuning process involves:
1. **Training**: Fine-tune a base model (Phi-3-mini) with career guidance data
2. **Conversion**: Convert the fine-tuned model to GGUF format for local inference
3. **Integration**: Use the custom model in your FindYourCareer application

## 🚀 Step 1: Prepare Your Environment

### Option A: Google Colab (Recommended)

1. **Open Google Colab**
   - Go to [colab.research.google.com](https://colab.research.google.com)
   - Create a new notebook

2. **Upload the Fine-tuning Notebook**
   - Download `notebooks/qlora_finetune.ipynb` from your project
   - Upload it to Google Colab: `File > Upload notebook`

3. **Set Runtime Configuration**
   - Go to `Runtime > Change runtime type`
   - Set **Hardware accelerator** to `GPU`
   - Choose `T4` or better (V100, A100 for faster training)
   - Set **Runtime shape** to `High-RAM` if available

### Option B: RunPod or Local GPU

If you have access to a GPU server:
```bash
# Clone the repository
git clone <your-repo>
cd findyourcareer

# Install fine-tuning dependencies
pip install transformers==4.36.0 peft==0.7.1 trl==0.7.4 bitsandbytes==0.41.3 accelerate==0.25.0 datasets==2.15.0 wandb
```

## 🔧 Step 2: Configure the Notebook

### 1. Update Configuration

In the notebook, update these variables:

```python
# Configuration
MODEL_NAME = "microsoft/Phi-3-mini-4k-instruct"  # Base model
OUTPUT_DIR = "./findyourcareer-phi3-qlora"       # Output directory
HF_TOKEN = "your_hugging_face_token_here"        # Your HF token
```

### 2. Get Hugging Face Token

1. Go to [Hugging Face Settings](https://huggingface.co/settings/tokens)
2. Create a new token with `write` permissions
3. Copy the token and replace `your_hugging_face_token_here`

### 3. Prepare Training Data

The notebook includes sample training data. For better results, expand it:

```python
# Add more training examples
training_data = [
    # Existing examples...
    {
        "messages": [
            {"role": "system", "content": "You are FindYourCareer, an expert career guidance AI. Provide personalized career recommendations with actionable roadmaps in JSON format."},
            {"role": "user", "content": "I'm a nurse with 3 years experience. I want to move into healthcare technology."},
            {"role": "assistant", "content": '{"roles": [{"title": "Clinical Informatics Specialist", "fit_reason": "Nursing background provides healthcare domain expertise for tech transition", "confidence_score": 0.89, "top_skills": ["Healthcare knowledge", "Clinical workflows", "Data analysis", "System implementation", "User training"], "roadmap": {"thirty_days": [{"task": "Learn healthcare IT basics", "description": "Understand EHR systems and healthcare data", "resources": ["HIMSS courses", "Epic training"]}], "sixty_days": [{"task": "Study clinical informatics", "description": "Learn healthcare data management", "resources": ["AMIA courses", "Healthcare IT blogs"]}], "ninety_days": [{"task": "Network with health IT professionals", "description": "Connect with industry professionals", "resources": ["LinkedIn", "HIMSS events"]}]}, "resume_snippet": "Registered Nurse transitioning to clinical informatics with 3+ years patient care experience"}]}'}
        ]
    },
    # Add 20-50 more diverse examples...
]
```

## 🏋️ Step 3: Run the Fine-tuning

### 1. Execute All Cells

Run all cells in the notebook in order:

1. **Install Dependencies** - Installs required packages
2. **Configuration** - Sets up model and HF token
3. **Create Training Data** - Prepares the dataset
4. **Load Model** - Loads base model with QLoRA config
5. **LoRA Configuration** - Applies LoRA adapters
6. **Format Dataset** - Prepares data for training
7. **Training Configuration** - Sets up training parameters
8. **Start Training** - Begins fine-tuning process
9. **Test Model** - Tests the fine-tuned model
10. **Save Model** - Prepares for download

### 2. Monitor Training

During training, you'll see:
- Loss curves decreasing
- Training progress updates
- GPU memory usage

**Expected Training Time:**
- **T4 GPU**: 2-4 hours
- **V100 GPU**: 1-2 hours
- **A100 GPU**: 30-60 minutes

### 3. Download the Model

After training completes:
1. The notebook will create `findyourcareer_model.tar.gz`
2. Download it to your local machine
3. The file will be ~200-500MB

## 🔄 Step 4: Convert to GGUF Format

### 1. Extract the Model

```bash
# Extract the downloaded model
tar -xzf findyourcareer_model.tar.gz
```

### 2. Run Conversion Script

```bash
# Make script executable (Linux/macOS)
chmod +x scripts/convert_to_gguf.sh

# Run conversion
./scripts/convert_to_gguf.sh
```

**For Windows:**
```bash
# Install dependencies manually
pip install gguf torch transformers

# Clone llama.cpp
git clone https://github.com/ggerganov/llama.cpp.git
cd llama.cpp
# Follow llama.cpp installation instructions
cd ..

# Run conversion manually
python llama.cpp/convert-hf-to-gguf.py \
    --outfile "./models/quantized/findyourcareer-phi3-q4.gguf" \
    --outtype q4_0 \
    "./findyourcareer-phi3-qlora"
```

### 3. Verify Conversion

The script will create:
- `models/quantized/findyourcareer-phi3-q4.gguf` (~1-2GB)

## 🎯 Step 5: Integrate with FindYourCareer

### 1. Update Configuration

Edit your `.env` file:

```env
# Model Configuration
USE_LOCAL_MODEL=true
LOCAL_MODEL_PATH=models/quantized/findyourcareer-phi3-q4.gguf
```

### 2. Test the Model

```bash
# Test local inference
python scripts/test_local_inference.py
```

### 3. Start the Application

```bash
# Start backend
uvicorn backend.main:app --reload --port 8000

# Start frontend (in another terminal)
cd frontend && npm run dev
```

## 📊 Training Data Guidelines

### Quality Examples

Create diverse training examples covering:

1. **Recent Graduates**
   - CS, Engineering, Business graduates
   - Different skill levels and interests

2. **Career Transitions**
   - Marketing → Tech
   - Healthcare → Tech
   - Sales → Product Management
   - Teaching → Corporate Training

3. **Skill-Based Queries**
   - "I know Python and SQL"
   - "I'm good at problem-solving"
   - "I have leadership experience"

4. **Industry-Specific**
   - Finance, Healthcare, Education
   - Startups, Enterprise, Consulting

### Example Training Data Structure

```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are FindYourCareer, an expert career guidance AI. Provide personalized career recommendations with actionable roadmaps in JSON format."
    },
    {
      "role": "user",
      "content": "I'm a teacher with 5 years experience. I want to move into corporate training or instructional design."
    },
    {
      "role": "assistant",
      "content": "{\"roles\": [{\"title\": \"Instructional Designer\", \"fit_reason\": \"Teaching experience provides strong foundation for instructional design\", \"confidence_score\": 0.92, \"top_skills\": [\"Curriculum development\", \"Learning design\", \"Adult education\", \"Technology integration\", \"Assessment design\"], \"roadmap\": {\"thirty_days\": [{\"task\": \"Learn instructional design principles\", \"description\": \"Study adult learning theory and design methodologies\", \"resources\": [\"ATD courses\", \"Instructional Design books\"]}], \"sixty_days\": [{\"task\": \"Master e-learning tools\", \"description\": \"Learn authoring tools like Articulate and Captivate\", \"resources\": [\"Articulate 360 trial\", \"YouTube tutorials\"]}], \"ninety_days\": [{\"task\": \"Build portfolio\", \"description\": \"Create sample courses and projects\", \"resources\": [\"Portfolio templates\", \"Freelance platforms\"]}]}, \"resume_snippet\": \"Experienced educator transitioning to instructional design with 5+ years curriculum development experience\"}]}"
    }
  ]
}
```

## 🔧 Troubleshooting

### Common Issues

**"CUDA out of memory"**
- Reduce `per_device_train_batch_size` to 1
- Increase `gradient_accumulation_steps` to 8
- Use smaller model (Phi-3-mini instead of larger models)

**"Training loss not decreasing"**
- Check training data quality
- Increase learning rate slightly
- Add more diverse examples

**"Model not generating JSON"**
- Ensure all training examples have proper JSON format
- Add more examples with structured outputs
- Check system prompt consistency

**"Conversion to GGUF fails"**
- Ensure you have enough disk space
- Update llama.cpp to latest version
- Check model directory structure

### Performance Optimization

**For Faster Training:**
- Use A100 or V100 GPU
- Increase batch size if memory allows
- Use gradient checkpointing
- Enable mixed precision (bf16)

**For Better Quality:**
- Use more training examples (50-100+)
- Ensure diverse scenarios
- Validate JSON format in all examples
- Test with various user inputs

## 📈 Next Steps After Fine-tuning

### 1. Evaluate Model Performance

Test with various scenarios:
```python
test_cases = [
    "I'm a recent CS graduate with Python experience",
    "I want to transition from sales to product management",
    "I have 10 years in healthcare, want to move to tech",
    "I'm good at Excel and data analysis"
]
```

### 2. Iterate and Improve

- **Add more training data** based on weak areas
- **Adjust hyperparameters** (learning rate, epochs)
- **Try different base models** (Mistral, Llama, etc.)

### 3. Deploy to Production

- **Convert to GGUF** for local deployment
- **Use Hugging Face Inference API** for cloud deployment
- **Set up monitoring** for response quality

### 4. Scale Up

- **Collect real user data** for better training
- **Implement A/B testing** between models
- **Add more career domains** and specializations

## 🎉 Success Metrics

Your fine-tuned model should:

✅ **Generate valid JSON** consistently  
✅ **Provide relevant career recommendations**  
✅ **Create actionable roadmaps**  
✅ **Match user background** appropriately  
✅ **Include specific resources** and next steps  

---

**Happy fine-tuning! 🚀**
