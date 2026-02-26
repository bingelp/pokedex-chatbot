# Pokedex Chatbot

An intelligent chatbot that answers questions about Pokemon using Retrieval-Augmented Generation (RAG) with ChromaDB and OpenAI's LLM. Features a modern web interface and automatic fallback to deterministic responses when the LLM is unavailable.

## Features

- 🤖 **Intelligent Responses**: Uses RAG with OpenAI GPT for natural language understanding
- 📊 **Vector Database**: ChromaDB for efficient similarity search
- 🔄 **Automatic Fallback**: Deterministic pattern-matching when LLM is unavailable
- 🎨 **Modern UI**: Beautiful Next.js chatbot interface with Tailwind CSS
- ⚡ **Fast API**: High-performance FastAPI backend
- 📦 **Modular Design**: Extensible architecture for adding new features

## Question Types Supported

### Pokemon Information
- Stats queries: "What is Bulbasaur's HP?" or "What are the stats for Charizard?"
- Type queries: "What type is Pikachu?"
- Habitat queries: "What habitat is Suicune from?"
- General info: "Tell me about Gengar"
- Evolution: "What does Metapod evolve from?" or "What does Metapod evolve to?"

### Battle Information
- Type effectiveness: "What types are effective against water types?"
- Weakness queries: "What types is Charizard weak to?"
- Attack/defense: "What types can be used to attack Charizard?"

### Listing and Counting
- List by type: "List the fairy pokemon"
- Count by type: "How many grass type pokemon are there?"

## Tech Stack

### Backend
- Python 3.8+
- FastAPI - REST API framework
- ChromaDB - Vector database
- LangChain - LLM orchestration
- OpenAI API - Embeddings and chat completion

### Frontend
- Next.js 14 - React framework
- TypeScript - Type safety
- Tailwind CSS - Styling
- React Hooks - State management

## Project Structure

```
pokedex-chatbot/
├── backend/
│   ├── rag/
│   │   ├── __init__.py
│   │   ├── ingest.py          # Data ingestion and embedding
│   │   ├── query.py            # Query processing and LLM
│   │   └── fallback.py         # Deterministic fallback
│   ├── api/
│   │   ├── __init__.py
│   │   └── main.py             # FastAPI application
│   ├── requirements.txt
│   ├── .env.example
│   ├── run.sh                  # Backend startup script
│   └── chroma_db/              # ChromaDB storage (generated)
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx
│   │   └── globals.css
│   ├── components/
│   │   └── Chatbot.tsx         # Main chatbot component
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js
│   ├── postcss.config.js
│   └── next.config.js
├── pokedex.json                # Pokemon data
├── pokedex.schema.json         # Data schema
├── ARCHITECTURE.md             # Architecture documentation
└── README.md                   # This file
```

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- Node.js 18 or higher
- OpenAI API key (optional - fallback mode works without it)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create and activate virtual environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key (optional)
   ```

5. **Run data ingestion (first time only):**
   ```bash
   python -m rag.ingest
   ```
   This will create embeddings and populate ChromaDB from `pokedex.json`.

6. **Start the API server:**
   ```bash
   uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
   ```
   
   Or use the convenience script:
   ```bash
   chmod +x run.sh
   ./run.sh
   ```

The API will be available at:
- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

The frontend will be available at http://localhost:3000

### Quick Start (All-in-One)

From the root directory, you can run both backend and frontend with:

```bash
# Terminal 1 - Backend
cd backend && chmod +x run.sh && ./run.sh

# Terminal 2 - Frontend
cd frontend && npm install && npm run dev
```

## API Endpoints

### POST /ask
Ask a question about Pokemon.

**Request:**
```json
{
  "question": "What types is Charizard weak to?"
}
```

**Response:**
```json
{
  "answer": "Charizard is weak to Water, Electric, and Rock type moves.",
  "sources": [...],
  "mode": "llm"
}
```

### GET /pokemon/{name}
Get detailed information about a specific Pokemon.

### GET /health
Check API health and LLM availability.

## Configuration

### Environment Variables

Create a `.env` file in the `backend/` directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
```

If `OPENAI_API_KEY` is not set, the system automatically uses the deterministic fallback mode.

### Fallback Mode

When OpenAI API is unavailable, the system uses pattern matching and direct data lookups to answer questions. This ensures the chatbot remains functional even without LLM access.

## Development

### Adding New Metadata

The modular design allows extending Pokemon data without re-ingesting everything:

1. Update `pokedex.json` with new metadata
2. Modify `backend/rag/ingest.py` to include new fields
3. Update document creation in `create_pokemon_documents()`
4. Re-run ingestion: `python -m rag.ingest`

### Extending Question Types

To add new question patterns to the fallback:

1. Edit `backend/rag/fallback.py`
2. Add new pattern matching in the `answer()` method
3. Implement corresponding answer method

## Production Deployment

### Backend
- Set proper environment variables
- Use a production ASGI server (Gunicorn + Uvicorn)
- Configure CORS for your frontend domain
- Consider using a managed vector database

### Frontend
- Build for production: `npm run build`
- Use `npm start` or deploy to Vercel/Netlify
- Update API endpoint URL in environment variables

## Troubleshooting

**Backend won't start:**
- Ensure Python 3.8+ is installed
- Check all dependencies are installed: `pip install -r requirements.txt`
- Verify pokedex.json is in the root directory

**Frontend errors:**
- Clear node_modules: `rm -rf node_modules && npm install`
- Check that backend is running on http://localhost:8000

**ChromaDB errors:**
- Delete `chroma_db/` directory and re-run ingestion
- Ensure sufficient disk space

**No LLM responses:**
- Check OPENAI_API_KEY in .env file
- Verify API key is valid
- System will automatically use fallback mode if LLM unavailable

## License

This project is for educational purposes.

## Acknowledgments

- Pokemon data sourced from PokeAPI
- Built with OpenAI, LangChain, ChromaDB, FastAPI, and Next.js
