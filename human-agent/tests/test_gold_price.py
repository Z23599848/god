import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState
from langchain_core.messages import HumanMessage

@pytest.mark.asyncio
async def test_gold_price_parsing_logic():
    """Verify that the agent can generate a plan to find the gold price and process the result."""
    agent = HumanAgent()
    agent.compiled_graph = agent.graph.compile(checkpointer=agent.checkpointer)
    
    # turn 1: User asks for gold price
    user_input = "What is the current price of gold?"
    state = {
        "iteration": 0,
        "energy": 1.0,
        "messages": [HumanMessage(content=user_input)],
        "sensory_input": {"text": user_input}
    }
    
    # We step through the graph
    print("\n--- Agent Processing Gold Price Request ---")
    final_state = state
    async for step_result in agent.compiled_graph.astream(state, config={"configurable": {"thread_id": "gold_test"}}):
        for node_name, updated_state in step_result.items():
            final_state = updated_state
            if "conscious_thoughts" in updated_state:
                print(f"\n[Thought]: {updated_state['conscious_thoughts'][:300]}...")

    # Verify decision
    decision = final_state.get("current_decision", {})
    print(f"\n[Decision]: {decision}")
    assert decision.get("type") in ["learn", "research", "explore"]
    
    # Verify plan
    plan = final_state.get("action_plan", [])
    print(f"\n[Plan]: {plan}")
    assert len(plan) > 0
    assert any(step["tool"] in ["browser", "terminal"] for step in plan)
    
    # Verify execution outcome (last turn)
    outcome = final_state.get("last_outcome", {})
    print(f"\n[Outcome]: {outcome}")
    assert outcome.get("success") is True
    
    # Check if the summary or dialogue mentions gold
    reflection = final_state.get("agent_reflection", "")
    print(f"\n[Reflection]: {reflection}")
    assert "gold" in reflection.lower() or "price" in reflection.lower()

if __name__ == "__main__":
    asyncio.run(test_gold_price_parsing_logic())
