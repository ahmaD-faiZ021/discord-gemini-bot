# Discord Gemini Bot

A Python Discord bot for community support. Its `/ask` command sends a question to the Gemini API and posts the reply in Discord. A small keyword-based FAQ adds example server rules, support instructions, or links to the prompt.

## Features

| Feature | How to try it |
| --- | --- |
| AI answers | Use `/ask` with a question such as `What are the server rules?` |
| Discord connection | Run `/ping` or `/serverinfo` |
| Support tickets | Run `/setup_tickets` as a server manager to add the ticket panel |
| Moderation and activity logs | The bot has `/purge` and `/kick` commands, keyword-based moderation, and event logging to a channel named `bot-logs` if present |
| Fun commands | Try `/8ball` or `/roll` |

## Run locally on Windows

1. Open PowerShell in the repository root and install the dependencies.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   Copy-Item .env.example .env
   ```

2. Open `.env` locally. Add your bot token as `DISCORD_TOKEN` and your Google AI Studio key as `GEMINI_API_KEY`. The repository includes only the empty `.env.example` template.
3. Install your Discord application in a test server. In the [Discord Developer Portal](https://discord.com/developers/applications), enable **Message Content Intent** and **Server Members Intent** on the app's **Bot** page. The member and moderation features use those intents. Grant permissions for the features you enable in that server.
4. Start the bot.

   ```powershell
   .\.venv\Scripts\python.exe main.py
   ```

5. After the bot logs in and syncs its commands, try `/ping`, then `/ask` in Discord. `/ping` checks the Discord connection. `/ask` also needs a working Gemini key and access to the model configured in `main.py`.

This version uses the original `google-generativeai` SDK, which emits a deprecation warning on startup.

## Data handling

The `/ask` command sends the submitted question and the selected FAQ text to the Gemini API. If a `bot-logs` channel exists, the optional server logging handlers can post message edits, deletions, and member activity there. Restrict that channel to the server staff who need it.
