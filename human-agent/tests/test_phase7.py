import asyncio
import pytest
from unittest.mock import AsyncMock, MagicMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.action.planner import ActionPlanner
from subsystems.action.executor import ActionExecutor
from subsystems.action.feedback import ActionFeedback
from subsystems.self_model.capabilities import Capabilities
from subsystems.drives.base_drives import BaseDrives


@pytest.mark.asyncio
async def test_planner_explore():
    """Explore decision should expand to navigate → get_content → store."""
    planner = ActionPlanner()
    state = AgentState(best_option={"type": "explore", "target": "https://example.com"})
    updates = await planner.process(state)
    plan = updates["action_plan"]
    tools = [s["tool"] for s in plan]
    actions = [s["action"] for s in plan]
    assert "browser" in tools
    assert "navigate" in actions
    assert "store_semantic" in actions


@pytest.mark.asyncio
async def test_planner_rest():
    """Rest decision should produce a single internal step."""
    planner = ActionPlanner()
    state = AgentState(best_option={"type": "rest", "target": None})
    updates = await planner.process(state)
    plan = updates["action_plan"]
    assert len(plan) == 1
    assert plan[0]["tool"] == "internal"
    assert plan[0]["action"] == "set_rest_flag"


@pytest.mark.asyncio
async def test_executor_internal_rest():
    """Executor should set needs_rest via internal tool."""
    executor = ActionExecutor()
    astate = AgentState(
        action_plan=[{"step": 1, "tool": "internal", "action": "set_rest_flag", "param": None}],
        energy=0.2
    )
    updates = await executor.process(astate)
    assert updates["last_outcome"]["success"] is True
    assert "Rest flag" in updates["last_outcome"]["details"]


@pytest.mark.asyncio
async def test_executor_no_browser_graceful():
    """Executor with no browser should skip browser steps gracefully."""
    executor = ActionExecutor(browser=None)
    astate = AgentState(
        action_plan=[{"step": 1, "tool": "browser", "action": "navigate", "param": "http://test.com"}]
    )
    updates = await executor.process(astate)
    assert updates["last_outcome"]["success"] is True


@pytest.mark.asyncio
async def test_feedback_success_satisfies_curiosity():
    """Successful explore should reduce curiosity drive."""
    caps = Capabilities()
    drives = BaseDrives()
    initial_curiosity = drives.drives["curiosity"]

    feedback = ActionFeedback(capabilities=caps, base_drives=drives)
    state = AgentState(
        best_option={"type": "explore", "target": "http://test.com"},
        last_outcome={"success": True, "details": "Navigated."}
    )
    updates = await feedback.process(state)
    assert updates["learning_signal"]["success"] is True
    assert drives.drives["curiosity"] < initial_curiosity


@pytest.mark.asyncio
async def test_phase7_agent_integration():
    """Full agent loop runs cleanly with Phase 7 subsystems."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="Planning next step.")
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
    await agent.run(initial_state=state, max_iterations=2)
    assert True


if __name__ == "__main__":
    asyncio.run(test_planner_explore())
    asyncio.run(test_planner_rest())
    asyncio.run(test_executor_internal_rest())
    asyncio.run(test_executor_no_browser_graceful())
    asyncio.run(test_feedback_success_satisfies_curiosity())
    asyncio.run(test_phase7_agent_integration())
