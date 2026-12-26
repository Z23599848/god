import asyncio
import pytest
from core.agent import HumanAgent
from rich.console import Console
from subsystems.memory.short_term import ShortTermMemory
from subsystems.memory.episodic import EpisodicMemory
from subsystems.memory.semantic import SemanticMemory
from subsystems.memory.procedural import ProceduralMemory
from core.base import Experience
import datetime

console = Console()

@pytest.mark.asyncio
async def test_short_term_memory():
    """Test working memory capacity and retrieval."""
    memory = ShortTermMemory(capacity=3)
    
    # Add 4 items
    for i in range(4):
        await memory.store({"info": f"item_{i}"})
        
    # Should only have the last 3 (items 1, 2, 3)
    items = await memory.retrieve({})
    assert len(items) == 3
    assert items[-1]["data"]["info"] == "item_3"
    assert items[0]["data"]["info"] == "item_1"

@pytest.mark.asyncio
async def test_semantic_memory():
    """Test storing and retrieving facts."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    memory = SemanticMemory(collection_name="test_semantic_memory")
    
    await memory.store_fact(concept="AI", fact="AI stands for Artificial Intelligence.")
    await memory.store_fact(concept="Water", fact="Water is H2O.")
    
    results = await memory.retrieve_facts_about("AI")
    assert len(results) > 0
    assert "Artificial Intelligence" in results[0]["content"]

@pytest.mark.asyncio
async def test_episodic_memory():
    """Test storing experiences in episodic memory."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    memory = EpisodicMemory(collection_name="test_episodic_memory")
    
    exp = Experience(
        timestamp=datetime.datetime.now(),
        perception={"browser_content": "I am looking at a test page."},
        action={"type": "explore", "target": "http://test.com"},
        outcome={"success": True},
        emotional_valence=0.5,
        importance=0.8
    )
    
    await memory.store_experience(exp)
    
    results = await memory.retrieve_recent_episodes(limit=1)
    assert len(results) == 1
    assert "test page" in results[0]["content"]

@pytest.mark.live
@pytest.mark.asyncio
async def test_phase2_agent_integration():
    """Test the agent runs with memory integrated."""
    agent = HumanAgent()
    
    # Initial state
    state = {
        "iteration": 0,
        "energy": 1.0,
        "cognitive_load": 0.0,
        "arousal": 0.5,
        "is_alive": True,
        "needs_rest": False,
        "drives": {"curiosity": 0.5, "security": 0.5, "social": 0.5},
        "goals": [{"type": "mission", "description": "Verify the cognitive loop"}],
        "sensory_input": {"browser_content": "Testing memory integration"}
    }
    
    # Run loop
    await agent.run(initial_state=state, max_iterations=2)
    
    # Check that short term memory got populated
    context = agent.working_memory.get_context_string()
    assert "Testing memory integration" in context
    
    console.print("\n[bold green]Phase 2 Verification Test Passed![/bold green]")
    assert True

if __name__ == "__main__":
    asyncio.run(test_short_term_memory())
    asyncio.run(test_semantic_memory())
    asyncio.run(test_episodic_memory())
    asyncio.run(test_phase2_agent_integration())
