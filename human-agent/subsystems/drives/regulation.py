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
        outcome = state.last_outcome or {}
        success = outcome.get("success", True)
        emotion = state.emotional_state or {}
        
        # Energy processing
        decay = self.base_energy_decay
        if not success:
            decay *= 2.0 # Frustration/Failure is draining
        
        load_penalty = state.cognitive_load * 0.03
        new_energy = state.energy - (decay + load_penalty)
        
        if success and state.iteration > 0:
            new_energy += 0.05 # Success boost
            
        updates["energy"] = max(0.0, min(1.0, new_energy))
        
        # Cognitive load recovery
        recovery = self.base_cognitive_recovery
        if emotion.get("label") == "anxious":
            recovery *= 0.5 # Anxiety blocks recovery
            
        new_load = max(0.0, state.cognitive_load - recovery)
        updates["cognitive_load"] = new_load
        
        # Arousal tends toward baseline (0.5)
        current_arousal = state.arousal
        if not success:
            current_arousal += 0.1 # Stress spike
            
        if current_arousal > 0.5:
            new_arousal = current_arousal - 0.05
            updates["arousal"] = max(0.5, new_arousal)
        elif current_arousal < 0.5:
            new_arousal = current_arousal + 0.05
            updates["arousal"] = min(0.5, new_arousal)
        else:
            updates["arousal"] = 0.5
            
        return updates

