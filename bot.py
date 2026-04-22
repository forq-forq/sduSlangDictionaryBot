import asyncio
import logging
from aiogram import Bot, Dispatcher
from config import BOT_TOKEN
from handlers import get_routers
from database.db_manager import DatabaseManager
from handlers.search import load_cache

async def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(name)s - %(message)s')
    
    if not BOT_TOKEN:
        logging.error("BOT_TOKEN is not set in environment variables.")
        return

    # Initialize Database
    await DatabaseManager.init_db()
    
    # Load search cache
    await load_cache()

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Include routers
    dp.include_routers(*get_routers())

    # Start polling
    logging.info("Starting bot polling...")
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
