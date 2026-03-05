import asyncio
import os
import json
import pytest
from core.agent import HumanAgent
from core.base import AgentState

@pytest.mark.asyncio
async def test_autonomous_skill_synthesis():
    # Setup: Ensure skills dir is clean for test
    # The ActionPlanner now uses an absolute path relative to its location
    # Root is /home/oem/god
    skills_dir = "/home/oem/god/skills"
    test_skill_path = os.path.join(skills_dir, "git_commit.json")
    if not os.path.exists(skills_dir):
        os.makedirs(skills_dir)
    if os.path.exists(test_skill_path):
        os.remove(test_skill_path)

    agent = HumanAgent()
    
    # Simulate the agent seeing documentation for a new tool
    doc_text = """
    Usage: git commit -m <message>
    Description: Records changes to the repository.
    The message should be a short summary of the changes.
    """
    
    state = AgentState(
        sensory_input={"text": doc_text},
        drives={"curiosity": 0.8},
        goals=[{"type": "learn_doc", "target": doc_text, "priority": 1.0}],
        best_option={"type": "learn_doc", "target": doc_text, "priority": 1.0}
    )

    # TURN 1: The agent should recognize the doc and synthesize a skill
    # We call ActionPlanner directly to simulate the loop
    planner_result = await agent.action_planner.process(state)
    
    # Check if a skill was synthesized
    files = [f for f in os.listdir(skills_dir) if f.endswith(".json")]
    print(f"DEBUG: Files in skills dir: {files}")
    assert len(files) > 0, "At least one skill file should be created"
    
    test_skill_path = os.path.join(skills_dir, files[0])
    with open(test_skill_path, "r") as f:
        skill_steps = json.load(f)
        assert len(skill_steps) > 0
        assert any(s["tool"] == "terminal" for s in skill_steps)

    skill_name = files[0][:-5]
    print(f"\n✅ Phase 16: Skill Synthesis Verified (Skill: {skill_name}).")

    # TURN 2: Verify the skill can be proposed and loaded
    # Update state to simulate later turn
    state.sensory_input = {"text": f"I need to save my work using {skill_name}."}
    state.goals = [{"type": skill_name, "target": "Initial commit", "priority": 1.0}]
    
    # OptionGenerator should now find the skill
    options_result = await agent.option_generator.process(state)
    options = options_result["candidate_options"]
    
    skill_options = [o for o in options if o["type"] == skill_name]
    assert len(skill_options) > 0, f"Learned skill '{skill_name}' should be proposed"
    assert skill_options[0]["priority"] > 0.5 

    # ActionPlanner should load the skill from file
    state.best_option = skill_options[0]
    final_plan_result = await agent.action_planner.process(state)
    plan = final_plan_result["action_plan"]
    
    assert any("git commit" in str(s.get("param", "")) for s in plan), "Plan should contain git commit command"
    
    print("✅ Phase 16: Skill Loading & Execution Verified.")

if __name__ == "__main__":
    asyncio.run(test_autonomous_skill_synthesis())
