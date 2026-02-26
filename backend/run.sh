#!/bin/bash
# Run script for Pokedex Chatbot Backend

echo "Setting up Pokedex Chatbot Backend..."

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install requirements
echo "Installing dependencies..."
pip install --upgrade pip setuptools wheel
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "No .env file found. Creating from .env.example..."
    cp .env.example .env
    echo "Please edit .env and add your OPENAI_API_KEY"
fi

# Load environment variables
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
fi

# Check if ChromaDB exists, if not run ingestion
if [ ! -d "chroma_db" ]; then
    echo "ChromaDB not found. Running data ingestion..."
    python3 -m rag.ingest
fi

# Run FastAPI server
echo "Starting FastAPI server on http://localhost:8000..."
echo "API documentation available at http://localhost:8000/docs"
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
