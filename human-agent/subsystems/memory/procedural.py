from typing import Any, Dict, List, Optional
from subsystems.memory.long_term import LongTermMemory

class ProceduralMemory(LongTermMemory):
    """
    Procedural memory stores skills and "how-to" knowledge.
    This often contains executable code snippets or step-by-step scripts.
    """
    
    def __init__(self, collection_name: str = "procedural_memory"):
        super().__init__(collection_name=collection_name)
        
    async def store_skill(self, skill_name: str, description: str, steps: List[str], required_tools: List[str] = None):
        """Store a new skill/procedure."""
        
        content = f"Skill: {skill_name}\nDescription: {description}\nSteps:\n"
        for i, step in enumerate(steps, 1):
            content += f"{i}. {step}\n"
            
        await self.store(
            data={"content": content},
            metadata={
                "type": "skill",
                "skill_name": skill_name,
                "required_tools": ",".join(required_tools or [])
            }
        )
        
    async def retrieve_skill(self, task_description: str, k: int = 1) -> List[Dict[str, Any]]:
        """Find the most relevant skill for a given task."""
        # Semantic search over available skills
        return await self.retrieve(query={"text": task_description}, k=k)
