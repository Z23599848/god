import asyncio
from langchain_ollama import ChatOllama
from core.config import get_config

async def test_llm():
    config = get_config()
    llm = ChatOllama(
        model=config.llm.default_model,
        base_url=config.llm.ollama_base_url,
        temperature=config.llm.temperature
    )
    print(f"DEBUG: Testing LLM with model: {config.llm.default_model} at {config.llm.ollama_base_url}")
    try:
        resp = await llm.ainvoke("Say 'HELLO' and nothing else.")
        print(f"DEBUG: LLM Response: '{resp.content}'")
    except Exception as e:
        print(f"DEBUG: LLM Failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_llm())
