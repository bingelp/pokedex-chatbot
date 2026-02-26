"""
Data ingestion module for Pokedex RAG system.
Handles loading Pokemon data and creating embeddings for ChromaDB.
"""
import json
import os
from pathlib import Path
from typing import List, Dict, Any
import chromadb
from chromadb.config import Settings
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from langchain.docstore.document import Document


class PokedexIngestor:
    """Handles ingestion of Pokedex data into ChromaDB."""
    
    def __init__(self, data_path: str, db_path: str = "./chroma_db"):
        """
        Initialize the ingestor.
        
        Args:
            data_path: Path to the pokedex.json file
            db_path: Path to store ChromaDB data
        """
        self.data_path = data_path
        self.db_path = db_path
        self.data = None
        
    def load_data(self) -> Dict[str, Any]:
        """Load the pokedex JSON data."""
        with open(self.data_path, 'r') as f:
            self.data = json.load(f)
        return self.data
    
    def create_pokemon_documents(self) -> List[Document]:
        """
        Create Document objects for each Pokemon.
        Each Pokemon becomes a single document to preserve record integrity.
        """
        if not self.data:
            self.load_data()
        
        documents = []
        
        for pokemon in self.data['pokemon']:
            # Create a comprehensive text representation of the Pokemon
            types_str = ", ".join(pokemon['types'])
            
            # Build stats string
            stats = pokemon['stats']
            stats_str = f"HP: {stats['hp']}, Attack: {stats['attack']}, Defense: {stats['defense']}, Special Attack: {stats['special_attack']}, Special Defense: {stats['special_defense']}, Speed: {stats['speed']}"
            
            # Build abilities string
            abilities_str = ", ".join(pokemon.get('abilities', []))
            
            # Create text content
            content = f"""Pokemon: {pokemon['name']}
ID: {pokemon['id']}
Category: {pokemon.get('category', 'Unknown')}
Generation: {pokemon.get('generation', 'Unknown')}
Types: {types_str}
Height: {pokemon.get('height', 'Unknown')} meters
Weight: {pokemon.get('weight', 'Unknown')} kg
Habitat: {pokemon.get('habitat', 'Unknown')}
Evolves From: {pokemon.get('evolves_from', 'None')}
Legendary: {'Yes' if pokemon.get('is_legendary', False) else 'No'}
Mythical: {'Yes' if pokemon.get('is_mythical', False) else 'No'}
Stats: {stats_str}
Abilities: {abilities_str}
Description: {pokemon.get('description', 'No description available')}"""
            
            # Create metadata for filtering
            metadata = {
                'id': pokemon['id'],
                'name': pokemon['name'],
                'types': types_str,
                'category': pokemon.get('category', ''),
                'generation': pokemon.get('generation', ''),
                'habitat': pokemon.get('habitat', ''),
                'evolves_from': pokemon.get('evolves_from', 'None'),
                'is_legendary': pokemon.get('is_legendary', False),
                'is_mythical': pokemon.get('is_mythical', False),
                'hp': stats['hp'],
                'attack': stats['attack'],
                'defense': stats['defense'],
                'special_attack': stats['special_attack'],
                'special_defense': stats['special_defense'],
                'speed': stats['speed'],
                'doc_type': 'pokemon'
            }
            
            documents.append(Document(page_content=content, metadata=metadata))
        
        return documents
    
    def create_type_effectiveness_documents(self) -> List[Document]:
        """
        Create Document objects for type effectiveness information.
        Each type's effectiveness becomes a single document.
        """
        if not self.data:
            self.load_data()
        
        documents = []
        damage_info = self.data['damage']
        
        for type_info in self.data['type_effectiveness']:
            type_name = type_info['name']
            
            # Build effectiveness text
            immune_str = ", ".join(type_info.get('immune', [])) or "None"
            weak_to_str = ", ".join(type_info.get('weak_to', [])) or "None"
            strong_against_str = ", ".join(type_info.get('strong_against', [])) or "None"
            
            content = f"""Type: {type_name}
Immune to (takes 0x damage from): {immune_str}
Weak to (takes {damage_info['weak_to']['multiplier']}x damage from): {weak_to_str}
Strong against (deals {damage_info['strong_against']['multiplier']}x damage to): {strong_against_str}

When attacking:
- Super effective ({damage_info['strong_against']['multiplier']}x damage) against: {strong_against_str}
- Not very effective ({damage_info['weak_to']['multiplier']}x damage) against: {weak_to_str}
- No effect ({damage_info['immune']['multiplier']}x damage) against: {immune_str}

For dual-type Pokemon: {damage_info['notes']}"""
            
            metadata = {
                'type_name': type_name,
                'immune': ", ".join(type_info.get('immune', [])),
                'weak_to': ", ".join(type_info.get('weak_to', [])),
                'strong_against': ", ".join(type_info.get('strong_against', [])),
                'doc_type': 'type_effectiveness'
            }
            
            documents.append(Document(page_content=content, metadata=metadata))
        
        return documents
    
    def ingest(self, use_openai: bool = True) -> Chroma:
        """
        Ingest all data into ChromaDB.
        
        Args:
            use_openai: Whether to use OpenAI embeddings (requires API key)
            
        Returns:
            Chroma vectorstore instance
        """
        print("Loading Pokedex data...")
        self.load_data()
        
        print("Creating Pokemon documents...")
        pokemon_docs = self.create_pokemon_documents()
        print(f"Created {len(pokemon_docs)} Pokemon documents")
        
        print("Creating type effectiveness documents...")
        type_docs = self.create_type_effectiveness_documents()
        print(f"Created {len(type_docs)} type effectiveness documents")
        
        all_documents = pokemon_docs + type_docs
        
        print("Initializing ChromaDB...")
        
        # Initialize embeddings
        if use_openai:
            try:
                embeddings = OpenAIEmbeddings()
                print("Using OpenAI embeddings")
            except Exception as e:
                print(f"Warning: Could not initialize OpenAI embeddings: {e}")
                print("Falling back to default embeddings")
                embeddings = None
        else:
            embeddings = None
        
        # Create or load ChromaDB collection
        if embeddings:
            vectorstore = Chroma.from_documents(
                documents=all_documents,
                embedding=embeddings,
                persist_directory=self.db_path,
                collection_name="pokedex"
            )
        else:
            # Use ChromaDB's default embeddings if OpenAI not available
            client = chromadb.PersistentClient(path=self.db_path)
            collection = client.get_or_create_collection(
                name="pokedex",
                metadata={"hnsw:space": "cosine"}
            )
            
            # Add documents manually
            for doc in all_documents:
                collection.add(
                    documents=[doc.page_content],
                    metadatas=[doc.metadata],
                    ids=[f"{doc.metadata['doc_type']}_{doc.metadata.get('id', doc.metadata.get('type_name'))}"]
                )
            
            vectorstore = None
        
        print(f"Successfully ingested {len(all_documents)} documents into ChromaDB")
        return vectorstore
    
    def update_pokemon(self, pokemon_id: int, updated_data: Dict[str, Any]):
        """
        Update an existing Pokemon entry in the vector database.
        This allows for extensibility without re-ingesting everything.
        
        Args:
            pokemon_id: The ID of the Pokemon to update
            updated_data: Dictionary containing updated Pokemon data
        """
        # This is a placeholder for future extensibility
        # Implementation would involve updating the specific document in ChromaDB
        pass


def main():
    """Main function to run ingestion."""
    # Get the path to pokedex.json (relative to backend directory)
    current_dir = Path(__file__).parent.parent
    data_path = current_dir.parent / "pokedex.json"
    db_path = current_dir / "chroma_db"
    
    # Check if OpenAI API key is set
    api_key = os.getenv("OPENAI_API_KEY")
    use_openai = bool(api_key)
    
    if not use_openai:
        print("Warning: OPENAI_API_KEY not set. Using default embeddings.")
    
    ingestor = PokedexIngestor(str(data_path), str(db_path))
    ingestor.ingest(use_openai=use_openai)
    print("Ingestion complete!")


if __name__ == "__main__":
    main()
