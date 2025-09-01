# QLoRA Fine-tuning Quick Reference

## 🚀 Quick Start Commands

### 1. Setup (Google Colab)
```python
# Upload notebook to Colab
# Set Runtime > Hardware accelerator > GPU (T4+)
# Update these variables in notebook:
MODEL_NAME = "microsoft/Phi-3-mini-4k-instruct"
HF_TOKEN = "your_hugging_face_token_here"
OUTPUT_DIR = "./findyourcareer-phi3-qlora"
```

### 2. Run Training
```python
# Execute all cells in order
# Monitor training progress
# Download findyourcareer_model.tar.gz when complete
```

### 3. Convert to GGUF
```bash
# Extract model
tar -xzf findyourcareer_model.tar.gz

# Convert (Linux/macOS)
chmod +x scripts/convert_to_gguf.sh
./scripts/convert_to_gguf.sh

# Convert (Windows)
pip install gguf torch transformers
git clone https://github.com/ggerganov/llama.cpp.git
python llama.cpp/convert-hf-to-gguf.py \
    --outfile "./models/quantized/findyourcareer-phi3-q4.gguf" \
    --outtype q4_0 \
    "./findyourcareer-phi3-qlora"
```

### 4. Integrate with App
```bash
# Update .env
echo "LOCAL_MODEL_PATH=models/quantized/findyourcareer-phi3-q4.gguf" >> .env

# Test model
python scripts/test_local_inference.py

# Start app
uvicorn backend.main:app --reload --port 8000
```

## 📊 Training Parameters

### Model Configuration
```python
# QLoRA Settings
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)

# LoRA Settings
lora_config = LoraConfig(
    r=16,                    # Rank
    lora_alpha=32,           # Alpha scaling
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    lora_dropout=0.1,
    bias="none",
    task_type="CAUSAL_LM"
)
```

### Training Arguments
```python
training_args = TrainingArguments(
    output_dir="./findyourcareer-phi3-qlora",
    num_train_epochs=3,              # Training epochs
    per_device_train_batch_size=1,   # Batch size per device
    gradient_accumulation_steps=4,   # Gradient accumulation
    learning_rate=2e-4,              # Learning rate
    bf16=True,                       # Mixed precision
    gradient_checkpointing=True,     # Memory optimization
    warmup_ratio=0.03,               # Warmup ratio
    max_grad_norm=0.3,               # Gradient clipping
    save_strategy="epoch",           # Save every epoch
    logging_steps=10                 # Log every 10 steps
)
```

## 📝 Training Data Format

### Example Structure
```json
{
  "messages": [
    {
      "role": "system",
      "content": "You are FindYourCareer, an expert career guidance AI. Provide personalized career recommendations with actionable roadmaps in JSON format."
    },
    {
      "role": "user", 
      "content": "I'm a recent CS graduate with Python experience. I like solving problems and working with data."
    },
    {
      "role": "assistant",
      "content": "{\"roles\": [{\"title\": \"Data Scientist\", \"fit_reason\": \"CS background and Python skills provide strong foundation\", \"confidence_score\": 0.88, \"top_skills\": [\"Python programming\", \"Statistical analysis\", \"Machine learning\", \"Data visualization\", \"SQL\"], \"roadmap\": {\"thirty_days\": [{\"task\": \"Complete pandas mastery course\", \"description\": \"Master data manipulation\", \"resources\": [\"DataCamp\", \"Pandas docs\"]}], \"sixty_days\": [{\"task\": \"Build ML project\", \"description\": \"Apply skills to real dataset\", \"resources\": [\"Kaggle\", \"GitHub\"]}], \"ninety_days\": [{\"task\": \"Apply to data roles\", \"description\": \"Target junior positions\", \"resources\": [\"LinkedIn\", \"AngelList\"]}]}, \"resume_snippet\": \"CS graduate with Python expertise and ML project experience\"}], \"reasoning\": \"Technical foundation aligns well with data science requirements\"}"
    }
  ]
}
```

## 🔧 Troubleshooting Commands

### Memory Issues
```python
# Reduce batch size
per_device_train_batch_size=1

# Increase gradient accumulation
gradient_accumulation_steps=8

# Enable gradient checkpointing
gradient_checkpointing=True
```

### Training Issues
```python
# Increase learning rate
learning_rate=3e-4

# Add more warmup
warmup_ratio=0.1

# Reduce epochs
num_train_epochs=2
```

### Conversion Issues
```bash
# Check disk space
df -h

# Verify model structure
ls -la findyourcareer-phi3-qlora/

# Update llama.cpp
cd llama.cpp && git pull && make clean && make -j
```

## 📈 Performance Metrics

### Expected Results
- **Training Loss**: Should decrease from ~2.0 to ~0.5
- **Training Time**: 2-4 hours on T4, 1-2 hours on V100
- **Model Size**: ~200-500MB (fine-tuned), ~1-2GB (GGUF)
- **Inference Speed**: ~5-10 seconds per response

### Quality Indicators
- ✅ Generates valid JSON consistently
- ✅ Provides relevant career recommendations
- ✅ Creates actionable roadmaps
- ✅ Matches user background appropriately
- ✅ Includes specific resources and next steps

## 🎯 Next Steps Checklist

- [ ] **Download model** from Colab
- [ ] **Extract model** to local machine
- [ ] **Convert to GGUF** format
- [ ] **Update .env** configuration
- [ ] **Test model** with sample queries
- [ ] **Start application** with custom model
- [ ] **Evaluate performance** with real users
- [ ] **Iterate** based on feedback
- [ ] **Scale up** with more training data

## 📞 Quick Help

### Common Issues
1. **CUDA OOM**: Reduce batch size, increase gradient accumulation
2. **Training loss not decreasing**: Check data quality, increase learning rate
3. **Invalid JSON**: Validate all training examples
4. **Conversion fails**: Check disk space, update llama.cpp

### Resources
- [Full Fine-tuning Guide](fine_tuning_guide.md)
- [System Prompts Documentation](system_prompts.md)
- [QLoRA Paper](https://arxiv.org/abs/2305.14314)
- [Hugging Face PEFT Documentation](https://huggingface.co/docs/peft)

---

**Need help? Check the full guide or open an issue! 🚀**
