import pytest
import asyncio
from core.agent import HumanAgent
from core.base import AgentState

@pytest.mark.asyncio
async def test_terminal_tool_integration():
    """Verify that the agent can generate and execute a terminal plan."""
    agent = HumanAgent()
    
    # Mock nlu for a shell command
    state = {
        "iteration": 1,
        "energy": 1.0,
        "nlu_result": {
            "intent": "command",
            "raw_excerpt": "ls -la",
            "entities": []
        },
        "social_stance": {"mode": "obedient"}
    }
    
    # 1. Test Option Generation
    astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
    gen_updates = await agent.option_generator.process(astate)
    options = gen_updates["candidate_options"]
    
    assert any(o["type"] == "terminal" for o in options)
    
    # 2. Test Planning
    astate.best_option = options[0]
    plan_updates = await agent.action_planner.process(astate)
    plan = plan_updates["action_plan"]
    
    assert plan[0]["tool"] == "terminal"
    assert "ls -la" in plan[0]["param"]
    
    astate.action_plan = plan
    exec_updates = await agent.action_executor.process(astate)

    
    if not exec_updates["last_outcome"]["success"]:
        print(f"\nTerminal output: {exec_updates['last_outcome']['details']}")
        
    assert exec_updates["last_outcome"]["success"] is True

    assert "core" in exec_updates["last_outcome"]["details"] # Assumes local dir has 'core'

@pytest.mark.asyncio
async def test_conscious_reasoning_depth():
    """Verify that the new prompt generates structured, deep thoughts."""
    agent = HumanAgent()
    state = {
        "iteration": 1,
        "perceptual_gestalt": {"integrated_summary": "I am in a new environment with a terminal available."},
        "attention_focus": {"top_priority": "exploration"},
        "drives": {"curiosity": 0.8},
        "goals": []
    }
    
    astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
    updates = await agent.conscious_workspace.process(astate)
    thoughts = updates["conscious_thoughts"]
    
    assert "Situational Analysis" in thoughts
    assert "Goal-Alignment" in thoughts
    assert "Execution Blueprint" in thoughts
