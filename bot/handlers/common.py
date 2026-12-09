from aiogram import Router
from aiogram.types import Message
from aiogram.filters import CommandStart
from sqlalchemy.ext.asyncio import AsyncSession

# Import our custom functions and keyboards
import bot.db
from bot.keyboards import inline

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
    """
    Handler for the /start command.
    Checks if user exists, registers if not, and shows the main menu.
    """
    # The 'session' argument is automatically passed by our DbSessionMiddleware
    user = await bot.db.requests.get_or_create_user(
        session,
        tg_id=message.from_user.id,
        full_name=message.from_user.full_name,
        language_code=message.from_user.language_code
    )

    # Prepare a welcome message
    welcome_text = (
        f"Assalomu alaykum, <b>{user.full_name}</b>!\n\n"
        "Men ish e'lonlarini joylashga yordam beruvchi botman.\n\n"
        "Boshlash uchun quyidagi tugmani bosing:"
    )

    # Get the main menu keyboard
    keyboard = inline.get_main_menu_keyboard()

    # Send the message with the keyboard
    await message.answer(welcome_text, reply_markup=keyboard)