import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState
from langchain_core.messages import HumanMessage

@pytest.mark.live
@pytest.mark.asyncio
async def test_gold_price_parsing_logic():
    """Verify that the agent pivots to terminal if blocked while searching for gold price."""
    agent = HumanAgent()
    agent.compiled_graph = agent.graph.compile(checkpointer=agent.checkpointer)
    
    # turn 1: User asks for gold price
    user_input = "What is the current price of gold?"
    state = {
        "iteration": 0,
        "energy": 1.0,
        "messages": [HumanMessage(content=user_input)],
        "sensory_input": {"text": user_input},
        "arousal": 0.5,
        "cognitive_load": 0.1
    }
    
    config = {"configurable": {"thread_id": "gold_test_multi"}}

    # --- TURN 1 ---
    print("\n--- TURN 1: Initial Search ---")
    async for step_result in agent.compiled_graph.astream(state, config=config):
        for node_name, updated_state in step_result.items():
            state = updated_state
    
    outcome_1 = state.get("last_outcome", {})
    print(f"Turn 1 Outcome: {outcome_1.get('success')} (Error: {outcome_1.get('error_class')})")
    
    # --- TURN 2 (The God-Tier Pivot) ---
    print("\n--- TURN 2: Responding to failure/block ---")
    # Sensory input is empty on turnover
    state["sensory_input"] = {}
    
    async for step_result in agent.compiled_graph.astream(state, config=config):
        for node_name, updated_state in step_result.items():
            state = updated_state
            if "conscious_thoughts" in updated_state:
                print(f"[Thought]: {updated_state['conscious_thoughts'][:200]}...")

    # Verify pivot to terminal if blocked
    plan_2 = state.get("action_plan", [])
    print(f"Turn 2 Plan: {plan_2}")
    
    # If turn 1 was blocked, turn 2 should have used terminal
    if outcome_1.get("error_class") == "BLOCKED_BY_WAF":
        assert any(step["tool"] == "terminal" for step in plan_2)
        print("\n🏆 God-Tier Verification SUCCESS: Agent detected block and pivoted to terminal!")
    else:
        print("\n✓ Verification: Agent successfully found info or is continuing.")


if __name__ == "__main__":
    asyncio.run(test_gold_price_parsing_logic())
