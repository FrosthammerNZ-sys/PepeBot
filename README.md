# PepeBot
Discord bot for Pepe Boys.

## Features
- `/hey` — sends your prompt to an LLM and returns the response.
- `/move` — moves all non-bot members from one voice channel to another.
- `/long` — checks how long a member has been in the server.

## Setup
1. Create a Discord application and bot in the Discord Developer Portal.
2. Enable the **Server Members Intent** in bot settings.
3. Invite the bot to your server with permissions for:
   - `Send Messages`
   - `Use Application Commands`
   - `Move Members` (for `/move`)
4. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Copy `.env.example` to `.env` and set values:
   - `DISCORD_TOKEN` (required)
   - `OPENAI_API_KEY` (required for `/hey`)
   - `OPENAI_MODEL` (optional, default: `gpt-4o-mini`)

## Run
```bash
export $(cat .env | xargs)
python bot.py
```

On startup, the bot syncs slash commands globally.
