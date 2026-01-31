#!/bin/bash

# Start Local Test Case Generator
# This script starts both the backend FastAPI server and opens the frontend in a browser

set -e

PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo "╔════════════════════════════════════════════════════════════╗"
echo "║     Starting Local Test Case Generator (Phase 3 Stylize)   ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Check if Python is available
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 not found. Please install Python 3.9 or higher."
    exit 1
fi

# Check if Ollama is running
echo "🔍 Checking Ollama connectivity..."
if ! curl -s http://localhost:11434/api/tags > /dev/null 2>&1; then
    echo "⚠️  Warning: Ollama is not running on localhost:11434"
    echo "   Start Ollama with: ollama serve"
    echo ""
fi

# Install backend dependencies if needed
if [ ! -d "backend/venv" ]; then
    echo "📦 Setting up Python virtual environment..."
    cd backend
    python3 -m venv venv
    source venv/bin/activate
    pip install -q -r requirements.txt
    cd ..
fi

# Activate virtual environment
echo ""
echo "🚀 Starting Backend Server..."
source backend/venv/bin/activate
cd backend

# Start FastAPI server
python3 -m uvicorn app:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

cd ..

# Wait a moment for server to start
sleep 2

# Check if backend is running
if ! curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "❌ Failed to start backend server"
    kill $BACKEND_PID 2>/dev/null || true
    exit 1
fi

echo "✅ Backend server running on http://localhost:8000"
echo ""

# Open frontend in default browser
FRONTEND_FILE="file://$(pwd)/frontend/index.html"
echo "🌐 Opening frontend in browser..."
echo "   URL: $FRONTEND_FILE"
echo ""

# Try to open in default browser (cross-platform)
if command -v open &> /dev/null; then
    # macOS
    open "$FRONTEND_FILE"
elif command -v xdg-open &> /dev/null; then
    # Linux
    xdg-open "$FRONTEND_FILE" &
elif command -v start &> /dev/null; then
    # Windows
    start "$FRONTEND_FILE"
fi

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║           Application Ready!                               ║"
echo "╠════════════════════════════════════════════════════════════╣"
echo "║                                                              ║"
echo "║  Frontend: file://$(pwd)/frontend/index.html"
echo "║  Backend:  http://localhost:8000                           ║"
echo "║  API Docs: http://localhost:8000/docs                     ║"
echo "║                                                              ║"
echo "║  Press Ctrl+C to stop the server                           ║"
echo "║                                                              ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Keep the script running
wait $BACKEND_PID
