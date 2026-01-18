
import asyncio
import logging
import sys
from aiogram import Bot, Dispatcher, types
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties

from config import config
from bot.handlers import router as bot_router
from services.rag_service import rag_service

# Configure logging
logging.basicConfig(level=logging.INFO, stream=sys.stdout)

async def main():
    if not config.TELEGRAM_BOT_TOKEN:
        logging.error("TELEGRAM_BOT_TOKEN is not set")
        return

    # Initialize Bot
    bot = Bot(token=config.TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()

    # Register routers
    dp.include_router(bot_router)

    # Startup event
    await rag_service.refresh_knowledge_base() 
    
    # Set Menu Commands
    from aiogram.types import BotCommand
    commands = [
        BotCommand(command="pay", description="💳 Оплата"),
        BotCommand(command="inscription", description="✍️ Надпись на торте")
    ]
    await bot.set_my_commands(commands)

    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exit")
