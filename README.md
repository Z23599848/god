# god — Multi-Subsystem Cognitive Agent

A modular cognitive architecture (`human-agent/`) built on **LangGraph** that coordinates specialized subsystems in a continuous loop: homeostasis regulation, perception, memory, self-modeling, drives, attention, cognition, decision-making, action execution, emotion regulation, language, and social cognition.

## Architecture

```mermaid
flowchart LR
    Reg["Regulate Body<br/>(drives)"] --> Perc["Perceive<br/>(perception, language, social)"]
    Perc --> Mem["Update Memory<br/>(memory)"]
    Mem --> Self["Update Self-Model<br/>(self_model)"]
    Self --> Drives["Update Drives<br/>(drives)"]
    Drives --> Attn["Allocate Attention<br/>(cognition)"]
    Attn --> Think["Think<br/>(cognition)"]
    Think --> Decide["Decide<br/>(decision)"]
    Decide --> Act["Act<br/>(action)"]
    Act --> Audit["Self-Audit<br/>(action)"]
    Audit --> Learn["Learn<br/>(action)"]
    Learn --> Reflect["Reflect<br/>(language)"]
    Reflect --> Emo["Regulate Emotions<br/>(emotion)"]
    Emo --> Rest{"Needs Rest?"}
    Rest -- rest --> Sleep["Rest & Consolidate"] --> Reg
    Rest -- continue --> Reg
```

### Subsystems (`human-agent/subsystems/`)

| Subsystem | Package | Responsibility |
| :--- | :--- | :--- |
| **Perception** | `subsystems/perception/` | Sensory abstraction, multimodal integration, NetworkX world model, predictive processing (`prediction_error`) |
| **Cognition** | `subsystems/cognition/` | Attention saliency filtering, System 1 unconscious heuristics/reflexes, System 2 LLM conscious workspace |
| **Memory** | `subsystems/memory/` | Short-term working buffer plus ChromaDB-backed long-term, episodic, semantic, and procedural stores |
| **Emotion** | `subsystems/emotion/` | Valence/arousal affective state, emotion regulation strategies, slow-moving mood model |
| **Drives** | `subsystems/drives/` | Homeostatic regulation (energy, cognitive load, arousal) and competing drives (`survival`, `curiosity`, etc.) |
| **Decision** | `subsystems/decision/` | Candidate option generation, multi-objective evaluation with energy/mood modulation, risk assessment |
| **Action** | `subsystems/action/` | Action planning with dynamic skill synthesis/loading, tool execution (browser, terminal, internal, memory, LLM, system), feedback, self-correction |
| **Language** | `subsystems/language/` | Lightweight NLU (intent, entities, sentiment), dialogue state tracking, LLM-based NLG reflections/replies |
| **Self-Model** | `subsystems/self_model/` | Identity & core values, capability confidence tracking, autobiographical history |
| **Social** | `subsystems/social/` | Theory of Mind user modeling, exponential-moving-average trust model, collaborative stance selection |
| **UI** | `human-agent/ui/` | FastAPI + WebSocket control server (`ui/server.py`) and static frontend (`ui/index.html`, `ui/static/`) |

Additional core components:
- `human-agent/core/base.py`: `AgentState` dataclass and abstract subsystem/memory/perception/decision interfaces.
- `human-agent/core/config.py`: Pydantic settings (`AgentConfig`, `MemoryConfig`, `LLMConfig`, `DriveConfig`).
- `human-agent/core/agent.py`: `HumanAgent` LangGraph `StateGraph` orchestrator.
- `human-agent/subsystems/browser.py`: Playwright-based browser automation helper.
- `skills/`: Synthesized reusable JSON action templates (e.g. `skills/git_commit.json`).
- `tests/` & `human-agent/tests/`: End-to-end and per-phase subsystem verification suites.

> **Note on `data/chromadb/`**: Existing ChromaDB files under `data/chromadb/` are currently tracked in git and preserved intentionally. Root `.gitignore` ignores future untracked runtime DB/checkpoint artifacts under `data/chromadb/` and `data/checkpoints/`.

## Setup

### Prerequisites
- Python 3.11+
- Optional for live runs: local [Ollama](https://ollama.com/) server with a pulled model (default `llama3.2`) and Playwright Chromium/Brave browser

### Installation

```bash
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows PowerShell:
# .venv\Scripts\Activate.ps1

pip install -r human-agent/requirements.txt
cp human-agent/.env.example human-agent/.env
```

Edit `human-agent/.env` as needed (`OLLAMA_BASE_URL`, `OPENAI_API_KEY`, `MEMORY_CHROMADB_PATH`, etc.).

## Running

```bash
# Run the main agent loop (requires live LLM)
cd human-agent
python main.py

# Or start the Web UI server on http://localhost:8001
python ui/server.py
```

## Testing

Offline unit and mocked integration tests run from the repository root with **no LLM API keys, Ollama server, or network access required**. Tests that inherently require a live LLM, external network, or live browser are marked `@pytest.mark.live` and deselected by default in `pytest.ini`.

```bash
# Run offline test suite (default via pytest.ini)
pytest

# Run live integration tests (requires Ollama / network / browser)
pytest -m live

# Syntax check across all Python files
python -m compileall -q human-agent tests
```

## Repository Layout

```
.
├── .github/workflows/ci.yml   # Automated offline CI checks
├── .gitignore                 # Root ignore rules
├── pytest.ini                 # Test discovery, pythonpath, live marker config
├── deep-research-report.md    # Framework research notes
├── skills/                    # Learned JSON action skill templates
├── tests/                     # Cross-phase & AGI verification tests
├── data/chromadb/             # Legacy tracked vector store snapshot
└── human-agent/
    ├── core/                  # AgentState, config, LangGraph orchestrator
    ├── subsystems/            # 10 cognitive subsystem packages + browser
    ├── ui/                    # FastAPI WebSocket dashboard
    ├── utils/                 # Logging utilities
    ├── tests/                 # Phase 1-12 & VDT test suites
    ├── main.py                # CLI entry point
    ├── requirements.txt       # Python dependencies
    └── .env.example           # Example environment configuration
```
