from typing import Any, Dict, List
from core.base import AgentState, Subsystem
from langchain_core.messages import HumanMessage, SystemMessage

class ConsciousWorkspace(Subsystem):
    """
    Conscious workspace for System 2 processing.
    Handles slow, deliberative reasoning, planning, and self-reflection.
    """
    def __init__(self, llm: Any, name: str = "Conscious Workspace"):
        super().__init__(name)
        self.llm = llm
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Perform deliberative reasoning using the LLM."""
        attention = state.attention_focus or {}
        gestalt = state.perceptual_gestalt or {}
        
        # If cognitive load is very low or attention is on something simple,
        # we might skip heavy conscious processing.
        
        prompt = f"""
        Current Perceptual Gestalt: {gestalt.get('integrated_summary', 'None')}
        Current Focus: {attention.get('top_priority', 'None')}
        Active Goals: {state.goals}
        
        Thinking Process:
        1. Analyze the current situation.
        2. Evaluate progress towards goals.
        3. Formulate a high-level plan or reasoning step.
        """
        
        # For Phase 5, we call the LLM to generate 'Conscious Thoughts'
        # In a full implementation, this would be highly structured.
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content="You are the conscious mind of an autonomous agent."),
                HumanMessage(content=prompt)
            ])
            thought = response.content
        except Exception as e:
            thought = f"Thinking interrupted: {str(e)}"
            
        return {"conscious_thoughts": thought}
