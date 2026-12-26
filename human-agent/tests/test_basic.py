"""
Basic test to verify the agent framework is working.
"""

import pytest
import asyncio
from core.agent import HumanAgent
from core.config import get_config


def test_config_loading():
    """Test configuration can be loaded."""
    config = get_config()
    assert config is not None
    assert config.agent_name == "Human-Like Agent"


def test_agent_creation():
    """Test agent can be instantiated."""
    pytest.importorskip("chromadb", reason="chromadb not installed in offline environment")
    agent = HumanAgent()
    assert agent is not None
    assert agent.config is not None
    assert agent.graph is not None


@pytest.mark.live
@pytest.mark.asyncio
async def test_agent_short_run():
    """Test agent can run for a few iterations."""
    agent = HumanAgent()
    
    # Run for just 2 iterations as a basic test
    await agent.run(max_iterations=2)
    
    # If we get here without exceptions, the test passes
    assert True
