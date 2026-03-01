"""
Configuration management for the human-like agent.
Uses Pydantic for validation and environment variable loading.
"""

from pathlib import Path
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class MemoryConfig(BaseSettings):
    """Memory system configuration."""
    
    chromadb_path: Path = Field(default=Path("./data/chromadb"))
    checkpoint_path: Path = Field(default=Path("./data/checkpoints"))
    short_term_capacity: int = Field(default=20, description="Max items in short-term memory")
    episodic_retention_days: int = Field(default=30)
    
    model_config = SettingsConfigDict(env_prefix="MEMORY_")


class LLMConfig(BaseSettings):
    """LLM provider configuration."""
    
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    ollama_base_url: Optional[str] = "http://localhost:11434"
    
    default_model: str = Field(default="llama3.2")
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


class DriveConfig(BaseSettings):
    """Configuration for drive/motivation system."""
    
    survival_weight: float = Field(default=1.0, ge=0.0)
    curiosity_weight: float = Field(default=0.8, ge=0.0)
    achievement_weight: float = Field(default=0.7, ge=0.0)
    social_weight: float = Field(default=0.6, ge=0.0)
    meaning_weight: float = Field(default=0.5, ge=0.0)
    
    model_config = SettingsConfigDict(env_prefix="DRIVE_")


class AgentConfig(BaseSettings):
    """Main agent configuration."""
    
    agent_name: str = Field(default="Human-Like Agent")
    log_level: str = Field(default="INFO")
    
    # Subsystem configs
    memory: MemoryConfig = Field(default_factory=MemoryConfig)
    llm: LLMConfig = Field(default_factory=LLMConfig)
    drives: DriveConfig = Field(default_factory=DriveConfig)
    
    # Execution settings
    max_iterations: int = Field(default=1000, description="Max loop iterations before requiring rest")
    rest_threshold: float = Field(default=0.8, description="Resource depletion threshold for rest")
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    
    def model_post_init(self, __context) -> None:
        """Ensure data directories exist."""
        self.memory.chromadb_path.mkdir(parents=True, exist_ok=True)
        self.memory.checkpoint_path.mkdir(parents=True, exist_ok=True)


# Global config instance
_config: Optional[AgentConfig] = None


def get_config() -> AgentConfig:
    """Get the global configuration instance."""
    global _config
    if _config is None:
        _config = AgentConfig()
    return _config


def reload_config() -> AgentConfig:
    """Reload configuration from environment."""
    global _config
    _config = AgentConfig()
    return _config
