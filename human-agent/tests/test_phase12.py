import pytest
import asyncio
from core.agent import HumanAgent
from core.base import AgentState
from langchain_core.messages import HumanMessage

@pytest.mark.live
@pytest.mark.asyncio
async def test_message_persistence_awareness():
    """Verify that the agent stays focused on a command from message history even if sensory input is empty."""
    agent = HumanAgent()
    
    # Simulate turn 2 where sensory_input is empty but history has the command
    state = {
        "iteration": 2,
        "energy": 1.0,
        "messages": [HumanMessage(content="research Iran")],
        "sensory_input": {}, # empty turnover
        "perceptual_gestalt": {"integrated_summary": "I am looking at a browser landing page."}
    }
    
    # Step 1: Perceive (Ensure messages are carried into AgentState)
    final_state = await agent._perceive(state)
    assert len(final_state["messages"]) == 1
    
    # Step 2: Think (Conscious Reasoning)
    astate = AgentState(**{k: v for k, v in final_state.items() if k in AgentState.__dataclass_fields__})
    think_updates = await agent.conscious_workspace.process(astate)
    thoughts = think_updates["conscious_thoughts"]
    
    # Reasoning should mention prioritizing the user's intent from history
    assert "Iran" in thoughts or "research" in thoughts
    assert "Communication History" in thoughts

@pytest.mark.live
@pytest.mark.asyncio
async def test_reasoning_depth_multi_turn():
    """Verify reasoning quality in a multi-turn scenario."""
    agent = HumanAgent()
    state = {
        "iteration": 5,
        "messages": [
            HumanMessage(content="Hello"),
            HumanMessage(content="research the company Google")
        ],
        "perceptual_gestalt": {"integrated_summary": "I am on a search page results for Google."}
    }
    
    astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
    updates = await agent.conscious_workspace.process(astate)
    thoughts = updates["conscious_thoughts"]
    
    assert "Situational Analysis" in thoughts
    assert "Google" in thoughts
    assert "CRITICAL" in thoughts # from our prompt marker
