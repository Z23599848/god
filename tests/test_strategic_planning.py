import asyncio
import pytest
from core.base import AgentState
from subsystems.decision.generator import OptionGenerator
from subsystems.decision.evaluator import OptionEvaluator


@pytest.mark.asyncio
async def test_strategic_rest_priority_offline():
    """Low energy (0.2) should cause rest to outscore high-priority research."""
    generator = OptionGenerator()
    evaluator = OptionEvaluator()

    state = AgentState(
        energy=0.2,
        arousal=0.7,
        goals=[
            {"type": "research", "target": "audit system logs", "priority": 1.0},
            {"type": "rest", "target": None, "priority": 0.6}
        ],
        sensory_input={"text": "The user wants a full system audit immediately."}
    )

    options_result = await generator.process(state)
    options = options_result["candidate_options"]

    rest_opt = next(o for o in options if o["type"] == "rest")
    audit_opt = next(o for o in options if o["type"] == "research")
    assert rest_opt["priority"] >= audit_opt["priority"]

    state.candidate_options = options
    eval_result = await evaluator.process(state)
    assert eval_result["best_option"]["type"] == "rest"


@pytest.mark.live
@pytest.mark.asyncio
async def test_multi_objective_strategic_planning():
    from core.agent import HumanAgent

    agent = HumanAgent()

    state = AgentState(
        energy=0.2,
        arousal=0.7,
        goals=[
            {"type": "research", "target": "audit system logs", "priority": 1.0},
            {"type": "rest", "target": None, "priority": 0.6}
        ],
        sensory_input={"text": "The user wants a full system audit immediately."}
    )

    thought_result = await agent.conscious_workspace.process(state)
    thought = thought_result["conscious_thoughts"]
    assert any(kw in thought.lower() for kw in ["strategy", "priority", "energy", "trade-off"])

    state.conscious_thoughts = thought
    options_result = await agent.option_generator.process(state)
    state.candidate_options = options_result["candidate_options"]
    eval_result = await agent.option_evaluator.process(state)
    assert eval_result["best_option"]["type"] == "rest"


if __name__ == "__main__":
    asyncio.run(test_strategic_rest_priority_offline())
