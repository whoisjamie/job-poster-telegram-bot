from datetime import datetime, timedelta

from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from bot.config import config
from bot.db import requests as rq
from bot.utils.formatters import format_job_post_for_preview

router = Router()

@router.callback_query(F.data.startswith("admin_approve:"))
async def admin_approve_post(callback: CallbackQuery, session: AsyncSession, bot: Bot):
    job_id = int(callback.data.split(":")[1])
    job = await rq.get_job_post(session, job_id)

    if not job or job.status != 'pending_approval':
        await callback.answer("This job post is not awaiting approval or does not exist.", show_alert=True)
        return

    # 1. Update DB: Set status to published and set timestamps
    await rq.update_job_post(session, job.id, {
        'status': 'published',
        'published_at': datetime.utcnow(),
        'expires_at': datetime.utcnow() + timedelta(days=job.duration_days)
    })

    # 2. Format and publish the post to the main channel
    final_post_text = format_job_post_for_preview(job.__dict__)
    published_message = await bot.send_message(
        chat_id=config.TARGET_CHANNEL_ID,
        text=final_post_text,
        parse_mode="HTML"
    )

    # 3. Pin the post if requested
    if job.wants_pin:
        try:
            await bot.pin_chat_message(
                chat_id=config.TARGET_CHANNEL_ID,
                message_id=published_message.message_id
            )
        except Exception as e:
            await bot.send_message(config.PRIVATE_ADMIN_CHANNEL_ID, f"Failed to pin post {job_id}: {e}")

    # 4. Save the public message ID to the database
    await rq.update_job_post(session, job.id, {'channel_message_id': published_message.message_id})

    # 5. Notify the user of successful publication
    post_link = f"https://t.me/{published_message.chat.username}/{published_message.message_id}" if published_message.chat.username else None
    user_notification_text = f"Congratulations! Your job post has been approved and published.\n"
    if post_link:
        user_notification_text += f"\nYou can view it here: {post_link}"

    await bot.send_message(job.user.tg_id, user_notification_text)

    # 6. Update the admin notification message
    await callback.message.edit_text(f"✅ Approved and published post #{job.id} by @{job.user.tg_id}")
    await callback.answer()


@router.callback_query(F.data.startswith("admin_reject:"))
async def admin_reject_post(callback: CallbackQuery, session: AsyncSession, bot: Bot):
    job_id = int(callback.data.split(":")[1])
    job = await rq.get_job_post(session, job_id)

    if not job:
        await callback.answer("Job not found.", show_alert=True)
        return

    # 1. Update DB: Change status to 'rejected'
    await rq.update_job_post(session, job.id, {'status': 'rejected'})

    # 2. Notify the user
    await bot.send_message(
        job.user.tg_id,
        "We're sorry, but we could not confirm your payment for the recent job post. "
        "The post has been rejected. Please contact support if you believe this is an error."
    )

    # 3. Update admin notification message
    await callback.message.edit_text(f"❌ Rejected post #{job.id} by @{job.user.tg_id}")
    await callback.answer()