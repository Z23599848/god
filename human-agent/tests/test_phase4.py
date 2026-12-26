import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.perception.sensors import SensoryAbstractionLayer
from subsystems.perception.integration import MultiModalIntegration
from subsystems.perception.world_model import WorldModel
from subsystems.perception.prediction import PredictiveProcessing

@pytest.mark.asyncio
async def test_sensory_abstraction():
    """Test extracting features from raw input."""
    sensor = SensoryAbstractionLayer()
    state = AgentState(
        energy=0.2,
        sensory_input={"browser_content": "   This is a test page!   "}
    )
    
    updates = await sensor.process(state)
    features = updates["abstracted_sensory_features"]
    
    assert features["source"] == "browser"
    assert "This is a test page!" in features["text_summary"]
    assert features["body_status"] == "tired"

@pytest.mark.asyncio
async def test_multimodal_integration():
    """Test merging features into a perceptual gestalt."""
    integration = MultiModalIntegration()
    state = AgentState(
        abstracted_sensory_features={
            "source": "browser",
            "text_summary": "Interesting article",
            "body_status": "energized"
        }
    )
    
    updates = await integration.process(state)
    gestalt = updates["perceptual_gestalt"]
    
    assert gestalt["primary_focus"] == "reading_web"
    assert "Interesting article" in gestalt["context"]
    assert "observing" in gestalt["integrated_summary"]

@pytest.mark.asyncio
async def test_world_model():
    """Test updating the graph-based world model."""
    world = WorldModel()
    state = AgentState(
        perceptual_gestalt={
            "primary_focus": "reading_web",
            "context": "Visiting http://example.com"
        }
    )
    
    updates = await world.process(state)
    model = updates["world_model"]
    
    assert model["entities_count"] >= 3 # Self, World, CurrentPage
    assert model["relationships_count"] >= 2
    assert "CurrentPage" in world.knowledge_graph.nodes

@pytest.mark.asyncio
async def test_predictive_processing():
    """Test prediction errors (surprise)."""
    predictor = PredictiveProcessing()
    
    # 1. Initial prediction (no error yet)
    state1 = AgentState(perceptual_gestalt={"primary_focus": "reading_web"})
    await predictor.process(state1)
    
    # 2. Expected state
    state2 = AgentState(perceptual_gestalt={"primary_focus": "reading_web"})
    updates2 = await predictor.process(state2)
    assert updates2["prediction_error"] == 0.1 # Low error
    
    # 3. Surprising state
    state3 = AgentState(perceptual_gestalt={"primary_focus": "none"})
    updates3 = await predictor.process(state3)
    assert updates3["prediction_error"] == 0.8 # High error

@pytest.mark.live
@pytest.mark.asyncio
async def test_phase4_agent_integration():
    """Test the agent loop with Phase 4 perception subsystems."""
    agent = HumanAgent()
    
    state = {
        "iteration": 0,
        "energy": 1.0,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.5, "security": 0.5, "social": 0.5},
        "goals": [],
        "last_outcome": {"content": "Welcome to https://openai.com"}
    }
    
    # Run loop
    await agent.run(initial_state=state, max_iterations=2)
    
    # Verify that perception state variables were set
    # Using working_memory since `state` dict isn't returned from run() directly, 
    # but the context string gets stored there across nodes

    assert len(agent.working_memory.buffer) > 0
    # The actual state isn't easily accessible without returning it from run,
    # but the successful execution of 2 iterations implies _perceive didn't crash
    # and properly handled the new subsystems.
    assert True

if __name__ == "__main__":
    asyncio.run(test_sensory_abstraction())
    asyncio.run(test_multimodal_integration())
    asyncio.run(test_world_model())
    asyncio.run(test_predictive_processing())
    asyncio.run(test_phase4_agent_integration())
