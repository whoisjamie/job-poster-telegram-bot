from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from bot.config import config

# Create an asynchronous engine to the database
# echo=False disables logging of every SQL query in production
# pool_size and max_overflow can be tuned for performance
async_engine = create_async_engine(
    url=config.DB_URL,
    echo=False,
    pool_size=5,
    max_overflow=10
)

# Create an asynchronous session factory
# This factory will be used to create new sessions for each request
async_session_factory = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False
)