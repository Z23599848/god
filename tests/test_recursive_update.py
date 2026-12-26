import asyncio
from pathlib import Path
import pytest
from core.base import AgentState
from subsystems.decision.generator import OptionGenerator
from subsystems.action.executor import ActionExecutor


@pytest.mark.asyncio
async def test_recursive_self_modification(tmp_path: Path):
    # 1. Create an isolated copy of the buggy subsystem inside tmp_path
    rel_path = Path("human-agent/subsystems/test_buggy.py")
    buggy_file = tmp_path / rel_path
    buggy_file.parent.mkdir(parents=True, exist_ok=True)
    original_code = (
        "from core.base import Subsystem, AgentState\n"
        "from typing import Dict, Any\n\n"
        "class BuggySubsystem(Subsystem):\n"
        "    async def process(self, state: AgentState) -> Dict[str, Any]:\n"
        "        score = 100 / (state.arousal - 0.5)\n"
        "        return {'buggy_score': score}\n"
    )
    buggy_file.write_text(original_code, encoding="utf-8")

    option_generator = OptionGenerator(skills_dir=tmp_path / "skills")
    action_executor = ActionExecutor(project_root=tmp_path)

    state = AgentState(
        conscious_thoughts=(
            "I found a bug in human-agent/subsystems/test_buggy.py. "
            "It divides by zero when arousal is 0.5. "
            "I need to rewrite the subsystem to add a safety guard."
        ),
        sensory_input={"text": "The test_buggy subsystem is crashing."}
    )

    # 2. Generator should suggest write_code
    gen_result = await option_generator.process(state)
    options = gen_result["candidate_options"]
    write_opt = next((o for o in options if o["type"] == "write_code"), None)

    assert write_opt is not None
    assert write_opt["target"]["path"] == "human-agent/subsystems/test_buggy.py"

    # 3. Apply fix through ActionExecutor
    fixed_code = original_code.replace(
        "score = 100 / (state.arousal - 0.5)",
        "score = 100 / (state.arousal - 0.5) if (state.arousal - 0.5) != 0 else 0"
    )

    state.best_option = write_opt
    state.best_option["target"]["content"] = fixed_code
    state.action_plan = [
        {"step": 1, "tool": "system", "action": "write_code", "param": state.best_option["target"]}
    ]

    exec_result = await action_executor.process(state)
    outcome = exec_result["last_outcome"]

    assert outcome["success"] is True
    assert "updated and validated" in outcome["details"]
    assert buggy_file.with_suffix(".py.bak").exists()

    final_code = buggy_file.read_text(encoding="utf-8")
    assert "if (state.arousal - 0.5) != 0 else 0" in final_code


@pytest.mark.asyncio
async def test_recursive_update_rejects_outside_project_root(tmp_path: Path):
    project_root = tmp_path / "project"
    project_root.mkdir()
    outside_file = tmp_path / "outside.py"
    outside_file.write_text("x = 1\n", encoding="utf-8")

    executor = ActionExecutor(project_root=project_root)
    state = AgentState(
        action_plan=[
            {"step": 1, "tool": "system", "action": "write_code",
             "param": {"path": str(outside_file), "content": "x = 2\n"}}
        ]
    )
    exec_result = await executor.process(state)
    assert exec_result["last_outcome"]["success"] is False
    assert "Permission Denied" in exec_result["last_outcome"]["details"]
    assert outside_file.read_text(encoding="utf-8") == "x = 1\n"


@pytest.mark.asyncio
async def test_recursive_update_rolls_back_syntax_error(tmp_path: Path):
    target_file = tmp_path / "module.py"
    target_file.write_text("x = 1\n", encoding="utf-8")

    executor = ActionExecutor(project_root=tmp_path)
    state = AgentState(
        action_plan=[
            {"step": 1, "tool": "system", "action": "write_code",
             "param": {"path": "module.py", "content": "def broken(:\n"}}
        ]
    )
    exec_result = await executor.process(state)
    assert exec_result["last_outcome"]["success"] is False
    assert "Rollback triggered" in exec_result["last_outcome"]["details"]
    assert target_file.read_text(encoding="utf-8") == "x = 1\n"


if __name__ == "__main__":
    import tempfile
    with tempfile.TemporaryDirectory() as td:
        asyncio.run(test_recursive_self_modification(Path(td)))
