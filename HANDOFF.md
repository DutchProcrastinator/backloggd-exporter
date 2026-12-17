# HANDOFF.md

## Completed
- Userscript 0.2.2: added `@icon` (Backloggd favicon via Google's favicon service). File: `backloggd-exporter.user.js`.
- Userscript 0.2.1: the export buttons now also show on `/u/<user>/played/`, and Export played reads `/u/<user>/played/?page=N` (it used to read `/games/added/type:played/`, which was never confirmed on the real site).
- Files: `backloggd-exporter.user.js`, `tests/test_userscript.py`, `AGENTS.md`, `README.md`, `TASKS.md`, `DECISIONS.md`.
- Earlier: backlog and played export, `export.py` with IGDB lookup, `--no-rating`. Real backlog exported, 6543 of 6543 games.

## Current State
- Working tree clean, everything pushed to `origin/main`. 10 tests pass (not rerun for the `@icon` header change; `node --check` passes), ruff clean.
- The played export has only run against a fake Backloggd. Whether `/played/` pages with `?page=N` work, and the rating and status markup, are unverified on the real site.
- Old games with re-releases show the newer console (The Ignition Factor, 1994, is `[Switch]`), because the ranking in `platforms.py` puts newer consoles first.

## Next Step
- The user updates to userscript 0.2.1, opens `/u/<user>/played/`, clicks Export played, then runs `python3 export.py`. Check the count, ratings and statuses.
- If it finds no games, or ratings or statuses are missing, get a saved copy of the page and fix `parsePage` / `ratingOf` / `statusOf` in `backloggd-exporter.user.js` (tests in `tests/test_userscript.py`).
- After that: the journal export (see `TASKS.md`).
