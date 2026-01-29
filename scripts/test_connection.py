
import asyncio
import logging
import sys
import os

# Add parent directory to path to import config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from aiogram import Bot
from config import config

async def test_connection():
    logging.basicConfig(level=logging.INFO)
    print(f"Testing connection with token: {config.TELEGRAM_BOT_TOKEN[:10]}...")
    
    bot = Bot(token=config.TELEGRAM_BOT_TOKEN)
    try:
        user = await bot.get_me()
        print(f"SUCCESS: Connected as {user.full_name} (@{user.username})")
        print(f"ID: {user.id}")
    except Exception as e:
        print(f"FAILED: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(test_connection())
