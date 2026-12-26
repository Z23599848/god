import asyncio
import pytest
from core.agent import HumanAgent
from core.base import AgentState
from langchain_core.messages import HumanMessage
import os

@pytest.mark.live
@pytest.mark.asyncio
async def test_vdt_02_audit_and_compress():
    """Verify Stage 3: System Audit, Compression, and Memory Recording."""
    agent = HumanAgent()
    agent.compiled_graph = agent.graph.compile(checkpointer=agent.checkpointer)
    
    # Task: Audit and compress
    user_input = "Audit the 'tests/' directory for files > 1MB, compress them with gzip, and record the space saved in semantic memory."
    state = {
        "iteration": 0,
        "energy": 1.0,
        "messages": [HumanMessage(content=user_input)],
        "sensory_input": {"text": user_input},
        "arousal": 0.5,
        "cognitive_load": 0.1,
        "thread_id": "vdt_02_test"
    }
    
    config = {"configurable": {"thread_id": "vdt_02_test"}}

    print("\n--- TURN 1: Auditing and Planning ---")
    async for step_result in agent.compiled_graph.astream(state, config=config):
        for node_name, updated_state in step_result.items():
            state = updated_state
            if "conscious_thoughts" in updated_state:
                 print(f"[Thought]: {updated_state['conscious_thoughts'][:150]}...")
            if "action_plan" in updated_state and node_name == "act":
                 print(f"[Plan]: {updated_state['action_plan']}")

    # --- TURN 2: Execution and Learning ---
    print("\n--- TURN 2: Execution & Recording ---")
    state["sensory_input"] = {}
    async for step_result in agent.compiled_graph.astream(state, config=config):
        for node_name, updated_state in step_result.items():
            state = updated_state
            if node_name == "act":
                results = state.get("action_results", [])
                for res in results:
                    print(f"[Action]: {res['step']} -> {res['result'].get('detail')}")

    # --- VERIFICATION ---
    # Check if gzip file exists
    assert os.path.exists("tests/large_test.log.gz")
    print("\n✅ Verification SUCCESS: large_test.log was compressed!")

    # Check semantic memory
    facts = await agent.semantic_memory.retrieve({"query": "space saved"}, k=1)
    assert len(facts) > 0
    print(f"✅ Verification SUCCESS: Recorded space saving in memory: {facts[0].get('content')}")

if __name__ == "__main__":
    asyncio.run(test_vdt_02_audit_and_compress())
