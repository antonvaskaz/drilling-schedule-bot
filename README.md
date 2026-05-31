# Drilling Schedule Bot

Telegram bot for Sasha's drilling schedule.

Stack:

- Python 3.11
- aiogram 3
- supabase-py
- OpenAI Whisper
- Anthropic Claude
- Railway webhook deploy

Database contract is shared with the web app and documented in the root `PROJECT.md`.

## Local Run

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
python -m bot.main
```

If `WEBHOOK_BASE_URL` is empty, the bot starts in polling mode for local checks. On Railway,
set `WEBHOOK_BASE_URL` to the public service URL and the app will register a webhook on startup.

## Required Secrets

- `BOT_TOKEN`
- `SUPABASE_URL`
- `SUPABASE_SERVICE_ROLE_KEY`
- `SUPABASE_ANON_KEY`
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`

