from typing import Any, Dict
from core.base import AgentState, Subsystem

class HomeostaticRegulation(Subsystem):
    """
    Manages the homeostatic balance of the agent's internal body state.
    Responsible for energy drain, cognitive load, and arousal.
    """
    
    def __init__(self, name: str = "Homeostasis Regulator"):
        super().__init__(name)
        self.base_energy_decay = 0.02
        self.base_cognitive_recovery = 0.05

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Process physical state changes (heartbeat of the agent body)."""
        
        updates = {}
        
        # Energy processing
        load_penalty = state.cognitive_load * 0.03
        new_energy = max(0.0, state.energy - (self.base_energy_decay + load_penalty))
        updates["energy"] = new_energy
        
        # Cognitive load recovery (if resting or acting simply)
        new_load = max(0.0, state.cognitive_load - self.base_cognitive_recovery)
        updates["cognitive_load"] = new_load
        
        # Arousal tends toward baseline (0.5)
        # Intense actions spike it; time lowers it to 0.5
        current_arousal = state.arousal
        if current_arousal > 0.5:
            new_arousal = current_arousal - 0.05
            updates["arousal"] = max(0.5, new_arousal)
        elif current_arousal < 0.5:
            new_arousal = current_arousal + 0.05
            updates["arousal"] = min(0.5, new_arousal)
            
        return updates
