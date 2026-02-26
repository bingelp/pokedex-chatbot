#!/bin/bash
# Script to ingest/re-ingest Pokemon data into ChromaDB

cd backend

# Activate virtual environment
if [ -d "venv" ]; then
    source venv/bin/activate
else
    echo "Virtual environment not found. Please run backend/run.sh first."
    exit 1
fi

# Load environment variables
if [ -f ".env" ]; then
    export $(grep -v '^#' .env | xargs)
fi

echo "🔄 Running data ingestion..."
python3 -m rag.ingest

echo "✅ Ingestion complete!"
