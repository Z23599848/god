"""
Logging utilities with rich formatting.
"""

import logging
from rich.logging import RichHandler
from rich.console import Console
from core.config import get_config


console = Console()


def setup_logging():
    """Configure logging with rich handler."""
    config = get_config()
    
    logging.basicConfig(
        level=config.log_level,
        format="%(message)s",
        datefmt="[%X]",
        handlers=[RichHandler(console=console, rich_tracebacks=True)]
    )
    
    return logging.getLogger("human_agent")


logger = setup_logging()
