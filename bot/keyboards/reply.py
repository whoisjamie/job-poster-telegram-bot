from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

def get_cancel_keyboard() -> ReplyKeyboardMarkup:
    """
    Returns a reply keyboard with a single "Cancel" button.
    """
    # This creates a keyboard layout with one row containing one button.
    buttons = [
        [
            KeyboardButton(text="❌ Cancel")
        ]
    ]

    # The ReplyKeyboardMarkup displays the buttons on top of the standard text input field.
    # resize_keyboard=True makes the button a more reasonable size.
    keyboard = ReplyKeyboardMarkup(
        keyboard=buttons,
        resize_keyboard=True,
        input_field_placeholder="Please choose an option or type a message..."
    )
    return keyboard