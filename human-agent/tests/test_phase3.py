import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState
from subsystems.self_model.identity import Identity
from subsystems.drives.base_drives import BaseDrives
from subsystems.drives.regulation import HomeostaticRegulation

@pytest.mark.asyncio
async def test_identity_subsystem():
    """Test identity injection into state."""
    identity = Identity()
    state = AgentState()
    
    updates = await identity.process(state)
    assert "self_model" in updates
    assert "identity" in updates["self_model"]
    assert updates["self_model"]["identity"]["name"] == "IntelliAgent"

@pytest.mark.asyncio
async def test_homeostatic_regulation():
    """Test energy decay and arousal."""
    reg = HomeostaticRegulation()
    
    # High cognitive load
    state = AgentState(energy=1.0, cognitive_load=0.8, arousal=0.9)
    updates = await reg.process(state)
    
    assert updates["energy"] < 1.0
    # Should be less than baseline decay because of cognitive load penalty
    assert updates["energy"] < (1.0 - reg.base_energy_decay)
    
    # Arousal should decrease towards 0.5
    assert updates["arousal"] < 0.9

@pytest.mark.asyncio
async def test_base_drives():
    """Test that low energy spikes survival drive and creates 'rest' goal."""
    drives = BaseDrives()
    
    # Very low energy
    state = AgentState(energy=0.1)
    updates = await drives.process(state)
    
    new_drives = updates["drives"]
    new_goals = updates["goals"]
    
    assert new_drives["survival"] > 0.8
    assert any(g["type"] == "rest" for g in new_goals)

@pytest.mark.live
@pytest.mark.asyncio
async def test_phase3_agent_integration():
    """Test agent loop executes without crashing with Phase 3 components."""
    agent = HumanAgent()
    
    # Minimal initial state
    state = {
        "iteration": 0,
        "energy": 0.2, # Very low energy to trigger rest
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.5, "security": 0.5, "social": 0.5},
        "goals": []
    }
    
    # Run loop
    await agent.run(initial_state=state, max_iterations=2)
    
    # Basic assertion that we didn't crash
    assert True

if __name__ == "__main__":
    asyncio.run(test_identity_subsystem())
    asyncio.run(test_homeostatic_regulation())
    asyncio.run(test_base_drives())
    asyncio.run(test_phase3_agent_integration())
