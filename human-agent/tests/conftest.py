"""Shared fixtures for human-agent tests to keep runs isolated from repo data/."""

import pytest
from core.config import reload_config


@pytest.fixture(autouse=True)
def isolated_memory_paths(tmp_path, monkeypatch):
    """Redirect ChromaDB and checkpoint paths to a temporary directory per test."""
    chroma_dir = tmp_path / "chromadb"
    checkpoint_dir = tmp_path / "checkpoints"
    monkeypatch.setenv("MEMORY_CHROMADB_PATH", str(chroma_dir))
    monkeypatch.setenv("MEMORY_CHECKPOINT_PATH", str(checkpoint_dir))
    reload_config()
    yield
    reload_config()
