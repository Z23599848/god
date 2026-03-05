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
        
        ## Strategic Goal Stack (Multi-Objective)
        {state.goals if state.goals else "No current objectives."}
        
        ## Internal Physiological State
        - **Energy:** {state.energy:.2f} (affecting persistence)
        - **Arousal:** {state.arousal:.2f} (affecting focus granularity)
        - **Emotional Valence:** {getattr(state, 'emotional_state', {}).get('valence', 0.5):.2f} (affecting optimism/caution)
        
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
        - **Recursive Self-Modification (Phase 18):** You now have the `system:write_code` capability. If you identify a structural flaw, a missing feature, or a bottleneck in your own `subsystems/`, you may propose a NEW code implementation to fix it.
        
        **Chain-of-Thought Requirements (Meta-Strategy Phase 17):**
        1. **Multi-Goal Strategic Analysis:** Review the "Strategic Goal Stack". Are there dependencies? (e.g., Goal A must finish before Goal B). Can we multi-task?
        2. **Physiological Trade-offs:** If **Energy** is low (< 0.3), prioritize low-resource "quick wins" or rest. If **Arousal** is high (> 0.8), focus on immediate high-stakes debugging. If arousal is low, perform deep research.
        3. **Situational Analysis:** Deconstruct the environment. **CRITICAL: Prioritize User intent.**
        4. **Retrospective Check:** Check "Active Memory Recall (Episodic)". What worked?
        5. **Pre-action Simulation (Foresight):** Mentally simulate the next step for the TOP priority goal. Define a mitigation/Plan B.
        6. **TRUTH-CHECKING:** Compare deductions against "Active Memory Recall (Semantic)". 
        7. **Recursive Critique:** Critique your current prioritization logic.
        8. **Self-Optimization Audit:** Check your own internal performance. Is a subsystem failing? Propose a `write_code` fix if necessary.
        9. **Grand Strategy blueprint:** Define the next-step logic.



        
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

