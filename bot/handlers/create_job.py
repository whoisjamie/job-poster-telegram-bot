# bot/handlers/create_job.py

from aiogram import Router, F, Bot
from aiogram.types import Message, CallbackQuery, ReplyKeyboardRemove
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from sqlalchemy.ext.asyncio import AsyncSession

# Import our custom modules
from bot.states.job_states import CreateJob
from bot.keyboards import reply, inline
from bot.db import requests as rq
from bot.utils.formatters import format_job_post_for_preview
from bot.config import config

router = Router()

# --- FSM Cancellation ---
@router.message(Command("cancel"))
@router.message(F.text == "❌ Cancel")
async def cancel_handler(message: Message, state: FSMContext) -> None:
    current_state = await state.get_state()
    if current_state is None:
        return
    await state.clear()
    await message.answer("Action cancelled.", reply_markup=ReplyKeyboardRemove())

# --- Starting the FSM ---
@router.callback_query(F.data == "create_job_post")
async def start_create_job(callback: CallbackQuery, state: FSMContext, session: AsyncSession):
    user_id = callback.from_user.id
    new_job = await rq.create_empty_job_post(session, user_id)
    await state.update_data(job_id=new_job.id)
    await callback.message.answer(
        "Let's create a new job post. First, what is the job title?",
        reply_markup=reply.get_cancel_keyboard()
    )
    await state.set_state(CreateJob.title)
    await callback.answer()

# --- FSM Steps ---
@router.message(CreateJob.title)
async def process_title(message: Message, state: FSMContext):
    if not (5 < len(message.text) <= 100):
        await message.answer("Please enter a title between 5 and 100 characters.")
        return
    await state.update_data(title=message.text)
    await message.answer("Great! Now, what is the company name?")
    await state.set_state(CreateJob.company)

@router.message(CreateJob.company)
async def process_company(message: Message, state: FSMContext):
    await state.update_data(company=message.text)
    await message.answer("Got it. Where is the job located? (e.g., Namangan, Uzbekistan)")
    await state.set_state(CreateJob.location)

@router.message(CreateJob.location)
async def process_location(message: Message, state: FSMContext):
    await state.update_data(location=message.text)
    await message.answer("What is the work format?", reply_markup=inline.get_work_format_keyboard())
    await state.set_state(CreateJob.work_format)

@router.callback_query(CreateJob.work_format, F.data.startswith("work_format:"))
async def process_work_format(callback: CallbackQuery, state: FSMContext):
    work_format = callback.data.split(":")[1]
    is_remote = work_format in ['remote', 'hybrid']
    await state.update_data(work_format=work_format, is_remote=is_remote)
    await callback.message.edit_text(f"Work format set to: {work_format.capitalize()}")
    await callback.message.answer("Please provide a detailed job description.")
    await state.set_state(CreateJob.description)
    await callback.answer()

@router.message(CreateJob.description)
async def process_description(message: Message, state: FSMContext):
    await state.update_data(description=message.text)
    await message.answer("Almost done! How should candidates apply? (e.g., @username, phone, or email)")
    await state.set_state(CreateJob.contact)

@router.message(CreateJob.contact)
async def process_contact(message: Message, state: FSMContext, session: AsyncSession):
    await state.update_data(contact=message.text)
    fsm_data = await state.get_data()
    await rq.update_job_post(session, job_id=fsm_data['job_id'], data=fsm_data)
    await state.clear()
    preview_text = format_job_post_for_preview(fsm_data)
    await message.answer("Excellent! Here is a preview of your job post.", reply_markup=ReplyKeyboardRemove())
    await message.answer(preview_text, reply_markup=inline.get_post_preview_keyboard(fsm_data['job_id']))

# --- Handling Preview and Pricing ---
@router.callback_query(F.data.startswith("confirm_post:"))
async def confirm_post(callback: CallbackQuery):
    job_id = int(callback.data.split(":")[1])
    await callback.message.edit_text("Please select a pricing plan:", reply_markup=inline.get_pricing_plan_keyboard(job_id))
    await callback.answer()

