"""
Base classes and interfaces for cognitive subsystems.
All subsystems inherit from these to ensure consistent interfaces.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, List
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AgentState:
    """
    Core agent state that flows through the LangGraph.
    This is the shared state across all subsystems.
    """
    
    # Temporal
    iteration: int = 0
    timestamp: datetime = field(default_factory=datetime.now)
    messages: List[Any] = field(default_factory=list)

    
    # Phase 4 Perception
    sensory_input: Dict[str, Any] = None
    abstracted_sensory_features: Dict[str, Any] = None
    perceptual_gestalt: Dict[str, Any] = None
    world_model: Dict[str, Any] = None
    predictions: List[Dict[str, Any]] = None
    prediction_error: float = 0.0
    
    # Phase 5 Cognition
    attention_focus: Dict[str, Any] = None
    conscious_thoughts: str = ""
    unconscious_heuristics: List[str] = None
    
    # Phase 6 Decision
    candidate_options: List[Dict[str, Any]] = None
    best_option: Dict[str, Any] = None
    risk_level: str = "safe"
    risk_blocked: bool = False
    
    # Phase 7 Action
    action_plan: List[Dict[str, Any]] = None
    plan_index: int = 0
    action_results: List[Dict[str, Any]] = None
    learning_signal: Dict[str, Any] = None
    
    # Phase 8 Emotions
    emotional_state: Dict[str, Any] = None
    mood: Dict[str, Any] = None
    mood_drive_mods: Dict[str, float] = None
    
    # Phase 9 Language
    nlu_result: Dict[str, Any] = None
    dialogue_state: Dict[str, Any] = None
    agent_reflection: str = ""
    
    browser_state: Dict[str, Any] = field(default_factory=dict)
    
    # Self & Identity
    self_model: Dict[str, Any] = field(default_factory=dict)
    
    # Phase 10 Social Cognition
    tom_model: Dict[str, Any] = None
    trust_metric: Dict[str, Any] = None
    social_stance: Dict[str, Any] = None
    
    # Drives & Goals
    drives: Dict[str, float] = field(default_factory=dict)  # name -> level (0.0 to 1.0)
    goals: list[Dict[str, Any]] = field(default_factory=list)
    
    # Attention
    focus: Optional[Dict[str, Any]] = None
    
    # Cognition
    thoughts: list[str] = field(default_factory=list)
    last_thought: Optional[str] = None
    predictions: list[Dict[str, Any]] = field(default_factory=list)
    
    # Decision
    current_decision: Optional[Dict[str, Any]] = None
    
    # Action
    last_action: Optional[Dict[str, Any]] = None
    last_outcome: Optional[Dict[str, Any]] = None
    
    # Emotion
    emotional_state: Dict[str, float] = field(default_factory=dict)
    
    # Vision & DOM (Antigravity Upgrade)
    last_screenshot: str = ""
    dom_elements: List[Dict[str, Any]] = field(default_factory=list)
    
    # Self-Correction (Phase 15)
    self_correction: Dict[str, Any] = field(default_factory=dict)
    
    # Resources (Homeostasis)


    energy: float = 1.0  # Physical energy (affects ability to act)
    cognitive_load: float = 0.0  # Current mental effort (affects quality of reflection)
    arousal: float = 0.5  # Calm to Excited
    
    # Flags
    needs_rest: bool = False
    is_alive: bool = True


class Subsystem(ABC):
    """
    Base class for all cognitive subsystems.
    Each subsystem processes the agent state and returns updates.
    """
    
    def __init__(self, name: str):
        self.name = name
        self._enabled = True
    
    @abstractmethod
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """
        Process the current agent state and return updates.
        
        Args:
            state: Current agent state
            
        Returns:
            Dictionary of state updates to merge into the agent state
        """
        pass
    
    def enable(self):
        """Enable this subsystem."""
        self._enabled = True
    
    def disable(self):
        """Disable this subsystem."""
        self._enabled = False
    
    @property
    def enabled(self) -> bool:
        """Check if subsystem is enabled."""
        return self._enabled


class MemoryInterface(ABC):
    """Interface for memory systems."""
    
    @abstractmethod
    async def store(self, data: Dict[str, Any], metadata: Optional[Dict[str, Any]] = None):
        """Store data in memory."""
        pass
    
    @abstractmethod
    async def retrieve(self, query: Dict[str, Any], k: int = 5) -> list[Dict[str, Any]]:
        """Retrieve relevant memories."""
        pass
    
    @abstractmethod
    async def consolidate(self):
        """Consolidate memories (typically during rest)."""
        pass


class PerceptionInterface(ABC):
    """Interface for perception systems."""
    
    @abstractmethod
    async def perceive_environment(self) -> Dict[str, Any]:
        """Perceive the external environment."""
        pass
    
    @abstractmethod
    async def perceive_internal_state(self, state: AgentState) -> Dict[str, Any]:
        """Perceive internal body/mind state."""
        pass


class DecisionInterface(ABC):
    """Interface for decision-making systems."""
    
    @abstractmethod
    async def generate_options(self, state: AgentState) -> list[Dict[str, Any]]:
        """Generate possible action options."""
        pass
    
    @abstractmethod
    async def evaluate_options(
        self, 
        options: list[Dict[str, Any]], 
        state: AgentState
    ) -> list[float]:
        """Evaluate utility of each option."""
        pass
    
    @abstractmethod
    async def select_action(
        self, 
        options: list[Dict[str, Any]], 
        utilities: list[float]
    ) -> Dict[str, Any]:
        """Select the best action."""
        pass


@dataclass
class Experience:
    """A single experience/event in the agent's life."""
    
    timestamp: datetime
    perception: Dict[str, Any]
    action: Optional[Dict[str, Any]]
    outcome: Optional[Dict[str, Any]]
    emotional_valence: float  # -1.0 to 1.0
    importance: float  # 0.0 to 1.0
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for storage."""
        return {
            "timestamp": self.timestamp.isoformat(),
            "perception": self.perception,
            "action": self.action,
            "outcome": self.outcome,
            "emotional_valence": self.emotional_valence,
            "importance": self.importance
        }
