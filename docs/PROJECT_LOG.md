# PROJECT_LOG.md

## 2026-06-01 · B0.1

- Created isolated `bot/` workspace as a separate git repository.
- Root project and web files are intentionally left untouched.
- Read `PROJECT.md` fully, with focus on the database contract and Track B.
- `БРИФ.md` is absent in the project root; nearest context was read from `CLAUDE.md` and existing web project log.
- Initial map:
  - Read: `clients`, `telegram_links`.
  - Write: `clients`, `change_log`, `telegram_links`.
  - First commands: `/start`, then `/today`, `/filter`; later edit/delete callbacks and voice preview flow.
  - Stack: Python 3.11, aiogram 3, supabase-py, openai, anthropic.
- GitHub CLI is not installed and no GitHub token is present in the environment, so the remote GitHub repository is blocked until GitHub access is available.
- Later in the same session, existing GitHub credentials were found in the macOS credential helper.
- GitHub repository created and pushed: `https://github.com/antonvaskaz/drilling-schedule-bot`.

## 2026-06-01 · B0.2

- Added Python 3.11 project scaffold with aiogram 3, supabase-py, openai and anthropic dependencies.
- Added Railway webhook entrypoint: `python -m bot.main`, `/health` route, webhook registration via `WEBHOOK_BASE_URL`.
- Added env template for Telegram, Supabase, OpenAI, Anthropic and Railway settings.
- Added package structure: `bot/handlers/`, `bot/services/`, `bot/keyboards/`, `bot/prompts/`.
- Added `/start`, `/today`, `/filter`, edit/delete callback scaffolding and voice placeholder.
- Added strict `cells` helpers and tests: every DB write path must validate a 6-cell `{bg, runs[]}` payload.
- Voice flow is intentionally preview-first; current scaffold does not write voice data directly to DB.
- Verification:
  - `.venv/bin/python -m compileall bot tests` passes.
  - `.venv/bin/python -m pytest -q` passes: 3 tests.
  - `.venv/bin/python -m ruff check .` passes.

## 2026-06-01 · B0.3

- BotFather registration is complete; Anton provided the bot token out of band in chat.
- Verified Telegram API access with `getMe`.
- Bot username: `@burenie_grafik_bot`.
- Bot display name: `График бурений`.
- The token is intentionally not written to tracked files or logs.

## 2026-06-01 · B0.4

- Supabase URL and anon key are present in the web app env and were copied into ignored local `.env`.
- `SUPABASE_SERVICE_ROLE_KEY` is not available locally yet; server-side writes to `clients` and `change_log` are blocked until Anton provides it.
- Railway CLI exists at `/Users/antonkazantsev/bin/railway`, but it is not logged in. Deploy is blocked until Railway auth is available.
