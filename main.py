"""Telegram password generator bot (Python standard library only)."""
import html
import json
import logging
import os
import secrets
import string
import sys
import time
import urllib.error
import urllib.request

DEFAULT_LENGTH, MIN_LENGTH, MAX_LENGTH = 16, 8, 64
SYMBOLS = "!@#$%^&*()-_=+[]{};:,.?"
HELP = (
    "🔐 <b>Password generator</b>\n\n"
    "/password - strong password (16 characters)\n"
    "/password 24 - choose a length (8 to 64)\n"
    "/simple 16 - letters and numbers only\n"
    "/pin 6 - numeric PIN (4 to 12 digits)\n\n"
    "Tap a password to copy it, then delete the message."
)


def make_password(length=DEFAULT_LENGTH, symbols=True):
    """Random password with at least one character from every group."""
    groups = [string.ascii_lowercase, string.ascii_uppercase, string.digits]
    if symbols:
        groups.append(SYMBOLS)
    alphabet = "".join(groups)
    while True:
        password = "".join(secrets.choice(alphabet) for _ in range(length))
        if all(any(c in group for c in password) for group in groups):
            return password


def make_pin(length=6):
    return "".join(secrets.choice(string.digits) for _ in range(length))


def parse_length(args, default, low, high):
    if not args:
        return default
    value = int(args[0])  # ValueError on bad input
    if not low <= value <= high:
        raise ValueError
    return value


def build_reply(text):
    parts = text.split()
    if not parts:
        return HELP
    command = parts[0].split("@")[0].lower()  # handles /password@MyBot
    args = parts[1:]
    try:
        if command in ("/password", "/simple"):
            length = parse_length(args, DEFAULT_LENGTH, MIN_LENGTH, MAX_LENGTH)
            result = make_password(length, symbols=command == "/password")
        elif command == "/pin":
            result = make_pin(parse_length(args, 6, 4, 12))
        else:
            return HELP
    except ValueError:
        if command == "/pin":
            return "Use a number from 4 to 12, for example: /pin 6"
        return f"Use a number from {MIN_LENGTH} to {MAX_LENGTH}, for example: {command} 20"
    return f"<code>{html.escape(result)}</code>"


def api(token, method, payload):
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{token}/{method}",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["result"]


def handle(token, update):
    message = update.get("message") or {}
    text = message.get("text")
    if not text:
        return
    chat = message["chat"]
    if chat["type"] != "private":
        if not text.startswith(("/start", "/password", "/simple", "/pin")):
            return
        reply = "For your safety, send me this command in a private chat."
    else:
        reply = build_reply(text)
    api(token, "sendMessage", {"chat_id": chat["id"], "text": reply, "parse_mode": "HTML"})


def main():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    token = os.environ.get("BOT_TOKEN", "").strip()
    if not token:
        sys.exit("BOT_TOKEN is missing. Add it in Railway > your service > Variables.")
    offset = 0
    logging.info("Bot started")
    while True:
        try:
            updates = api(token, "getUpdates", {"offset": offset, "timeout": 50})
        except urllib.error.HTTPError as error:
            if error.code in (401, 404):
                sys.exit("Telegram rejected BOT_TOKEN. Check the value.")
            logging.warning("Telegram error %s, retrying", error.code)
            time.sleep(5)
            continue
        except Exception as error:  # network problems
            logging.warning("Connection problem (%s), retrying", type(error).__name__)
            time.sleep(5)
            continue
        for update in updates:
            offset = update["update_id"] + 1
            try:
                handle(token, update)
            except Exception as error:  # never log message text or passwords
                logging.warning("Could not handle an update (%s)", type(error).__name__)


if __name__ == "__main__":
    main()
