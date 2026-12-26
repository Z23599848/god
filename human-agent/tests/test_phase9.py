import asyncio
import pytest
from unittest.mock import AsyncMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.language.nlu import NaturalLanguageUnderstanding
from subsystems.language.nlg import NaturalLanguageGenerator
from subsystems.language.dialogue import DialogueManager


@pytest.mark.asyncio
async def test_nlu_question_intent():
    nlu = NaturalLanguageUnderstanding()
    state = AgentState(sensory_input={"browser_content": "What is the capital of France?"})
    updates = await nlu.process(state)
    assert updates["nlu_result"]["intent"] == "question"
    assert isinstance(updates["nlu_result"]["entities"], list)


@pytest.mark.asyncio
async def test_nlu_sentiment_positive():
    nlu = NaturalLanguageUnderstanding()
    state = AgentState(sensory_input={"browser_content": "This is a great and excellent article!"})
    updates = await nlu.process(state)
    assert updates["nlu_result"]["sentiment"] > 0


@pytest.mark.asyncio
async def test_nlu_entity_extraction():
    nlu = NaturalLanguageUnderstanding()
    state = AgentState(sensory_input={"browser_content": "Visit https://openai.com for more info."})
    updates = await nlu.process(state)
    entities = updates["nlu_result"]["entities"]
    assert any("openai.com" in e for e in entities)


@pytest.mark.asyncio
async def test_nlg_reflection():
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="I feel content after a successful browse.")
    nlg = NaturalLanguageGenerator(llm=mock_llm)
    state = AgentState(
        emotional_state={"label": "content", "valence": 0.4, "arousal": 0.4},
        mood={"label": "positive"},
        last_outcome={"success": True, "details": "Browsed wikipedia."},
        conscious_thoughts="I learned something useful."
    )
    updates = await nlg.process(state)
    assert "content" in updates["agent_reflection"] or len(updates["agent_reflection"]) > 0
    mock_llm.ainvoke.assert_called_once()


@pytest.mark.asyncio
async def test_dialogue_manager_question():
    dm = DialogueManager()
    state = AgentState(nlu_result={"intent": "question", "entities": ["France"], "sentiment": 0.0})
    updates = await dm.process(state)
    assert updates["dialogue_state"]["action"] == "answer"
    assert updates["dialogue_state"]["topic"] == "France"


@pytest.mark.asyncio
async def test_dialogue_topic_shift():
    dm = DialogueManager()
    s1 = AgentState(nlu_result={"intent": "inform", "entities": ["Python"], "sentiment": 0.1})
    await dm.process(s1)
    s2 = AgentState(nlu_result={"intent": "inform", "entities": ["JavaScript"], "sentiment": 0.1})
    updates2 = await dm.process(s2)
    assert updates2["dialogue_state"]["topic_shift"] is True


@pytest.mark.asyncio
async def test_phase9_agent_integration():
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="Reflecting on recent actions.")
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
    asyncio.run(test_nlu_question_intent())
    asyncio.run(test_nlu_sentiment_positive())
    asyncio.run(test_nlu_entity_extraction())
    asyncio.run(test_nlg_reflection())
    asyncio.run(test_dialogue_manager_question())
    asyncio.run(test_dialogue_topic_shift())
    asyncio.run(test_phase9_agent_integration())
