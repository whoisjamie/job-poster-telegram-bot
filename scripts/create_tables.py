import sys
import os
import asyncio

project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

# Now the import should work without errors
from bot.db.database import async_engine
from bot.db.models import Base

async def create_all_tables():
    """A coroutine to create all tables defined in models.py."""
    print("Starting table creation...")
    async with async_engine.begin() as conn:
        # The 'run_sync' method is used to run synchronous DDL operations
        print("Dropping all existing tables...")
        await conn.run_sync(Base.metadata.drop_all)  # Use this to drop tables for a fresh start (careful!)
        print("Creating new tables...")
        await conn.run_sync(Base.metadata.create_all)
    print("Tables created successfully.")
    await async_engine.dispose() # Properly close the engine connection
    print("Database engine disposed.")


if __name__ == "__main__":
    # Ensure you have your .env file configured before running this
    try:
        asyncio.run(create_all_tables())
    except Exception as e:
        print(f"An error occurred: {e}")