
from config import config
from langchain_openai import ChatOpenAI
import asyncio

async def test_chat():
    print(f"Testing ChatOpenAI with base_url={config.OPENAI_BASE_URL}")
    try:
        llm = ChatOpenAI(
            model="gpt-4o-mini", 
            api_key=config.OPENAI_API_KEY, 
            base_url=config.OPENAI_BASE_URL
        )
        print("Initialized LLM")
        
        resp = await llm.ainvoke("Hello")
        print(f"Response: {resp.content}")
    except Exception as e:
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_chat())
