"""
Deterministic fallback module for when LLM is not available.
Provides rule-based answers to common question patterns.
"""
import re
from typing import Dict, Any, List, Optional
import json
from pathlib import Path


class DeterministicFallback:
    """Provides deterministic answers when LLM is unavailable."""
    
    def __init__(self, collection=None):
        """
        Initialize the fallback system.
        
        Args:
            collection: ChromaDB collection for querying
        """
        self.collection = collection
        self.pokedex_data = None
        self._load_pokedex_data()
    
    def _load_pokedex_data(self):
        """Load the original pokedex.json for deterministic lookups."""
        try:
            current_dir = Path(__file__).parent.parent.parent
            data_path = current_dir / "pokedex.json"
            with open(data_path, 'r') as f:
                self.pokedex_data = json.load(f)
        except Exception as e:
            print(f"Warning: Could not load pokedex.json: {e}")
            self.pokedex_data = {"pokemon": [], "type_effectiveness": [], "damage": {}}
    
    def answer(self, question: str) -> Dict[str, Any]:
        """
        Provide a deterministic answer to the question.
        
        Args:
            question: The user's question
            
        Returns:
            Dictionary containing answer and sources
        """
        question_lower = question.lower()
        
        # Try to extract Pokemon name
        pokemon_name = self._extract_pokemon_name(question_lower)
        
        # Pattern matching for different question types
        if re.search(r'\bweak\s+to\b|\bweakness(es)?\b', question_lower):
            return self._answer_weak_to(pokemon_name, question_lower)
        
        elif re.search(r'\beffective\s+against\b|\bstrong\s+against\b', question_lower):
            return self._answer_effective_against(question_lower)
        
        elif re.search(r'\b(hp|health|hit\s+points?)\b', question_lower):
            return self._answer_stat(pokemon_name, 'hp')
        
        elif re.search(r'\battack\b|\batk\b', question_lower) and not re.search(r'special', question_lower):
            return self._answer_stat(pokemon_name, 'attack')
        
        elif re.search(r'\bdefense\b|\bdef\b', question_lower) and not re.search(r'special', question_lower):
            return self._answer_stat(pokemon_name, 'defense')
        
        elif re.search(r'\bspecial\s+attack\b|\bsp\.?\s*atk\b', question_lower):
            return self._answer_stat(pokemon_name, 'special_attack')
        
        elif re.search(r'\bspecial\s+defense\b|\bsp\.?\s*def\b', question_lower):
            return self._answer_stat(pokemon_name, 'special_defense')
        
        elif re.search(r'\bspeed\b', question_lower):
            return self._answer_stat(pokemon_name, 'speed')
        
        elif re.search(r'\bstats?\b', question_lower):
            return self._answer_all_stats(pokemon_name)
        
        elif re.search(r'\btype(s)?\b', question_lower) and pokemon_name:
            return self._answer_pokemon_type(pokemon_name)
        
        elif re.search(r'\bhabitat\b', question_lower):
            return self._answer_habitat(pokemon_name)
        
        elif re.search(r'\bevolve(s)?\s+from\b', question_lower):
            return self._answer_evolves_from(pokemon_name)
        
        elif re.search(r'\bevolve(s)?\s+(to|into)\b', question_lower):
            return self._answer_evolves_to(pokemon_name)
        
        elif re.search(r'\blist\b.*\btype\b|\btype\b.*\bpokemon\b', question_lower):
            return self._answer_list_by_type(question_lower)
        
        elif re.search(r'\bhow\s+many\b.*\btype\b', question_lower):
            return self._answer_count_by_type(question_lower)
        
        elif re.search(r'\btell\s+me\s+about\b|\bwhat\s+is\b|\bwho\s+is\b', question_lower) and pokemon_name:
            return self._answer_about_pokemon(pokemon_name)
        
        # Default: try to find relevant documents from vector DB
        return self._answer_generic(question)
    
    def _extract_pokemon_name(self, question: str) -> Optional[str]:
        """Extract Pokemon name from question."""
        if not self.pokedex_data:
            return None
        
        # Try to find any Pokemon name mentioned in the question
        for pokemon in self.pokedex_data['pokemon']:
            name = pokemon['name'].lower()
            if name in question:
                return name
        
        return None
    
    def _extract_type_name(self, question: str) -> Optional[str]:
        """Extract type name from question."""
        if not self.pokedex_data:
            return None
        
        type_names = [t['name'].lower() for t in self.pokedex_data['type_effectiveness']]
        
        for type_name in type_names:
            if type_name in question:
                return type_name
        
        return None
    
    def _find_pokemon(self, name: str) -> Optional[Dict[str, Any]]:
        """Find Pokemon by name."""
        if not self.pokedex_data:
            return None
        
        for pokemon in self.pokedex_data['pokemon']:
            if pokemon['name'].lower() == name.lower():
                return pokemon
        
        return None
    
    def _find_type_effectiveness(self, type_name: str) -> Optional[Dict[str, Any]]:
        """Find type effectiveness by type name."""
        if not self.pokedex_data:
            return None
        
        for type_info in self.pokedex_data['type_effectiveness']:
            if type_info['name'].lower() == type_name.lower():
                return type_info
        
        return None
    
    def _answer_weak_to(self, pokemon_name: Optional[str], question: str) -> Dict[str, Any]:
        """Answer questions about weaknesses."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                types = pokemon['types']
                weaknesses = set()
                
                for ptype in types:
                    type_eff = self._find_type_effectiveness(ptype)
                    if type_eff and 'weak_to' in type_eff:
                        weaknesses.update(type_eff['weak_to'])
                
                if weaknesses:
                    answer = f"{pokemon_name.capitalize()} (type: {', '.join(types)}) is weak to: {', '.join(sorted(weaknesses))}"
                else:
                    answer = f"{pokemon_name.capitalize()} has no specific weaknesses listed."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't determine which Pokemon you're asking about. Please specify a Pokemon name.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_effective_against(self, question: str) -> Dict[str, Any]:
        """Answer questions about type effectiveness."""
        type_name = self._extract_type_name(question)
        
        if type_name:
            type_eff = self._find_type_effectiveness(type_name)
            if type_eff:
                strong = type_eff.get('strong_against', [])
                if strong:
                    answer = f"{type_name.capitalize()} type moves are effective against: {', '.join(strong)}"
                else:
                    answer = f"{type_name.capitalize()} type moves have no super effective matchups."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Type: {type_name}", "metadata": {"type_name": type_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't determine which type you're asking about. Please specify a Pokemon type.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_stat(self, pokemon_name: Optional[str], stat: str) -> Dict[str, Any]:
        """Answer questions about a specific stat."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                stat_value = pokemon['stats'].get(stat)
                stat_display = stat.replace('_', ' ').title()
                answer = f"{pokemon_name.capitalize()}'s {stat_display} is {stat_value}."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_all_stats(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Answer questions about all stats."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                stats = pokemon['stats']
                answer = f"""{pokemon_name.capitalize()}'s stats:
- HP: {stats['hp']}
- Attack: {stats['attack']}
- Defense: {stats['defense']}
- Special Attack: {stats['special_attack']}
- Special Defense: {stats['special_defense']}
- Speed: {stats['speed']}"""
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_pokemon_type(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Answer questions about Pokemon type."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                types = pokemon['types']
                answer = f"{pokemon_name.capitalize()} is a {'/'.join([t.capitalize() for t in types])} type Pokemon."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_habitat(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Answer questions about habitat."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                habitat = pokemon.get('habitat', 'Unknown')
                answer = f"{pokemon_name.capitalize()} is found in {habitat} habitat."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_evolves_from(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Answer questions about evolution source."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                evolves_from = pokemon.get('evolves_from', 'None')
                if evolves_from == 'None':
                    answer = f"{pokemon_name.capitalize()} doesn't evolve from any Pokemon - it's a base form."
                else:
                    answer = f"{pokemon_name.capitalize()} evolves from {evolves_from}."
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_evolves_to(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Answer questions about evolution target."""
        if pokemon_name:
            # Find Pokemon that evolve from this one
            evolutions = []
            for pokemon in self.pokedex_data['pokemon']:
                if pokemon.get('evolves_from', '').lower() == pokemon_name.lower():
                    evolutions.append(pokemon['name'])
            
            if evolutions:
                answer = f"{pokemon_name.capitalize()} evolves into: {', '.join([e.capitalize() for e in evolutions])}"
            else:
                answer = f"{pokemon_name.capitalize()} doesn't evolve into any other Pokemon, or it's the final evolution."
            
            return {
                "answer": answer,
                "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                "mode": "fallback"
            }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_list_by_type(self, question: str) -> Dict[str, Any]:
        """List Pokemon of a specific type."""
        type_name = self._extract_type_name(question)
        
        if type_name:
            matching_pokemon = []
            for pokemon in self.pokedex_data['pokemon']:
                if type_name.lower() in [t.lower() for t in pokemon['types']]:
                    matching_pokemon.append(pokemon['name'])
            
            if matching_pokemon:
                # Limit to first 20 to avoid overwhelming response
                if len(matching_pokemon) > 20:
                    answer = f"Here are some {type_name.capitalize()} type Pokemon: {', '.join([p.capitalize() for p in matching_pokemon[:20]])}... and {len(matching_pokemon) - 20} more."
                else:
                    answer = f"{type_name.capitalize()} type Pokemon: {', '.join([p.capitalize() for p in matching_pokemon])}"
            else:
                answer = f"No {type_name.capitalize()} type Pokemon found."
            
            return {
                "answer": answer,
                "sources": [{"content": f"Type: {type_name}", "metadata": {"type_name": type_name}}],
                "mode": "fallback"
            }
        
        return {
            "answer": "I couldn't determine which type you're asking about.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_count_by_type(self, question: str) -> Dict[str, Any]:
        """Count Pokemon of a specific type."""
        type_name = self._extract_type_name(question)
        
        if type_name:
            count = sum(1 for pokemon in self.pokedex_data['pokemon'] 
                       if type_name.lower() in [t.lower() for t in pokemon['types']])
            
            answer = f"There are {count} {type_name.capitalize()} type Pokemon in the Pokedex."
            
            return {
                "answer": answer,
                "sources": [{"content": f"Type: {type_name}", "metadata": {"type_name": type_name}}],
                "mode": "fallback"
            }
        
        return {
            "answer": "I couldn't determine which type you're asking about.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_about_pokemon(self, pokemon_name: Optional[str]) -> Dict[str, Any]:
        """Provide general information about a Pokemon."""
        if pokemon_name:
            pokemon = self._find_pokemon(pokemon_name)
            if pokemon:
                types_str = '/'.join([t.capitalize() for t in pokemon['types']])
                stats = pokemon['stats']
                
                answer = f"""{pokemon_name.capitalize()} - {pokemon.get('category', 'Unknown')} (#{pokemon['id']})
Type: {types_str}
{pokemon.get('description', 'No description available')}

Stats: HP {stats['hp']}, Attack {stats['attack']}, Defense {stats['defense']}, Sp.Atk {stats['special_attack']}, Sp.Def {stats['special_defense']}, Speed {stats['speed']}
Height: {pokemon.get('height', 'Unknown')}m, Weight: {pokemon.get('weight', 'Unknown')}kg
Habitat: {pokemon.get('habitat', 'Unknown')}"""
                
                return {
                    "answer": answer,
                    "sources": [{"content": f"Pokemon: {pokemon_name}", "metadata": {"name": pokemon_name}}],
                    "mode": "fallback"
                }
        
        return {
            "answer": "I couldn't find that Pokemon. Please check the name and try again.",
            "sources": [],
            "mode": "fallback"
        }
    
    def _answer_generic(self, question: str) -> Dict[str, Any]:
        """Generic answer using vector similarity if available."""
        if self.collection:
            try:
                results = self.collection.query(
                    query_texts=[question],
                    n_results=3
                )
                
                if results['documents'] and results['documents'][0]:
                    # Return the most relevant document
                    answer = f"Based on the Pokedex data:\n\n{results['documents'][0][0]}"
                    sources = [
                        {"content": doc, "metadata": meta}
                        for doc, meta in zip(results['documents'][0], results['metadatas'][0])
                    ]
                    
                    return {
                        "answer": answer,
                        "sources": sources,
                        "mode": "fallback"
                    }
            except Exception as e:
                print(f"Error querying ChromaDB: {e}")
        
        return {
            "answer": "I couldn't find relevant information to answer your question. Please try rephrasing or ask about a specific Pokemon.",
            "sources": [],
            "mode": "fallback"
        }
