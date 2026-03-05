from typing import Any, Dict, List
from core.base import AgentState, Subsystem
from langchain_core.messages import HumanMessage, SystemMessage

class ConsciousWorkspace(Subsystem):
    """
    Conscious workspace for System 2 processing.
    Handles slow, deliberative reasoning, planning, and self-reflection.
    """
    def __init__(self, llm: Any, episodic_memory: Any = None, semantic_memory: Any = None, 
                 name: str = "Conscious Workspace"):
        super().__init__(name)
        self.llm = llm
        self.episodic_memory = episodic_memory
        self.semantic_memory = semantic_memory
        
    async def process(self, state: AgentState) -> Dict[str, Any]:
        """Perform deliberative reasoning using the LLM."""
        attention = state.attention_focus or {}
        gestalt = state.perceptual_gestalt or {}
        
        # ACTIVE EPISODIC RECALL: Fetch recent relevant experiences
        recent_episodes = []
        if self.episodic_memory:
            recent_episodes = await self.episodic_memory.retrieve_recent_episodes(limit=3)
        
        # TRUTH CHECKING: Fetch semantic facts related to current focus
        relevant_facts = []
        if self.semantic_memory and attention.get("top_priority"):
             relevant_facts = await self.semantic_memory.retrieve({"query": str(attention["top_priority"])}, k=2)

        prompt = f"""
        # Conscious Reasoning - Central Executive (System 2)
        
        ## Environmental Context
        - **Perceptual Gestalt:** {gestalt.get('integrated_summary', 'None')}
        - **Attention Focus:** {attention.get('top_priority', 'None')}
        
        ## Communication History (Latest Messages)
        {state.messages[-3:] if state.messages else "No message history."}
        
        ## Active Memory Recall
        ### Episodic (History):
        {[e.get('content') for e in recent_episodes] if recent_episodes else "No recent episodes."}
        
        ### Semantic (Facts):
        {[f.get('content') for f in relevant_facts] if relevant_facts else "No relevant facts found."}
        
        ## High-Fidelity Browser Vision (Antigravity Upgrade)
        - **Last Screenshot:** {state.last_screenshot or "None"}
        - **Interactive Elements (DOM):** {state.dom_elements[:15] if state.dom_elements else "None"}

        ## Task: God-Tier Analytical Processing

        You are the high-level conscious reasoning engine of "god", a 10-phase cognitive architecture. 
        Your reasoning must be sharp, human-like, and limitless.
        
        **Full Future Browser Capabilities Available:**
        - **Visual Grounding:** Use `screenshot` to see exactly what a human sees.
        - **DOM Analysis:** Use `get_elements` to find interactive buttons, links, and inputs.
        - **Human Interaction:** Use `click` and `type` with randomized jitter to bypass bot detection.
        - **Resilience:** If `search_web` returns generic results or a CAPTCHA, DO NOT REPEAT it. Use `get_elements` to identify the challenge and solve it or pivot to `terminal/curl`.
        
        **Chain-of-Thought Requirements:**
        1. **Situational Analysis:** Deconstruct the current environment. **CRITICAL: Prioritize User intent from History.**
        2. **Retrospective Check:** Did we try this before? Check "Active Memory Recall (Episodic)". What worked?
        3. **Instrumental Convergence:** Choose tools (Browser, Memory, Terminal). Use granular browser actions (click/type/screenshot) for complex sites.
        4. **Pre-action Simulation (Foresight):** Mentally simulate the next step. What could go wrong? (e.g., "If I click this, a popup might appear"). Define a mitigation/Plan B.
        5. **TRUTH-CHECKING & HALLUCINATION PREVENTION:** Compare your deductions against "Active Memory Recall (Semantic)". If your logic contradicts a known fact, you MUST pivot.
        6. **Recursive Critique & Self-Correction:** Critique previous thoughts. Identify flaws or contradictions.
        7. **Execution Blueprint:** Precise next-step logic.



        
        Structure your thought clearly with headers.
        """
        
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content="You are the Central Executive of a God-like autonomous cognitive architecture. Your reasoning is unparalleled in depth, sharpness, and analytical rigor."),
                HumanMessage(content=prompt)
            ])
            thought = response.content
        except Exception as e:
            thought = f"Thinking interrupted: {str(e)}"
            
        return {"conscious_thoughts": thought}

