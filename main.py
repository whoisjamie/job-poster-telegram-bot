# main.py

import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage

# Import configurations, handlers, and other necessary modules
from bot.config import config
from bot.handlers import common, create_job, admin # Import the new admin handlers
from bot.middlewares.db import DbSessionMiddleware
from bot.db.database import async_session_factory

async def main():
    """The main function which starts the bot."""

    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(name)s - %(message)s")
    logging.info("Starting bot...")

    bot = Bot(token=config.BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)

    dp.update.middleware(DbSessionMiddleware(session_pool=async_session_factory))

    # --- Register Routers ---
    logging.info("Including routers...")
    dp.include_router(common.router)
    dp.include_router(create_job.router)
    dp.include_router(admin.router)

    await bot.delete_webhook(drop_pending_updates=True)

    try:
        logging.info("Starting polling...")
        await dp.start_polling(bot)
    finally:
        await bot.session.close()
        logging.info("Bot polling stopped.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped by user.")