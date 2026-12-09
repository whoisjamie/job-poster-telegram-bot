from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.ext.asyncio import AsyncSession

from .models import User, JobPost

async def get_or_create_user(session: AsyncSession, tg_id: int, full_name: str, language_code: str = 'uz') -> User:
    """Finds a user by their Telegram ID. If not found, creates a new user."""
    statement = select(User).where(User.tg_id == tg_id)
    result = await session.execute(statement)
    user = result.scalar_one_or_none()

    if user:
        return user

    new_user = User(tg_id=tg_id, full_name=full_name, language_code=language_code)
    session.add(new_user)
    await session.commit()
    await session.refresh(new_user)

    return new_user

async def create_empty_job_post(session: AsyncSession, user_tg_id: int) -> JobPost:
    """Creates a new JobPost with status 'draft' linked to a user."""
    user_stmt = select(User.id).where(User.tg_id == user_tg_id)
    user_id_result = await session.execute(user_stmt)
    user_id = user_id_result.scalar_one()

    new_job = JobPost(user_id=user_id, status='draft')
    session.add(new_job)
    await session.commit()
    await session.refresh(new_job)
    return new_job

async def update_job_post(session: AsyncSession, job_id: int, data: dict):
    """Updates an existing job post with new data."""
    job = await get_job_post(session, job_id)
    if job:
        for key, value in data.items():
            if hasattr(job, key):
                setattr(job, key, value)
        await session.commit()

async def get_job_post(session: AsyncSession, job_id: int) -> Optional[JobPost]:
    """Retrieves a single job post by its primary key ID."""
    statement = select(JobPost).where(JobPost.id == job_id)
    result = await session.execute(statement)
    return result.scalar_one_or_none()

async def get_job_post_with_user(session: AsyncSession, job_id: int) -> Optional[JobPost]:
    """
    Retrieves a single job post, eagerly loading the related User object.
    """
    statement = select(JobPost).options(joinedload(JobPost.user)).where(JobPost.id == job_id)
    result = await session.execute(statement)
    return result.scalar_one_or_none()

async def delete_job_post(session: AsyncSession, job_id: int):
    """Deletes a job post by its ID. Used for cancellation."""
    job = await get_job_post(session, job_id)
    if job:
        await session.delete(job)
        await session.commit()