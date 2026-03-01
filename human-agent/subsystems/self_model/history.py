from typing import Any, Dict, List
from core.base import Subsystem, AgentState
from datetime import datetime

class AutobiographicalHistory(Subsystem):
    """
    Maintains a high-level narrative summary of the agent's "life" so far.
    Distinct from Episodic memory; this is the story the agent tells itself about who it is.
    """
    
    def __init__(self, name: str = "Autobiographical History"):
        super().__init__(name)
        
        self.life_chapters: List[Dict[str, Any]] = [
            {
                "timestamp": datetime.now().isoformat(),
                "summary": "I was initialized with core drives, memory, and a barebones self-model. I am ready to begin learning.",
                "major_achievements": [],
                "failures": []
            }
        ]
        
        self.current_narrative = "I am a newly instantiated agent, exploring my environment."
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Inject autobiographical history into the self-model."""
        self_model = state.self_model or {}
        
        self_model["history"] = {
            "current_narrative": self.current_narrative,
            "chapters_count": len(self.life_chapters)
        }
        
        return {"self_model": self_model}
        
    def add_chapter(self, summary: str, achievements: List[str] = None):
        """Create a new chapter in life history (e.g. after a major task completes)."""
        self.life_chapters.append({
            "timestamp": datetime.now().isoformat(),
            "summary": summary,
            "major_achievements": achievements or [],
            "failures": []
        })
        self.current_narrative = summary
