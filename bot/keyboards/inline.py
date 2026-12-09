from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

def get_main_menu_keyboard() -> InlineKeyboardMarkup:
    """Creates and returns the main menu inline keyboard."""
    buttons = [
        [InlineKeyboardButton(text="➕ Post Job Vacancy", callback_data="create_job_post")],
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard

def get_work_format_keyboard() -> InlineKeyboardMarkup:
    """Returns an inline keyboard for selecting the work format."""
    buttons = [
        [
            InlineKeyboardButton(text="🏢 On-site", callback_data="work_format:on-site"),
            InlineKeyboardButton(text="🏠 Remote", callback_data="work_format:remote"),
        ],
        [InlineKeyboardButton(text="Hybrid", callback_data="work_format:hybrid")]
    ]
    keyboard = InlineKeyboardMarkup(inline_keyboard=buttons)
    return keyboard

def get_post_preview_keyboard(job_id: int) -> InlineKeyboardMarkup:
    """Keyboard for the job post preview with Confirm and Edit buttons."""
    buttons = [
        [InlineKeyboardButton(text="✅ Confirm & Proceed to Payment", callback_data=f"confirm_post:{job_id}")],
        [
            InlineKeyboardButton(text="✏️ Edit", callback_data=f"edit_post:{job_id}"),
            InlineKeyboardButton(text="❌ Cancel", callback_data=f"cancel_post:{job_id}")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_pricing_plan_keyboard(job_id: int) -> InlineKeyboardMarkup:
    """Displays the pricing plans to the user."""
    buttons = [
        [InlineKeyboardButton(text="Basic (1 day) - 45,000 UZS", callback_data=f"plan:{job_id}:1:45000")],
        [InlineKeyboardButton(text="Standard (3 days) - 110,000 UZS", callback_data=f"plan:{job_id}:3:110000")],
        [InlineKeyboardButton(text="Premium (7 days) - 240,000 UZS", callback_data=f"plan:{job_id}:7:240000")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_pin_upsell_keyboard(job_id: int) -> InlineKeyboardMarkup:
    """Keyboard to upsell the 'Pin for 24h' feature."""
    buttons = [
        [InlineKeyboardButton(text="Yes, add pin (+50,000 UZS)", callback_data=f"add_pin:{job_id}")],
        [InlineKeyboardButton(text="No, thanks (Continue)", callback_data=f"no_pin:{job_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

# --- NEW KEYBOARDS FOR MANUAL FLOW ---
def get_manual_payment_keyboard(job_id: int) -> InlineKeyboardMarkup:
    """Keyboard for the user to confirm they have paid manually."""
    buttons = [
        [InlineKeyboardButton(text="✅ I Have Paid", callback_data=f"paid:{job_id}")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)

def get_admin_approval_keyboard(job_id: int) -> InlineKeyboardMarkup:
    """Keyboard for admins to approve or reject a payment."""
    buttons = [
        [
            InlineKeyboardButton(text="👍 Approve", callback_data=f"admin_approve:{job_id}"),
            InlineKeyboardButton(text="👎 Reject", callback_data=f"admin_reject:{job_id}")
        ]
    ]
    return InlineKeyboardMarkup(inline_keyboard=buttons)