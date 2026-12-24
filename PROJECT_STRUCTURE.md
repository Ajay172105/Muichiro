# MuichiroXMusic Project Structure

The runtime entrypoints remain at the repository root (`bot.py` for Telegram bot initialization and `webhook.py` for the Render/FastAPI webhook service), keeping existing deployment commands (`Dockerfile`, `render.yaml`) fully compatible.

## Directory Layout

- `bot.py` — Slim entrypoint that builds the `Application`, registers all handlers, and configures the command menu (`post_init`).
- `webhook.py` — FastAPI webhook service, health endpoints, and monitoring dashboard routes.
- `core/` — Centralized configuration (`config.py`), shared API clients (`clients.py`), database access (`database.py`), SQLite backup, emergency journal, and monitoring.
- `handlers/` — Modular Telegram handlers split from the former monolithic `bot.py`:
  - `start_menu.py` — `/start`, `/help`, and data-driven inline menu callback router.
  - `menu_pages.py` — Declarative inline-menu pages and button definitions.
  - `moderation.py` — `/ban`, `/mute`, `/unmute`, `/unban`, `/admins`, `/promote`, `/demote`.
  - `utilities.py` — `/id`, `/userid`, `/weather`, and sticker replies.
  - `tagall.py` — `/tagall`, `/stoptag`, and chat locking state.
  - `translate.py` — `/tr` translation handler and supported language map.
  - `solver.py` — `/solve` AI solver and math-text cleanup helper.
  - `ai_chat.py` — AI chat handler, `/personality`, `/mood`, and `/creset`.
  - `admin.py` — Owner-only `/sendall`, `/users`, and `/groups`.
  - `tracking.py` — Member join/leave tracking, bot group registration, and activity counters.
  - `awards.py` — `/awards` group activity leaderboard.
  - `mystery.py` — `/mystery`, `/guess`, and `/reveal` guessing game.
- `prompts/` — AI prompt templates, blocked-word filter, and personality/mood instructions (`ai_prompts.py`).
- `music/` — Music search/download, metadata, player state, voice chat, UI, and artwork.
- `games/` — Standalone Telegram game implementations (Chess, Connect 4, RPS, TTT, Uno, and bot variants).
- `features/` — Demon Slayer hunt feature and engine.
- `event_handlers/` — Welcome and group event handlers.
- `dashboard/` — Owner HQ admin dashboard implementation.
- `docs/` — Operational notes, monitoring setup, recovery notes, and model notes.
- `assets/` — Images and media used by bot features (paths unchanged).

## Imports

All modules use canonical package imports (`core.database`, `core.monitoring`, `games.chess_game`, `features.demonslayer_hunt`, `event_handlers.welcome`, `dashboard.owner_hq`, etc.). Legacy root-level compatibility shims have been removed to keep the repository root clean.

## Run

Run commands from the repository root so relative `assets/` paths continue to resolve. Continue using the existing `Dockerfile`, `render.yaml`, and `requirements.txt`.

## Notes

- Keep secrets in environment variables; do not commit `.env` files.
- Known pre-existing bug preserved in `bot.py`: `CommandHandler("time", time)` references the stdlib `time` module instead of a Telegram handler coroutine.
