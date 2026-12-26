import pytest
from unittest.mock import AsyncMock
from core.base import AgentState
from subsystems.action.planner import ActionPlanner


@pytest.mark.asyncio
async def test_vdt_03_waf_pivot():
    """Verify the agent detects a WAF block and pivots to a terminal/curl strategy."""
    planner = ActionPlanner(llm=None)

    # turn 1: Browser is blocked
    state = AgentState(
        iteration=1,
        best_option={"type": "learn", "target": "https://example.com"},
        last_outcome={"success": False, "details": "Security Check/CAPTCHA detected.", "error_class": "BLOCKED_BY_WAF"}
    )

    # Step: Planner should detect BLOCKED_BY_WAF and switch strategy
    planner_updates = await planner.process(state)
    plan = planner_updates["action_plan"]

    # Verify the pivot: tool should now be 'terminal' (from 'research' template)
    assert any(step["tool"] == "terminal" for step in plan)
    assert any("curl" in str(step.get("param", "")) for step in plan)


@pytest.mark.live
@pytest.mark.asyncio
async def test_vdt_04_episodic_recall_injection():
    """Verify that episodic memory is correctly injected into conscious reasoning."""
    from core.agent import HumanAgent

    mock_episodic = AsyncMock()
    mock_episodic.retrieve_recent_episodes.return_value = [
        {"content": "I successfully used curl to bypass a block on Turn 2."}
    ]

    agent = HumanAgent()
    agent.conscious_workspace.episodic_memory = mock_episodic

    state = AgentState(
        iteration=3,
        messages=[],
        attention_focus={"top_priority": "web_research"}
    )

    think_updates = await agent.conscious_workspace.process(state)
    thoughts = think_updates["conscious_thoughts"]

    assert "Active Memory Recall" in thoughts
    assert "History" in thoughts or "Episodic" in thoughts
    assert "curl" in thoughts
