@echo off
setlocal enabledelayedexpansion

echo 🚀 Setting up FindYourCareer...
echo.

REM Check if Python 3.11+ is installed
echo [INFO] Checking Python version...
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Python not found
    exit /b 1
)

for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
echo [SUCCESS] Python %PYTHON_VERSION% found

REM Check if Node.js is installed
echo [INFO] Checking Node.js version...
node --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Node.js not found
    exit /b 1
)

for /f "tokens=1" %%i in ('node --version') do set NODE_VERSION=%%i
echo [SUCCESS] Node.js %NODE_VERSION% found

REM Create necessary directories
echo [INFO] Creating necessary directories...
if not exist "models\quantized" mkdir "models\quantized"
if not exist "models\local" mkdir "models\local"
if not exist "data\onet" mkdir "data\onet"
if not exist "data\esco" mkdir "data\esco"
if not exist "logs" mkdir "logs"
echo [SUCCESS] Directories created

REM Setup environment file
echo [INFO] Setting up environment configuration...
if not exist ".env" (
    (
        echo # Model Configuration
        echo USE_LOCAL_MODEL=true
        echo LOCAL_MODEL_PATH=models/quantized/phi3-mini.gguf
        echo HF_API_TOKEN=your_huggingface_token_here
        echo HF_MODEL_NAME=microsoft/Phi-3-mini-4k-instruct
        echo.
        echo # Vector Database
        echo CHROMA_PERSIST_DIR=./chroma_db
        echo EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
        echo.
        echo # API Configuration
        echo API_HOST=0.0.0.0
        echo API_PORT=8000
        echo CORS_ORIGINS=["http://localhost:3000", "http://localhost:5173"]
        echo.
        echo # Logging
        echo LOG_LEVEL=INFO
        echo ENABLE_TELEMETRY=false
        echo.
        echo # Rate Limiting
        echo MAX_REQUESTS_PER_MINUTE=30
    ) > .env
    echo [SUCCESS] Environment file created (.env)
    echo [WARNING] Please update .env with your Hugging Face API token if using cloud inference
) else (
    echo [WARNING] Environment file already exists
)

REM Create virtual environment
echo [INFO] Setting up Python virtual environment...
if not exist "venv" (
    python -m venv venv
    echo [SUCCESS] Virtual environment created
) else (
    echo [WARNING] Virtual environment already exists
)

REM Activate virtual environment and install dependencies
echo [INFO] Installing Python dependencies...
call venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
echo [SUCCESS] Python dependencies installed

REM Setup frontend
echo [INFO] Setting up frontend...
cd frontend
if not exist "node_modules" (
    npm install
    echo [SUCCESS] Frontend dependencies installed
) else (
    echo [WARNING] Frontend dependencies already installed
)
cd ..

REM Setup database
echo [INFO] Setting up vector database...
call venv\Scripts\activate.bat
python scripts\setup_db.py
python scripts\ingest_data.py
echo [SUCCESS] Database initialized with sample data

REM Download sample model (optional)
echo [INFO] Would you like to download a sample quantized model? (y/N)
set /p response=
if /i "%response%"=="y" (
    echo [INFO] Downloading Phi-3-mini quantized model...
    powershell -Command "Invoke-WebRequest -Uri 'https://huggingface.co/TheBloke/Phi-3-mini-4k-instruct-GGUF/resolve/main/phi-3-mini-4k-instruct.Q4_K_M.gguf' -OutFile 'models\quantized\phi3-mini.gguf'"
    if exist "models\quantized\phi3-mini.gguf" (
        echo [SUCCESS] Model downloaded successfully
    ) else (
        echo [WARNING] Failed to download model. Please download manually.
    )
) else (
    echo [WARNING] Skipping model download. You can download models manually later.
)

echo.
echo 🎉 Setup completed successfully!
echo.
echo Next steps:
echo 1. Update .env with your Hugging Face API token (if using cloud inference)
echo 2. Download a quantized model to models\quantized\ (if using local inference)
echo 3. Start the development servers:
echo    Terminal 1: uvicorn backend.main:app --reload --port 8000
echo    Terminal 2: cd frontend ^&^& npm run dev
echo 4. Visit http://localhost:5173 to use the application
echo.
echo For more information, see README.md

pause
