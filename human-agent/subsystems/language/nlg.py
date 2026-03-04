from typing import Any, Dict
from core.base import AgentState, Subsystem
from langchain_core.messages import HumanMessage, SystemMessage


class NaturalLanguageGenerator(Subsystem):
    """
    Generates context-aware natural language output for the agent's
    internal monologue (reflection log), user-facing replies, and
    action narration.
    """

    STYLE_PROMPTS: Dict[str, str] = {
        "reflection": (
            "You are the reflective voice of an autonomous agent. "
            "Write a brief, first-person reflection (2-3 sentences) on "
            "the situation and recent actions. Be honest and introspective."
        ),
        "narration": (
            "You are narrating the inner experience of an autonomous agent. "
            "Describe what the agent is doing and feeling in one sentence."
        ),
        "reply": (
            "You are an autonomous AI agent communicating with a human. "
            "Reply helpfully and concisely (1-2 sentences)."
        ),
    }

    def __init__(self, llm: Any, name: str = "NLG"):
        super().__init__(name)
        self.llm = llm

    async def generate(self, context: str, style: str = "reflection") -> str:
        """Generate text for the given context and style."""
        system_prompt = self.STYLE_PROMPTS.get(style, self.STYLE_PROMPTS["narration"])
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=system_prompt),
                HumanMessage(content=context),
            ])
            return response.content.strip()
        except Exception as e:
            return f"[NLG error: {e}]"

    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Generate a reflection based on current agent state."""
        es = state.emotional_state or {}
        mood = state.mood or {}
        context = (
            f"Emotion: {es.get('label', 'neutral')} "
            f"(valence={es.get('valence', 0):.2f}). "
            f"Mood: {mood.get('label', 'neutral')}. "
            f"Last outcome: {state.last_outcome}. "
            f"Conscious thought: {state.conscious_thoughts or 'none'}."
        )
        reflection = await self.generate(context, style="reflection")
        return {"agent_reflection": reflection}
