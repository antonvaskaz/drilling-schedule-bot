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

