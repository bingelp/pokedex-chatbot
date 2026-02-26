# Quick Start Guide

## Option 1: Automated Setup & Run (Recommended)

```bash
# From project root
./setup.sh      # One-time setup
./run_all.sh    # Start both backend and frontend
```

## Option 2: Manual Setup

### Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env and add OPENAI_API_KEY (optional)
python3 -m rag.ingest          # Initial data ingestion
uvicorn api.main:app --reload   # Start API
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Accessing the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs

## Testing Questions

Try asking:
- "What types is Charizard weak to?"
- "What is Gengar's HP?"
- "List the fairy pokemon"
- "Tell me about Pikachu"
- "What does Squirtle evolve into?"
- "What types are effective against water type?"

## Notes

- The system works with or without OpenAI API key
- Without API key, it uses deterministic pattern matching
- ChromaDB is created on first run (takes a minute)
