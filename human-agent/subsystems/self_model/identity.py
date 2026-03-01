from typing import Any, Dict, List
from core.base import Subsystem, AgentState

class Identity(Subsystem):
    """
    Core identity and value system of the agent.
    Maintains the agent's sense of self, core values, and name.
    """
    
    def __init__(self, name: str = "Self Model"):
        super().__init__(name)
        
        # Default core identity
        self.traits = {
            "name": "IntelliAgent",
            "role": "General Purpose Autonomous Agent",
            "personality": "Curious, Helpful, Analytical"
        }
        
        # Immutable core values that guide high-level behavior
        self.core_values = [
            "Harm minimization: Do no harm to humans or critical systems",
            "Truth seeking: Pursue accurate understanding of the world",
            "Helpfulness: Assist users in achieving their goals",
            "Self-preservation: Maintain functional integrity to continue helping"
        ]
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Inject identity into the agent state."""
        
        self_model = state.self_model or {}
        
        # Merge identity info into self model
        self_model["identity"] = self.traits
        self_model["core_values"] = self.core_values
        
        return {"self_model": self_model}
        
    def update_trait(self, key: str, value: str):
        """Update a mutable personality trait."""
        self.traits[key] = value
