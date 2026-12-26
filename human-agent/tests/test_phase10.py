import asyncio
import pytest
from unittest.mock import AsyncMock
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.social.tom import TheoryOfMind
from subsystems.social.trust import TrustModel
from subsystems.social.collaboration import CollaborativeStance
from subsystems.decision.generator import OptionGenerator


@pytest.mark.asyncio
async def test_tom_infers_knowledge_and_intent():
    tom = TheoryOfMind()
    # User asks a question
    state1 = AgentState(nlu_result={"intent": "question", "sentiment": 0.0})
    up1 = await tom.process(state1)
    
    assert up1["tom_model"]["inferred_intent"] == "seeking_information"
    assert up1["tom_model"]["estimated_knowledge"] < 0.5  # knowledge drops slightly


@pytest.mark.asyncio
async def test_trust_model_positive_interaction():
    trust = TrustModel()
    initial_trust = trust.trust_level
    
    state = AgentState(nlu_result={"intent": "inform", "sentiment": 0.8})
    up = await trust.process(state)
    
    assert up["trust_metric"]["level"] > initial_trust
    

@pytest.mark.asyncio
async def test_collaborative_stance_obedience():
    stance = CollaborativeStance()
    state = AgentState(
        tom_model={"inferred_intent": "directing_action"},
        trust_metric={"level": 0.9},
        drives={"survival": 0.1}
    )
    up = await stance.process(state)
    assert up["social_stance"]["mode"] == "obedient"
    assert up["social_stance"]["cooperation_willingness"] == 1.0


@pytest.mark.asyncio
async def test_generator_prioritises_social_obedience():
    gen = OptionGenerator()
    state = AgentState(
        social_stance={"mode": "obedient", "cooperation_willingness": 1.0},
        nlu_result={"intent": "question", "raw_excerpt": "What is the meaning of life?"},
        drives={"curiosity": 0.5}
    )
    up = await gen.process(state)
    best_option = up["candidate_options"][0]
    
    assert best_option["source"] == "social"
    # Stage 2 OptionGenerator routes non-research questions to "learn"
    assert best_option["type"] == "learn"


@pytest.mark.asyncio
async def test_phase10_agent_integration():
    """Full agent loop with Phase 10 social cognition subsystems."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(content="I am acting cooperatively.")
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
        "goals": [],
        "sensory_input": {"text": "Hello agent, please search for AI theory of mind"}
    }
    await agent.run(initial_state=state, max_iterations=2)
    assert True


if __name__ == "__main__":
    asyncio.run(test_tom_infers_knowledge_and_intent())
    asyncio.run(test_trust_model_positive_interaction())
    asyncio.run(test_collaborative_stance_obedience())
    asyncio.run(test_generator_prioritises_social_obedience())
    asyncio.run(test_phase10_agent_integration())