@router.callback_query(F.data.startswith("plan:"))
async def select_plan(callback: CallbackQuery, session: AsyncSession):
    _, job_id, duration_days, price = callback.data.split(":")
    job_id = int(job_id)
    update_data = {'duration_days': int(duration_days), 'price_total': int(price)}
    await rq.update_job_post(session, job_id=job_id, data=update_data)
    await callback.message.edit_text("Pin this post for 24h for an extra 50,000 UZS?", reply_markup=inline.get_pin_upsell_keyboard(job_id))
    await callback.answer()

# --- REVISED: Manual Payment Instructions with Unique Memo and corrected filter ---
@router.callback_query(F.data.startswith("add_pin:") | F.data.startswith("no_pin:"))
async def process_pin_choice(callback: CallbackQuery, session: AsyncSession):
    choice, job_id_str = callback.data.split(":")
    job_id = int(job_id_str)
    job = await rq.get_job_post(session, job_id)

    # Check if job exists, if not, something went wrong.
    if not job:
        await callback.answer("Sorry, an error occurred. Please start over.", show_alert=True)
        return

    total_price = job.price_total
    wants_pin = (choice == 'add_pin')
    if wants_pin:
        total_price += 50000

    payment_memo = f"JB-{job.id}"
    update_data = {
        'wants_pin': wants_pin,
        'price_total': total_price,
        'status': 'pending_approval',
        'payment_memo': payment_memo
    }
    await rq.update_job_post(session, job_id=job_id, data=update_data)

    instruction_text = (
        f"<b>The total price is: {total_price:,} UZS.</b>\n\n"
        "To publish your post, please transfer the amount to:\n"
        "<code>8600 1234 5678 9012</code>\n" # <-- CHANGE THIS
        "Receiver: A. Jamshidbek\n\n"        # <-- CHANGE THIS
        "<b>⚠️ CRITICAL ⚠️</b>\n"
        "In the 'comment' or 'purpose of payment' field, you <b>MUST</b> enter this code:\n\n"
        f"➡️ <code>{payment_memo}</code> ⬅️\n\n"
        "<i>This links the payment to your post. Payments without this code may be delayed or ignored.</i>\n\n"
        "After completing the transfer, please press the button below."
    )

    await callback.message.edit_text(instruction_text, reply_markup=inline.get_manual_payment_keyboard(job_id))
    await callback.answer()

# --- User confirms they have paid ---
@router.callback_query(F.data.startswith("paid:"))
async def user_confirmed_payment(callback: CallbackQuery, session: AsyncSession, bot: Bot):
    job_id = int(callback.data.split(":")[1])
    job = await rq.get_job_post_with_user(session, job_id)

    if not job:
        await callback.answer("Error: Job post not found.", show_alert=True)
        return

    await callback.message.edit_text("Thank you! We are verifying your payment. Your post will be published shortly once confirmed.")

    # Safer way to create the user_info string
    username = f"@{callback.from_user.username}" if callback.from_user.username else "N/A"
    user_info = f"User: {job.user.full_name} ({username}, ID: {job.user.tg_id})"

    price_info = f"Price: {job.price_total:,} UZS. Pin requested: {'Yes' if job.wants_pin else 'No'}"
    admin_message = (
        f"<b>New Payment Confirmation</b>\n\n"
        f"<b>Payment Code: <code>{job.payment_memo}</code></b>\n\n"
        f"{user_info}\n{price_info}\n\n"
        f"--- Preview ---\n{format_job_post_for_preview(job.__dict__)}"
    )

    await bot.send_message(
        chat_id=config.PRIVATE_ADMIN_CHANNEL_ID,
        text=admin_message,
        reply_markup=inline.get_admin_approval_keyboard(job_id)
    )

    await callback.answer()

# --- Placeholder for Edit/Cancel from preview ---
@router.callback_query(F.data.startswith("edit_post:") | F.data.startswith("cancel_post:"))
async def cancel_or_edit_post(callback: CallbackQuery, session: AsyncSession):
    action, job_id_str = callback.data.split(":")
    job_id = int(job_id_str)
    if action == "cancel_post":
        await rq.delete_job_post(session, job_id)
        await callback.message.edit_text("Your job post submission has been cancelled and deleted.")
    else:
        await callback.message.edit_text("Edit is not yet implemented. Please send /start to begin again.")
    await callback.answer()