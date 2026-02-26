#!/bin/bash
# Master script to run both backend and frontend

echo "🚀 Starting Pokedex Chatbot..."

# Check if we're in the correct directory
if [ ! -f "pokedex.json" ]; then
    echo "❌ Error: pokedex.json not found. Please run this script from the project root."
    exit 1
fi

# Function to cleanup on exit
cleanup() {
    echo ""
    echo "🛑 Shutting down services..."
    kill $(jobs -p) 2>/dev/null
    exit
}

trap cleanup SIGINT SIGTERM

# Start backend
echo "📦 Starting backend..."
cd backend

# Create venv if it doesn't exist
if [ ! -d "venv" ]; then
    echo "Creating Python virtual environment..."
    python3 -m venv venv
fi

# Activate venv
source venv/bin/activate

# Install dependencies
echo "Installing backend dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Create .env if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo "⚠️  Please edit backend/.env and add your OPENAI_API_KEY (or use fallback mode)"
fi

# Run ingestion if ChromaDB doesn't exist
if [ ! -d "chroma_db" ]; then
    echo "🔄 Running initial data ingestion..."
    python3 -m rag.ingest
fi

# Start API server in background
echo "Starting API server on http://localhost:8000..."
uvicorn api.main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

cd ..

# Give backend time to start
sleep 3

# Start frontend
echo "🎨 Starting frontend..."
cd frontend

# Install dependencies if node_modules doesn't exist
if [ ! -d "node_modules" ]; then
    echo "Installing frontend dependencies..."
    npm install
fi

# Start Next.js dev server
echo "Starting frontend on http://localhost:3000..."
npm run dev &
FRONTEND_PID=$!

cd ..

echo ""
echo "✅ Services started successfully!"
echo ""
echo "📍 Backend API: http://localhost:8000"
echo "📍 API Docs: http://localhost:8000/docs"
echo "📍 Frontend: http://localhost:3000"
echo ""
echo "Press Ctrl+C to stop all services"
echo ""

# Wait for background processes
wait
