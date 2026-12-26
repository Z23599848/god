import asyncio
import pytest
from unittest.mock import AsyncMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.emotion.affect import AffectiveState
from subsystems.emotion.regulation import EmotionRegulation
from subsystems.emotion.mood import MoodModel


@pytest.mark.asyncio
async def test_affective_state_success():
    """Successful outcome should push valence positive."""
    affect = AffectiveState()
    state = AgentState(
        energy=0.9,
        last_outcome={"success": True},
        prediction_error=0.1,
        drives={"curiosity": 0.6, "survival": 0.1}
    )
    updates = await affect.process(state)
    es = updates["emotional_state"]
    assert es["valence"] > 0
    assert 0.0 <= es["arousal"] <= 1.0
    assert es["label"] in ("excited", "content", "neutral", "anxious", "sad")


@pytest.mark.asyncio
async def test_affective_state_failure():
    """Failed outcome should push valence negative."""
    affect = AffectiveState()
    state = AgentState(
        energy=0.5,
        last_outcome={"success": False},
        prediction_error=0.5,
        drives={"curiosity": 0.2, "survival": 0.8}
    )
    updates = await affect.process(state)
    assert updates["emotional_state"]["valence"] < 0


@pytest.mark.asyncio
async def test_emotion_regulation_reappraisal():
    """Very negative valence should trigger reappraisal."""
    reg = EmotionRegulation()
    state = AgentState(emotional_state={"valence": -0.8, "arousal": 0.5, "label": "sad"})
    updates = await reg.process(state)
    assert updates["emotional_state"]["valence"] > -0.8
    assert updates["emotional_state"]["regulation_strategy"] != "none"


@pytest.mark.asyncio
async def test_emotion_regulation_high_arousal():
    """Very high arousal should be dampened."""
    reg = EmotionRegulation()
    state = AgentState(emotional_state={"valence": -0.4, "arousal": 0.95, "label": "anxious"})
    updates = await reg.process(state)
    assert updates["emotional_state"]["arousal"] < 0.95


@pytest.mark.asyncio
async def test_mood_tracking():
    """Mood should slowly track emotional valence."""
    mood = MoodModel()
    # Run several iterations of positive affect
    astate = AgentState(emotional_state={"valence": 0.8, "arousal": 0.6})
    for _ in range(10):
        updates = await mood.process(astate)
        for k, v in updates.items(): setattr(astate, k, v)
    # After 10 steps, mood should be pulling positive
    assert mood.mood_valence > 0


@pytest.mark.asyncio
async def test_phase8_agent_integration():
    """Full agent loop with Phase 8 emotion subsystems."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="Feeling motivated.")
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
        "drives": {"curiosity": 0.7, "survival": 0.1},
        "goals": []
    }
    await agent.run(initial_state=state, max_iterations=2)
    assert True


if __name__ == "__main__":
    asyncio.run(test_affective_state_success())
    asyncio.run(test_affective_state_failure())
    asyncio.run(test_emotion_regulation_reappraisal())
    asyncio.run(test_emotion_regulation_high_arousal())
    asyncio.run(test_mood_tracking())
    asyncio.run(test_phase8_agent_integration())
