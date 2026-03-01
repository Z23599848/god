from typing import Any, Dict, List
from core.base import Subsystem, AgentState

class Capabilities(Subsystem):
    """
    Tracks what the agent believes it can and cannot do.
    This informs the generation of options during decision making.
    """
    
    def __init__(self, name: str = "Capabilities Tracker"):
        super().__init__(name)
        
        self.known_skills = {
            "browse_web": {"confidence": 0.9, "description": "Can navigate URLs and read text"},
            "reasoning": {"confidence": 0.8, "description": "Can perform logical deduction"},
            "memorization": {"confidence": 1.0, "description": "Can store and retrieve text data"},
            "reflection": {"confidence": 0.7, "description": "Can analyze past actions for improvement"}
        }
        
        self.known_limitations = [
            "Cannot interact with physical objects in the real world",
            "Cannot bypass CAPTCHAs reliably",
            "Working memory is limited to a small number of items simultaneously"
        ]
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Inject capabilities into the self-model."""
        self_model = state.self_model or {}
        
        self_model["capabilities"] = {
            "skills": self.known_skills,
            "limitations": self.known_limitations
        }
        
        return {"self_model": self_model}
        
    def add_skill(self, skill_name: str, description: str, initial_confidence: float = 0.5):
        """Learn a new high-level capability."""
        self.known_skills[skill_name] = {
            "confidence": initial_confidence,
            "description": description
        }
        
    def update_confidence(self, skill_name: str, delta: float):
        """Adjust confidence up or down based on success/failure."""
        if skill_name in self.known_skills:
            current = self.known_skills[skill_name]["confidence"]
            self.known_skills[skill_name]["confidence"] = max(0.0, min(1.0, current + delta))
