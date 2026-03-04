from typing import Any, Dict, List
from core.base import AgentState, Subsystem


class DialogueManager(Subsystem):
    """
    Manages dialogue state across multiple turns.
    Tracks conversation history, detects topic shifts, and decides
    whether the agent should respond, stay silent, or ask a clarifying question.
    """

    def __init__(self, max_history: int = 20, name: str = "Dialogue Manager"):
        super().__init__(name)
        self.history: List[Dict[str, str]] = []   # {"role": ..., "content": ...}
        self.current_topic: str = "none"
        self.max_history = max_history

    def add_turn(self, role: str, content: str) -> None:
        """Add a turn to conversation history."""
        self.history.append({"role": role, "content": content[:300]})
        if len(self.history) > self.max_history:
            self.history.pop(0)

    async def process(self, state: AgentState) -> Dict[str, Any]:
        nlu = state.nlu_result or {}
        intent = nlu.get("intent", "inform")
        entities = nlu.get("entities", [])
        sentiment = nlu.get("sentiment", 0.0)

        # Simple topic tracking: use first entity or intent as topic
        new_topic = entities[0] if entities else intent
        topic_shift = new_topic != self.current_topic
        self.current_topic = new_topic

        # Decide dialogue action
        if intent == "question":
            dialogue_action = "answer"
        elif intent in ("command", "affirmation"):
            dialogue_action = "acknowledge_and_execute"
        elif intent in ("greeting", "farewell"):
            dialogue_action = "respond_social"
        elif intent == "negation":
            dialogue_action = "confirm_cancel"
        else:
            dialogue_action = "acknowledge"

        dialogue_state = {
            "intent": intent,
            "entities": entities,
            "sentiment": sentiment,
            "topic": self.current_topic,
            "topic_shift": topic_shift,
            "action": dialogue_action,
            "history_length": len(self.history),
        }
        return {"dialogue_state": dialogue_state}
