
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
    
    # Set Menu Button to open Mini App
    from aiogram.types import MenuButtonWebApp, WebAppInfo
    
    # URL должен быть HTTPS. Для локальной разработки используй ngrok или GitHub Pages
    MINI_APP_URL = config.MINI_APP_URL
    logging.info(f"DEBUG: MINI_APP_URL read from config: '{MINI_APP_URL}'")
    
    if MINI_APP_URL:
        menu_button = MenuButtonWebApp(
            text="🛒",
            web_app=WebAppInfo(url=MINI_APP_URL)
        )
        await bot.set_chat_menu_button(menu_button=menu_button)
        logging.info(f"Menu button set to Mini App: {MINI_APP_URL}")
    else:
        logging.warning("MINI_APP_URL not set, menu button not configured")

    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("🤖 Bot is starting polling...")
    try:
        await dp.start_polling(bot, polling_timeout=60, handle_signals=False)
    except Exception as e:
        logging.error(f"Polling error: {e}")

if __name__ == "__main__":
    try:
        if sys.platform == 'win32':
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Exit")
