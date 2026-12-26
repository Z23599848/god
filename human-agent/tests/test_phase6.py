import asyncio
import pytest
from unittest.mock import AsyncMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.decision.generator import OptionGenerator
from subsystems.decision.evaluator import OptionEvaluator
from subsystems.decision.risk import RiskAssessor


@pytest.mark.asyncio
async def test_option_generator_reflex():
    """Emergency rest reflex always surfaces first."""
    gen = OptionGenerator()
    state = AgentState(
        energy=0.1,
        drives={"survival": 0.95, "curiosity": 0.5},
        unconscious_heuristics=["Reflex: EMERGENCY_REST"],
        goals=[]
    )
    updates = await gen.process(state)
    options = updates["candidate_options"]
    assert options[0]["type"] == "rest"
    assert options[0]["source"] == "reflex"


@pytest.mark.asyncio
async def test_option_generator_drive_fallback():
    """With no goals/reflexes, drive picks the option."""
    gen = OptionGenerator()
    state = AgentState(
        energy=0.9,
        drives={"curiosity": 0.8, "survival": 0.1},
        unconscious_heuristics=[],
        goals=[]
    )
    updates = await gen.process(state)
    options = updates["candidate_options"]
    assert len(options) > 0
    assert options[0]["type"] == "explore"


@pytest.mark.asyncio
async def test_evaluator_penalises_explore_when_tired():
    """Explore should score lower when energy is critically low."""
    ev = OptionEvaluator()
    state = AgentState(
        energy=0.2,
        drives={"survival": 0.8},
        candidate_options=[
            {"type": "explore", "target": "http://a.com", "source": "drive", "priority": 0.7},
            {"type": "rest", "target": None, "source": "drive", "priority": 0.6},
        ]
    )
    updates = await ev.process(state)
    best = updates["best_option"]
    # Rest should win when energy is low and survival drive is high
    assert best["type"] == "rest"


@pytest.mark.asyncio
async def test_risk_assessor_blocks_forbidden():
    """Forbidden targets must be blocked and replaced with reflect."""
    risk = RiskAssessor()
    state = AgentState(
        best_option={"type": "explore", "target": "rm -rf /", "source": "test", "score": 0.9}
    )
    updates = await risk.process(state)
    assert updates["risk_blocked"] is True
    assert updates["best_option"]["type"] == "reflect"
    assert updates["risk_level"] == "forbidden"


@pytest.mark.asyncio
async def test_phase6_agent_integration():
    """Full agent run with Phase 6 decision pipeline."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="Checking the web for info.")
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
    asyncio.run(test_option_generator_reflex())
    asyncio.run(test_option_generator_drive_fallback())
    asyncio.run(test_evaluator_penalises_explore_when_tired())
    asyncio.run(test_risk_assessor_blocks_forbidden())
    asyncio.run(test_phase6_agent_integration())
