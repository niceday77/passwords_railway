Deploy on Railway

1. In Telegram, open @BotFather, send /newbot and copy the token.
2. Put both files in a private GitHub repo.
3. In Railway, choose New Project → Deploy from GitHub repo and pick that repo.
4. In the service's Variables tab, add BOT_TOKEN with your token, then deploy.
5. If it doesn't start by itself, set Settings → Start Command to python main.py.

When the logs show Bot started, send your bot /password.

Commands

• /password or /password 24: letters, numbers and symbols
• /simple 16: letters and numbers only
• /pin 6: numeric PIN
