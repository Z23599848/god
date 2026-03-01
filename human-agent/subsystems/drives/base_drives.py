from typing import Any, Dict
from core.base import AgentState, Subsystem
from core.config import get_config

class BaseDrives(Subsystem):
    """
    Manages the core functional drives (needs) of the agent.
    Drives act as continuous variables (0 to 1) that demand satisfaction.
    Higher value means higher urgency.
    """
    
    def __init__(self, name: str = "Drive System"):
        super().__init__(name)
        self.config = get_config()
        
        # Initialize drives based on config weights
        self.drives = {
            "survival": 0.2,    # Needs energy / compute
            "curiosity": 0.8,   # High initial drive to explore the world
            "achievement": 0.5, # Drive to complete tasks
            "social": 0.3,      # Drive to interact/communicate
            "meaning": 0.1      # High-level goal alignment
        }
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Update and inject drives into the agent state."""
        current_drives = state.drives or self.drives.copy()
        
        # 1. Survival Drive changes based on energy levels
        energy = state.energy
        # As energy drops, survival drive spikes aggressively
        survival_urgency = (1.0 - energy) ** 2
        # Use a larger multiplier to ensure low energy triggers rest
        current_drives["survival"] = max(0.0, min(1.0, current_drives.get("survival", 0.1) + survival_urgency * 0.8))
        
        # 2. Curiosity automatically increases over time if not satisfied
        current_drives["curiosity"] = min(1.0, current_drives.get("curiosity", 0.5) + 0.05)
        
        # Add goals if a drive hits critical threshold (> 0.8)
        goals = list(state.goals) if state.goals else []
        if current_drives["survival"] > 0.8 and not any(g.get("type") == "rest" for g in goals):
            goals.append({"type": "rest", "priority": current_drives["survival"], "description": "Critical low energy. Must rest."})
        elif current_drives["curiosity"] > 0.9 and not any(g.get("type") == "explore" for g in goals):
            goals.append({"type": "explore", "priority": current_drives["curiosity"], "description": "Need novel information."})
            
        return {
            "drives": current_drives,
            "goals": goals
        }
        
    def satisfy_drive(self, drive_name: str, amount: float):
        """Lower a drive urgency due to a satisfying action."""
        if drive_name in self.drives:
            self.drives[drive_name] = max(0.0, self.drives[drive_name] - amount)
