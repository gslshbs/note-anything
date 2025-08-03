#!/bin/bash

# Personal Notes AI System Startup Script

echo "🚀 Starting Personal Notes AI Application System..."

# Check Python environment
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 is not installed, please install Python3 first"
    exit 1
fi

# Check Node.js environment
if ! command -v node &> /dev/null; then
    echo "❌ Node.js is not installed, please install Node.js first"
    exit 1
fi

# Create Python virtual environment (if not exists)
if [ ! -d "venv" ]; then
    echo "📦 Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating Python virtual environment..."
source venv/bin/activate

# Install backend dependencies
echo "📥 Installing backend dependencies..."
cd backend
pip install -r requirements.txt
cd ..

# Install frontend dependencies
echo "📥 Installing frontend dependencies..."
cd frontend
npm install
cd ..

# Database will use SQLite (no additional configuration needed)
echo "🗄️  Using SQLite as lightweight database storage"

# Create necessary directories
echo "📁 Creating media storage directories..."
mkdir -p backend/media
mkdir -p backend/chroma_db

# Set environment variables (if .env file doesn't exist)
if [ ! -f "backend/.env" ]; then
    echo "⚙️  Creating environment configuration file..."
    cat > backend/.env << EOF
LLM_BASE_URL=https://api.openai.com/v1
LLM_MODEL_NAME=gpt-3.5-turbo
VISION_MODEL_NAME=gpt-4-vision-preview
LLM_API_KEY=your-api-key-here
EOF
    echo "📝 Please edit backend/.env file to configure your LLM API key"
fi

# Build frontend
echo "🏗️  Building frontend application..."
cd frontend
npm run build
cd ..

# Start backend service
echo "🎯 Starting backend service..."
echo "   Service will run at http://localhost:8000"
echo "   Press Ctrl+C to stop the service"
echo ""

cd backend
python main.py