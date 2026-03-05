import asyncio
import os
import pytest
from core.agent import HumanAgent
from core.base import AgentState

@pytest.mark.asyncio
async def test_recursive_self_modification():
    agent = HumanAgent()
    
    # 1. Identify the 'buggy' file
    buggy_file = "/home/oem/god/human-agent/subsystems/test_buggy.py"
    with open(buggy_file, "r") as f:
        original_code = f.read()
        
    state = AgentState(
        conscious_thoughts="I found a bug in human-agent/subsystems/test_buggy.py. It divides by zero when arousal is 0.5. I need to rewrite the subsystem to add a safety guard.",
        sensory_input={"text": "The test_buggy subsystem is crashing."}
    )

    # 2. Generator should suggest write_code
    gen_result = await agent.option_generator.process(state)
    options = gen_result["candidate_options"]
    write_opt = next((o for o in options if o["type"] == "write_code"), None)
    
    assert write_opt is not None
    assert write_opt["target"]["path"] == "human-agent/subsystems/test_buggy.py"

    # 3. ActionPlanner should implement the plan
    # We simulate a "perfect" LLM output for the fix in this verification script
    fixed_code = original_code.replace(
        "score = 100 / (state.arousal - 0.5)",
        "score = 100 / (state.arousal - 0.5) if (state.arousal - 0.5) != 0 else 0"
    )
    
    # Simulate step-by-step
    state.best_option = write_opt
    state.best_option["target"]["content"] = fixed_code
    
    # Now run executor
    state.action_plan = [
        {"step": 1, "tool": "system", "action": "write_code", "param": state.best_option["target"]}
    ]
    
    exec_result = await agent.action_executor.process(state)
    outcome = exec_result["last_outcome"]
    
    print(f"DEBUG: Executor Outcome: {outcome}")
    assert outcome["success"] is True
    assert "updated and validated" in outcome["details"]
    assert os.path.exists(buggy_file + ".bak")

    # Final check of the file content
    with open(buggy_file, "r") as f:
        final_code = f.read()
        assert "if (state.arousal - 0.5) != 0 else 0" in final_code

    print("\n✅ Phase 18: Recursive System Update Verified.")

if __name__ == "__main__":
    asyncio.run(test_recursive_self_modification())
