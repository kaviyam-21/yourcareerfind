#!/bin/bash
# Convert fine-tuned model to GGUF format for local inference
# Run this after downloading your fine-tuned model from Colab

set -e

MODEL_DIR="./findyourcareer-phi3-qlora"
OUTPUT_DIR="./models/quantized"
GGUF_NAME="findyourcareer-phi3-q4.gguf"

echo "🔄 Converting fine-tuned model to GGUF format..."

# Check if model directory exists
if [ ! -d "$MODEL_DIR" ]; then
    echo "❌ Model directory not found: $MODEL_DIR"
    echo "Please extract your fine-tuned model first:"
    echo "tar -xzf findyourcareer_model.tar.gz"
    exit 1
fi

# Create output directory
mkdir -p "$OUTPUT_DIR"

# Clone llama.cpp if not exists
if [ ! -d "llama.cpp" ]; then
    echo "📥 Cloning llama.cpp..."
    git clone https://github.com/ggerganov/llama.cpp.git
    cd llama.cpp
    make clean && make -j
    cd ..
fi

# Install conversion dependencies
echo "📦 Installing conversion dependencies..."
pip install -q gguf torch transformers

# Convert to GGUF
echo "🔧 Converting to GGUF format..."
python llama.cpp/convert-hf-to-gguf.py \
    --outfile "$OUTPUT_DIR/$GGUF_NAME" \
    --outtype q4_0 \
    "$MODEL_DIR"

# Verify the conversion
if [ -f "$OUTPUT_DIR/$GGUF_NAME" ]; then
    echo "✅ Conversion successful!"
    echo "📁 GGUF model saved to: $OUTPUT_DIR/$GGUF_NAME"
    echo "📊 Model size: $(du -h "$OUTPUT_DIR/$GGUF_NAME" | cut -f1)"
    echo ""
    echo "🎯 Next steps:"
    echo "1. Update your .env file:"
    echo "   LOCAL_MODEL_PATH=$OUTPUT_DIR/$GGUF_NAME"
    echo "2. Test with: python scripts/test_local_inference.py"
    echo "3. Start the API: uvicorn backend.main:app --reload"
else
    echo "❌ Conversion failed!"
    exit 1
fi