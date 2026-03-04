from typing import Any, Dict
from core.base import AgentState, Subsystem


class TheoryOfMind(Subsystem):
    """
    Infers the user's mental state (intent, knowledge level, and emotional state)
    based on dialogue history and NLU results.
    """

    def __init__(self, name: str = "Theory of Mind"):
        super().__init__(name)
        # Persistent model of a generic "user"
        self.user_model = {
            "estimated_knowledge": 0.5,  # 0 (novice) to 1 (expert)
            "inferred_intent": "unknown",
            "inferred_emotion": "neutral",
        }

    async def process(self, state: AgentState) -> Dict[str, Any]:
        nlu = state.nlu_result or {}
        dlg = state.dialogue_state or {}
        
        intent = nlu.get("intent", "inform")
        sentiment = nlu.get("sentiment", 0.0)
        topic_shift = dlg.get("topic_shift", False)
        
        # 1. Infer Emotion
        if sentiment > 0.4:
            self.user_model["inferred_emotion"] = "pleased"
        elif sentiment < -0.4:
            self.user_model["inferred_emotion"] = "frustrated"
        else:
            self.user_model["inferred_emotion"] = "neutral"

        # 2. Estimate Knowledge (very simple heuristic)
        # If user asks a lot of questions or shifts topics rapidly, knowledge might be lower.
        # If user gives commands or makes statements with complex entities, it might be higher.
        if intent == "question":
            self.user_model["estimated_knowledge"] -= 0.02
        elif intent == "command" and not topic_shift:
            self.user_model["estimated_knowledge"] += 0.02
            
        self.user_model["estimated_knowledge"] = max(0.0, min(1.0, self.user_model["estimated_knowledge"]))
        
        # 3. Infer short-term intent
        if intent == "question":
            self.user_model["inferred_intent"] = "seeking_information"
        elif intent == "command":
            self.user_model["inferred_intent"] = "directing_action"
        elif intent in ("greeting", "farewell", "affirmation"):
            self.user_model["inferred_intent"] = "socialising"
        else:
            self.user_model["inferred_intent"] = "sharing_information"

        return {"tom_model": dict(self.user_model)}
