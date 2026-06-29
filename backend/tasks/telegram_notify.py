"""
tasks/telegram_notify.py
------------------------
Sends the final bot reply to a Telegram chat.

Setup:
  1. Create a bot via @BotFather → copy the token
  2. Send any message to your bot, then visit:
       https://api.telegram.org/bot<TOKEN>/getUpdates
     to find your chat_id
  3. Set env vars:
       TELEGRAM_TOKEN=<your_bot_token>
       TELEGRAM_CHAT_ID=<your_chat_id>
"""
import os, requests
from nodes.base import Context

TELEGRAM_TOKEN   = os.getenv("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "")
API_URL = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"


def run(ctx: Context) -> Context:
    """Send the bot reply to Telegram. Skips silently if token is not configured."""
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID:
        print("  [telegram] Skipped – TELEGRAM_TOKEN or TELEGRAM_CHAT_ID not set.")
        ctx["telegram_sent"] = False
        return ctx

    user_msg = ctx.get("user_message", "")
    reply    = ctx.get("reply", "")
    source   = ctx.get("reply_source", "unknown")

    text = (
        f"*New customer message*\n"
        f"━━━━━━━━━━━━━━━━━━━━\n"
        f"*User:* {user_msg}\n\n"
        f"*Bot ({source}):* {reply}"
    )

    try:
        resp = requests.post(API_URL, json={
            "chat_id": TELEGRAM_CHAT_ID,
            "text": text,
            "parse_mode": "Markdown",
        }, timeout=10)
        resp.raise_for_status()
        ctx["telegram_sent"] = True
        print("  [telegram] Message sent.")
    except Exception as e:
        ctx["telegram_sent"] = False
        ctx["telegram_error"] = str(e)
        print(f"  [telegram] Failed: {e}")

    return ctx
