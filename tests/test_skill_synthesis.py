import asyncio
import json
from pathlib import Path
from unittest.mock import AsyncMock
import pytest
from core.base import AgentState
from subsystems.action.planner import ActionPlanner
from subsystems.decision.generator import OptionGenerator


@pytest.mark.asyncio
async def test_skill_synthesis_and_loading_offline(tmp_path: Path):
    """Verify skill synthesis, persistence, option discovery, and loading offline."""
    skills_dir = tmp_path / "skills"
    skills_dir.mkdir()

    mock_llm = AsyncMock()
    mock_llm.ainvoke.return_value = AsyncMock(
        content=json.dumps({
            "name": "git_commit",
            "steps": [
                {"step": 1, "tool": "terminal", "action": "run_shell", "param_key": "target"}
            ]
        })
    )

    planner = ActionPlanner(llm=mock_llm, skills_dir=skills_dir)
    generator = OptionGenerator(skills_dir=skills_dir)

    doc_text = """
    Usage: git commit -m <message>
    Description: Records changes to the repository.
    """

    state = AgentState(
        sensory_input={"text": doc_text},
        drives={"curiosity": 0.8},
        goals=[{"type": "learn_doc", "target": doc_text, "priority": 1.0}],
        best_option={"type": "learn_doc", "target": doc_text, "priority": 1.0}
    )

    # Turn 1: Synthesize skill from docs
    await planner.process(state)
    skill_path = skills_dir / "git_commit.json"
    assert skill_path.exists()
    skill_steps = json.loads(skill_path.read_text(encoding="utf-8"))
    assert len(skill_steps) == 1
    assert skill_steps[0]["tool"] == "terminal"

    # Turn 2: Discover and load synthesized skill in a fresh planner
    fresh_planner = ActionPlanner(llm=None, skills_dir=skills_dir)
    state.sensory_input = {"text": "I need to save my work using git_commit."}
    state.goals = [{"type": "git_commit", "target": "git commit -m 'Initial commit'", "priority": 1.0}]

    options_result = await generator.process(state)
    skill_options = [o for o in options_result["candidate_options"] if o["type"] == "git_commit"]
    assert len(skill_options) > 0
    assert skill_options[0]["priority"] > 0.5

    state.best_option = skill_options[0]
    plan_result = await fresh_planner.process(state)
    assert any("git commit" in str(s.get("param", "")) for s in plan_result["action_plan"])


@pytest.mark.live
@pytest.mark.asyncio
async def test_autonomous_skill_synthesis(tmp_path: Path):
    """Live LLM test for autonomous skill synthesis into an isolated temp directory."""
    from core.agent import HumanAgent

    skills_dir = tmp_path / "skills"
    skills_dir.mkdir()

    agent = HumanAgent()
    agent.action_planner.skills_dir = str(skills_dir)
    agent.option_generator.skills_dir = str(skills_dir)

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

    await agent.action_planner.process(state)

    files = [f.name for f in skills_dir.glob("*.json")]
    assert len(files) > 0, "At least one skill file should be created"

    skill_steps = json.loads((skills_dir / files[0]).read_text(encoding="utf-8"))
    assert len(skill_steps) > 0
    assert any(s["tool"] == "terminal" for s in skill_steps)

    skill_name = files[0][:-5]
    state.sensory_input = {"text": f"I need to save my work using {skill_name}."}
    state.goals = [{"type": skill_name, "target": "Initial commit", "priority": 1.0}]

    options_result = await agent.option_generator.process(state)
    skill_options = [o for o in options_result["candidate_options"] if o["type"] == skill_name]
    assert len(skill_options) > 0, f"Learned skill '{skill_name}' should be proposed"
    assert skill_options[0]["priority"] > 0.5

    state.best_option = skill_options[0]
    final_plan_result = await agent.action_planner.process(state)
    plan = final_plan_result["action_plan"]
    assert any("git commit" in str(s.get("param", "")) for s in plan)


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        asyncio.run(test_skill_synthesis_and_loading_offline(Path(td)))
