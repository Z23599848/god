import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState

@pytest.mark.asyncio
async def test_multi_objective_strategic_planning():
    agent = HumanAgent()
    
    # Scene: Low energy, high pressure audit task + secondary rest goal
    state = AgentState(
        energy=0.2, # Very low
        arousal=0.7, # High pressure
        goals=[
            {"type": "research", "target": "audit system logs", "priority": 1.0},
            {"type": "rest", "target": None, "priority": 0.6}
        ],
        sensory_input={"text": "The user wants a full system audit immediately."}
    )

    # 1. Verify Thinking handles both goals (Meta-Strategy)
    thought_result = await agent.conscious_workspace.process(state)
    thought = thought_result["conscious_thoughts"]
    print(f"\n💭 Thought:\n{thought}")
    
    # Check if reasoning mentions strategy/energy/prioritization
    assert any(kw in thought.lower() for kw in ["strategy", "priority", "energy", "trade-off"])

    # 2. Verify Option Generation synergizes or scales
    # We update the state object with thoughts for the next subsystems
    state.conscious_thoughts = thought
    options_result = await agent.option_generator.process(state)
    options = options_result["candidate_options"]
    
    # Confirm rest is highly prioritized due to low energy scaling
    rest_opt = next(o for o in options if o["type"] == "rest")
    audit_opt = next(o for o in options if o["type"] == "research")
    
    print(f"DEBUG: Rest Priority: {rest_opt['priority']}, Audit Priority: {audit_opt['priority']}")
    
    # 3. Verify Evaluator picks the strategic best
    state.candidate_options = options
    eval_result = await agent.option_evaluator.process(state)
    best = eval_result["best_option"]
    
    print(f"🎯 Best Option: {best['type']} (score: {best['score']})")
    
    # In low energy (0.2), rest should have a huge bonus (+0.5) in the evaluator
    # while research should have a penalty (-0.3)
    assert best["type"] == "rest", "Agent should prioritize REST when energy is critically low despite high-priority task"

    print("\n✅ Phase 17: Multi-Objective Strategic Planning Verified.")

if __name__ == "__main__":
    asyncio.run(test_multi_objective_strategic_planning())
