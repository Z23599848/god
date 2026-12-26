import sys
import pytest
from core.base import AgentState
from subsystems.decision.generator import OptionGenerator
from subsystems.action.planner import ActionPlanner
from subsystems.action.executor import ActionExecutor


@pytest.mark.asyncio
async def test_terminal_tool_integration():
    """Verify that the agent can generate, plan, and execute a terminal action."""
    generator = OptionGenerator()
    planner = ActionPlanner(llm=None)
    executor = ActionExecutor()

    cmd = f'"{sys.executable}" -c "print(\'core\')"'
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

    # 1. Test Option Generation (keyword-triggered shell command routes to research/terminal)
    astate = AgentState(**{k: v for k, v in state.items() if k in AgentState.__dataclass_fields__})
    gen_updates = await generator.process(astate)
    options = gen_updates["candidate_options"]
    assert any(o["type"] in ("terminal", "research") for o in options)

    # 2. Test Planning
    astate.best_option = {"type": "terminal", "target": cmd}
    plan_updates = await planner.process(astate)
    plan = plan_updates["action_plan"]
    assert plan[0]["tool"] == "terminal"
    assert plan[0]["param"] == cmd

    # 3. Test Execution
    astate.action_plan = plan
    exec_updates = await executor.process(astate)
    assert exec_updates["last_outcome"]["success"] is True
    assert "core" in exec_updates["last_outcome"]["details"]


@pytest.mark.live
@pytest.mark.asyncio
async def test_conscious_reasoning_depth():
    """Verify that the new prompt generates structured, deep thoughts."""
    from core.agent import HumanAgent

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
