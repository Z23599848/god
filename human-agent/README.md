# Human-Like Autonomous Agent

A cognitive architecture implementing human-equivalent autonomous agent loops with perception, memory, emotion, identity, social context, needs, and self-regulation.

## Architecture Overview

Unlike simple sense→plan→act loops, this agent continuously integrates multiple cognitive subsystems in parallel:

```
┌─────────────────────────────────────────────────────────────┐
│                    CONTINUOUS COGNITIVE LOOP                 │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────┐    ┌──────────┐    ┌──────────┐             │
│  │ Perceive │───▶│  Think   │───▶│   Act    │             │
│  │  World   │    │ Simulate │    │ Execute  │             │
│  └──────────┘    └──────────┘    └──────────┘             │
│       │               │                │                    │
│       ▼               ▼                ▼                    │
│  ┌──────────────────────────────────────────┐              │
│  │              MEMORY SYSTEM                │              │
│  │  Short-term • Long-term • Episodic        │              │
│  │  Semantic • Procedural                    │              │
│  └──────────────────────────────────────────┘              │
│       ▲               ▲                ▲                    │
│  ┌────┴───┐     ┌────┴────┐     ┌────┴─────┐              │
│  │ Self   │     │ Drives  │     │ Emotion  │              │
│  │ Model  │     │ & Goals │     │ & Social │              │
│  └────────┘     └─────────┘     └──────────┘              │
│                                                              │
└─────────────────────────────────────────────────────────────┘
```

### Key Subsystems

1. **Perception**: Constructs subjective world model from sensory input
2. **Memory**: Multi-layered (short/long-term, episodic, semantic, procedural)
3. **Self-Model**: Identity, values, capabilities, autobiographical history
4. **Drives**: Competing motivations (survival, curiosity, achievement, social, meaning)
5. **Attention**: Limited budget allocation to relevant stimuli
6. **Cognition**: Reasoning, imagination, future simulation
7. **Decision**: Multi-criteria action selection based on predicted outcomes
8. **Emotion**: Priority signals that influence attention, learning, decisions
9. **Learning**: Belief updating, skill acquisition, meta-learning
10. **Reflection**: Meta-cognition and self-improvement
11. **Social**: Theory of mind, relationship tracking
12. **Body**: Physiological regulation, homeostasis, rest/consolidation

## Technology Stack

- **LangGraph**: Foundation for durable, stateful agent loops with memory
- **ChromaDB**: Vector similarity for semantic memory and episodic retrieval
- **Python 3.11+**: Main implementation language
- **NetworkX**: Graph representations for world model and social networks

## Installation

### Prerequisites

- Python 3.11 or higher
- pip and virtual environment support

### Setup

```bash
# Clone the repository
cd human-agent

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate  # On Linux/Mac

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env and add your API keys
```

## Quick Start

```python
# Coming soon - basic usage example
from human_agent import HumanAgent

agent = HumanAgent()
agent.run()
```

## Project Status

🚧 **Phase 0: Framework Integration** (In Progress)
- [x] Project structure created
- [x] LangGraph foundation setup
- [ ] Basic StateGraph skeleton
- [ ] Memory stores configuration
- [ ] Example subsystem node

See [task.md](file:///home/oem/.gemini/antigravity/brain/d7b6797b-eba0-48e9-8450-01d4e218147e/task.md) for detailed progress.

## Documentation

- [Implementation Plan](file:///home/oem/.gemini/antigravity/brain/d7b6797b-eba0-48e9-8450-01d4e218147e/implementation_plan.md) - Detailed architectural design and phases
- [Deep Research Report](file:///home/oem/god/deep-research-report.md) - Analysis of autonomous agent frameworks

## Inspiration

This architecture is inspired by the continuous cognitive processes in human cognition, where:
- Humans are **prediction-driven adaptive systems**
- Multiple subsystems run in **parallel**, not sequentially
- **Memory, emotion, and identity** are core to decision-making
- **Meta-cognition** enables continuous self-improvement

## License

TBD - Open source (specific license to be determined)
