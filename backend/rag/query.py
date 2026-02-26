"""
Query module for Pokedex RAG system.
Handles querying the vector database and generating responses using LLM.
"""
import os
from typing import List, Optional, Dict, Any
import chromadb
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain.prompts import PromptTemplate
from pathlib import Path


class PokedexQuery:
    """Handles querying the Pokedex vector database and generating responses."""
    
    def __init__(self, db_path: str = "./chroma_db"):
        """
        Initialize the query system.
        
        Args:
            db_path: Path to ChromaDB data
        """
        self.db_path = db_path
        self.vectorstore = None
        self.llm = None
        self.qa_chain = None
        self.use_openai = bool(os.getenv("OPENAI_API_KEY"))
        
        self._initialize()
    
    def _initialize(self):
        """Initialize the vector store and LLM."""
        if self.use_openai:
            try:
                # Initialize OpenAI embeddings
                embeddings = OpenAIEmbeddings()
                
                # Load existing ChromaDB
                self.vectorstore = Chroma(
                    persist_directory=self.db_path,
                    embedding_function=embeddings,
                    collection_name="pokedex"
                )
                
                # Initialize LLM
                self.llm = ChatOpenAI(
                    model="gpt-3.5-turbo",
                    temperature=0.2
                )
                
                # Create QA chain with custom prompt
                prompt_template = """You are a helpful Pokedex assistant. Use ONLY the context provided below to answer questions about Pokemon. Do not use external knowledge.

If the answer cannot be found in the context, say "I don't have enough information to answer that question based on the Pokedex data."

Context: {context}

Question: {question}

Answer:"""
                
                PROMPT = PromptTemplate(
                    template=prompt_template,
                    input_variables=["context", "question"]
                )
                
                self.qa_chain = RetrievalQA.from_chain_type(
                    llm=self.llm,
                    chain_type="stuff",
                    retriever=self.vectorstore.as_retriever(
                        search_kwargs={"k": 5}
                    ),
                    chain_type_kwargs={"prompt": PROMPT},
                    return_source_documents=True
                )
                
                print("Initialized with OpenAI LLM")
            except Exception as e:
                print(f"Failed to initialize OpenAI: {e}")
                self.use_openai = False
                self._initialize_fallback()
        else:
            self._initialize_fallback()
    
    def _initialize_fallback(self):
        """Initialize with ChromaDB only for fallback mode."""
        try:
            client = chromadb.PersistentClient(path=self.db_path)
            self.collection = client.get_collection(name="pokedex")
            print("Initialized with deterministic fallback (no LLM)")
        except Exception as e:
            print(f"Error initializing ChromaDB: {e}")
            raise
    
    def query(self, question: str) -> Dict[str, Any]:
        """
        Query the Pokedex with a natural language question.
        
        Args:
            question: The user's question
            
        Returns:
            Dictionary containing the answer and source documents
        """
        if self.use_openai and self.qa_chain:
            return self._query_with_llm(question)
        else:
            return self._query_fallback(question)
    
    def _query_with_llm(self, question: str) -> Dict[str, Any]:
        """Query using the LLM-based RAG system."""
        try:
            result = self.qa_chain.invoke({"query": question})
            
            return {
                "answer": result['result'],
                "sources": [
                    {
                        "content": doc.page_content,
                        "metadata": doc.metadata
                    }
                    for doc in result.get('source_documents', [])
                ],
                "mode": "llm"
            }
        except Exception as e:
            print(f"Error querying with LLM: {e}")
            # Fall back to deterministic mode
            return self._query_fallback(question)
    
    def _query_fallback(self, question: str) -> Dict[str, Any]:
        """Query using deterministic fallback (no LLM)."""
        # Import fallback module
        from .fallback import DeterministicFallback
        
        fallback = DeterministicFallback(self.collection)
        return fallback.answer(question)
    
    def get_pokemon_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific Pokemon by name.
        
        Args:
            name: Pokemon name
            
        Returns:
            Dictionary containing Pokemon data or None if not found
        """
        if self.use_openai and self.vectorstore:
            results = self.vectorstore.similarity_search(
                f"Pokemon: {name}",
                k=1,
                filter={"doc_type": "pokemon"}
            )
            if results:
                return {
                    "content": results[0].page_content,
                    "metadata": results[0].metadata
                }
        else:
            results = self.collection.query(
                query_texts=[f"Pokemon: {name}"],
                n_results=1,
                where={"doc_type": "pokemon"}
            )
            if results['documents'] and results['documents'][0]:
                return {
                    "content": results['documents'][0][0],
                    "metadata": results['metadatas'][0][0]
                }
        
        return None


def initialize_query_system(db_path: str = None) -> PokedexQuery:
    """
    Initialize the query system.
    
    Args:
        db_path: Optional path to ChromaDB directory
        
    Returns:
        PokedexQuery instance
    """
    if db_path is None:
        current_dir = Path(__file__).parent.parent
        db_path = str(current_dir / "chroma_db")
    
    return PokedexQuery(db_path)
