def format_job_post_for_preview(data: dict) -> str:
    """Formats the collected job data into a nice-looking string for previews."""
    # Using HTML tags for formatting
    post = (
        f"<b>💼 {data.get('title', 'N/A')}</b>\n"
        f"<b>🏢 Company:</b> {data.get('company', 'N/A')}\n"
        f"<b>📍 Location:</b> {data.get('location', 'N/A')}\n"
        f"<b> формат️ Work Format:</b> {data.get('work_format', 'N/A').capitalize()}\n\n"
        f"<b>📝 Description:</b>\n{data.get('description', 'N/A')}\n\n"
        f"<b>📞 Contact:</b> {data.get('contact', 'N/A')}"
    )
    return post