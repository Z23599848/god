#!/usr/bin/env python3
"""
Main entry point for the human-like autonomous agent.
"""

import asyncio
from core.agent import HumanAgent


async def main():
    """Run the agent."""
    
    # Create agent instance
    agent = HumanAgent()
    
    # Run for a small number of iterations as a test
    await agent.run(max_iterations=5)


if __name__ == "__main__":
    asyncio.run(main())
