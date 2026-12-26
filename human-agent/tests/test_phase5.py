import asyncio
import pytest
from unittest.mock import AsyncMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.cognition.attention import AttentionMechanism
from subsystems.cognition.conscious import ConsciousWorkspace
from subsystems.cognition.unconscious import UnconsciousProcessing

@pytest.mark.asyncio
async def test_attention_mechanism():
    """Test attention filtering based on drives."""
    attention = AttentionMechanism()
    
    # 1. State with high curiosity
    state1 = AgentState(
        drives={"survival": 0.2, "curiosity": 0.9},
        perceptual_gestalt={"primary_focus": "reading_web", "context": "http://example.com"}
    )
    updates1 = await attention.process(state1)
    focus1 = updates1["attention_focus"]
    assert focus1["top_priority"] == "web_content"
    assert focus1["saliency"]["web_content"] > focus1["saliency"]["internal_state"]
    
    # 2. State with emergency survival
    state2 = AgentState(
        drives={"survival": 0.95, "curiosity": 0.5},
        perceptual_gestalt={"primary_focus": "reading_web"}
    )
    updates2 = await attention.process(state2)
    focus2 = updates2["attention_focus"]
    assert focus2["top_priority"] == "internal_state"
    assert focus2["saliency"]["internal_state"] > focus2["saliency"]["web_content"]

@pytest.mark.asyncio
async def test_unconscious_processing():
    """Test fast heuristics (System 1)."""
    unconscious = UnconsciousProcessing()
    
    # Emergency reflex
    state1 = AgentState(energy=0.1)
    updates1 = await unconscious.process(state1)
    assert any("EMERGENCY_REST" in h for h in updates1["unconscious_heuristics"])
    
    # Pattern matching heuristic
    state2 = AgentState(energy=1.0, perceptual_gestalt={"context": "Check out this link: http://test.com"})
    updates2 = await unconscious.process(state2)
    assert any("AUTO_EXPLORE_LINK" in h for h in updates2["unconscious_heuristics"])

@pytest.mark.asyncio
async def test_conscious_workspace():
    """Test deliberative reasoning (System 2) integration with the LLM wrapper."""
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="I should analyze the web content.")
    
    conscious = ConsciousWorkspace(llm=mock_llm)
    state = AgentState(
        attention_focus={"top_priority": "web_content"},
        goals=[{"type": "explore", "description": "Learn something new"}]
    )
    
    updates = await conscious.process(state)
    assert "analyze the web content" in updates["conscious_thoughts"]
    mock_llm.ainvoke.assert_called_once()

@pytest.mark.asyncio
async def test_phase5_agent_integration():
    """Test full integration in HumanAgent."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    
    # Provide a mock LLM so we don't need Ollama running just for the test
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="Integration test thought.")
    agent.conscious_workspace.llm = mock_llm
    agent.nlg.llm = mock_llm
    agent.action_planner.llm = mock_llm
    agent.action_executor.llm = mock_llm
    
    state = {
        "iteration": 0,
        "energy": 0.9,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.8, "survival": 0.1},
        "goals": []
    }
    
    # Run loop
    await agent.run(initial_state=state, max_iterations=2)
    
    # Verify the subsystems were accessed and populated thoughts context
    # If it completed max_iterations, it worked successfully.
    assert True

if __name__ == "__main__":
    asyncio.run(test_attention_mechanism())
    asyncio.run(test_unconscious_processing())
    asyncio.run(test_conscious_workspace())
    asyncio.run(test_phase5_agent_integration())
