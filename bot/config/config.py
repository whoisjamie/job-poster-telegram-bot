from os import getenv
from dotenv import load_dotenv

load_dotenv()

# --- Telegram Bot Configuration ---
BOT_TOKEN = getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is not set!")

# --- Target Channel and Admin Configuration ---
# Make sure to handle multiple admins by splitting the string and converting to int
admin_ids_str = getenv("ADMIN_IDS")
ADMIN_IDS = [int(admin_id.strip()) for admin_id in admin_ids_str.split(',')] if admin_ids_str else []

TARGET_CHANNEL_ID = getenv("TARGET_CHANNEL_ID")
if not TARGET_CHANNEL_ID:
    raise ValueError("TARGET_CHANNEL_ID environment variable is not set!")

# The new ID for our private admin channel
PRIVATE_ADMIN_CHANNEL_ID = getenv("PRIVATE_ADMIN_CHANNEL_ID")
if not PRIVATE_ADMIN_CHANNEL_ID:
    raise ValueError("PRIVATE_ADMIN_CHANNEL_ID environment variable is not set!")

# --- Database Configuration ---
DB_HOST = getenv("DB_HOST", "localhost")
DB_PORT = getenv("DB_PORT", "5432")
DB_USER = getenv("DB_USER", "jamie")
DB_PASS = getenv("DB_PASS")
DB_NAME = getenv("DB_NAME")

DB_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
if not DB_PASS:
    raise ValueError("DB_PASS environment variable is not set!")

# --- Payment Provider Configuration ---
PAYMENT_PROVIDER_TOKEN = getenv("PAYMENT_PROVIDER_TOKEN")
# We don't need to raise an error if this is missing for the manual flow.
if not PAYMENT_PROVIDER_TOKEN:
    print("Warning: PAYMENT_PROVIDER_TOKEN is not set. Manual approval flow will be used.")