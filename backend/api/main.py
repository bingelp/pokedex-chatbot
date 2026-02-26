"""
FastAPI application for Pokedex Chatbot.
Provides REST API endpoints for querying Pokemon information.
"""
import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from pathlib import Path
import sys

# Add parent directory to path to import rag module
sys.path.insert(0, str(Path(__file__).parent.parent))

from rag.query import initialize_query_system
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Pokedex Chatbot API",
    description="API for querying Pokemon information using RAG",
    version="1.0.0"
)

# Configure CORS for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize query system globally
query_system = None


@app.on_event("startup")
async def startup_event():
    """Initialize the query system on startup."""
    global query_system
    print("Initializing Pokedex Query System...")
    db_path = Path(__file__).parent.parent / "chroma_db"
    query_system = initialize_query_system(str(db_path))
    print("Query system ready!")


# Request/Response models
class QuestionRequest(BaseModel):
    """Request model for asking questions."""
    question: str
    conversation_id: Optional[str] = None


class Source(BaseModel):
    """Source document information."""
    content: str
    metadata: Dict[str, Any]


class QuestionResponse(BaseModel):
    """Response model for question answers."""
    answer: str
    sources: List[Source]
    mode: str  # 'llm' or 'fallback'


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "message": "Pokedex Chatbot API",
        "status": "running",
        "llm_available": query_system.use_openai if query_system else False
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "llm_available": query_system.use_openai if query_system else False
    }


@app.post("/ask", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Ask a question about Pokemon.
    
    Args:
        request: Question request containing the user's question
        
    Returns:
        Answer with sources and mode information
    """
    if not query_system:
        raise HTTPException(status_code=503, detail="Query system not initialized")
    
    if not request.question or not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty")
    
    try:
        result = query_system.query(request.question)
        
        return QuestionResponse(
            answer=result['answer'],
            sources=[Source(**source) for source in result.get('sources', [])],
            mode=result.get('mode', 'unknown')
        )
    except Exception as e:
        print(f"Error processing question: {e}")
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.get("/pokemon/{name}")
async def get_pokemon(name: str):
    """
    Get information about a specific Pokemon by name.
    
    Args:
        name: Pokemon name
        
    Returns:
        Pokemon information
    """
    if not query_system:
        raise HTTPException(status_code=503, detail="Query system not initialized")
    
    try:
        result = query_system.get_pokemon_by_name(name)
        
        if result:
            return result
        else:
            raise HTTPException(status_code=404, detail=f"Pokemon '{name}' not found")
    except HTTPException:
        raise
    except Exception as e:
        print(f"Error fetching Pokemon: {e}")
        raise HTTPException(status_code=500, detail=f"Error fetching Pokemon: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
