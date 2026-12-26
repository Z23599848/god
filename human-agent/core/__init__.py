"""Human-like autonomous agent core package."""

from core.base import AgentState, Subsystem, Experience

__all__ = [
    "HumanAgent",
    "get_config",
    "AgentConfig",
    "AgentState",
    "Subsystem",
    "Experience",
]


def __getattr__(name: str):
    if name == "HumanAgent":
        from core.agent import HumanAgent
        return HumanAgent
    if name in ("get_config", "AgentConfig"):
        from core import config
        return getattr(config, name)
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
