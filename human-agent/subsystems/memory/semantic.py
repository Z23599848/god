from subsystems.memory.long_term import LongTermMemory
from typing import Any, Dict, List, Optional

class SemanticMemory(LongTermMemory):
    """
    Semantic memory stores facts, concepts, and general knowledge 
    deprived of the specific context (episode) in which they were learned.
    Inherits from LongTermMemory to use ChromaDB.
    """
    
    def __init__(self, collection_name: str = "semantic_memory"):
        super().__init__(collection_name=collection_name)
        
    async def store_fact(self, concept: str, fact: str, confidence: float = 1.0):
        """Store a generic fact about the world."""
        content = f"{concept}: {fact}"
        
        await self.store(
            data={"content": content},
            metadata={
                "type": "fact",
                "concept": concept,
                "confidence": confidence
            }
        )
        
    async def retrieve_facts_about(self, concept: str, k: int = 3) -> List[Dict[str, Any]]:
        """Retrieve facts specifically matching a concept."""
        # In a real implementation we could use exact matching or metadata filtering.
        # Here we use the underlying semantic search.
        return await self.retrieve(query={"text": concept}, k=k)
