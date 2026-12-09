# Job Poster Bot

A Telegram bot for collecting job listings, routing them for administrator approval, and publishing approved posts to a channel. It uses Python, aiogram, and PostgreSQL.

## Local setup

Create a Python virtual environment and run `pip install -r requirements.txt`. Copy `.env.example` to `.env` and configure a development bot token, PostgreSQL database, administrator IDs, and target channel. Set `PRIVATE_ADMIN_CHANNEL_ID` for the review channel.

Run `python scripts/create_tables.py` only against a fresh development database. The script drops existing tables before recreating them. Then start the bot with `python main.py`.

Use test channels for approval and publishing. Keep bot credentials, payment credentials, and database passwords outside Git.
