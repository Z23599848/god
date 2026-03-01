import json
from typing import Any, Dict, List, Optional
from core.base import Experience
from subsystems.memory.long_term import LongTermMemory

class EpisodicMemory(LongTermMemory):
    """
    Episodic memory stores sequences of events and experiences.
    Inherits from LongTermMemory to use ChromaDB.
    """
    
    def __init__(self, collection_name: str = "episodic_memory"):
        super().__init__(collection_name=collection_name)
        
    async def store_experience(self, experience: Experience):
        """Store a structured Experience object."""
        # We create a natural language summary of the experience for embedding
        perception_summary = str(experience.perception.get("browser_content", ""))[:100]
        if not perception_summary:
            perception_summary = str(experience.perception)
            
        action_summary = str(experience.action)
        outcome_summary = str(experience.outcome)
        
        narrative = (
            f"At {experience.timestamp.isoformat()}, I observed {perception_summary}. "
            f"I decided to {action_summary}, "
            f"which resulted in {outcome_summary}. "
            f"This felt {experience.emotional_valence}."
        )
        
        # Store using the parent's store method
        await self.store(
            data={"content": narrative},
            metadata=experience.to_dict()
        )
        
    async def retrieve_recent_episodes(self, limit: int = 5) -> List[Dict[str, Any]]:
        """Fetch chronologically recent episodes (requires different retrieval logic)."""
        # ChromaDB isn't specialized for time-series sorting without filtering,
        # but in a full implementation we would filter by timestamp.
        # For Phase 2, we just return the latest items in the DB.
        results = self.collection.get(limit=limit)
        
        memories = []
        if results and results["documents"]:
            docs = results["documents"]
            metas = results["metadatas"] if results["metadatas"] else [{}] * len(docs)
            for doc, meta in zip(docs, metas):
                memories.append({
                    "content": doc,
                    "metadata": meta
                })
        return memories
