# HANDOFF.md

## Completed
- Userscript that saves a backlog as JSON, and `export.py` that turns it into `Game (year) [system]` text and CSV.

## Current State
- 7 tests pass, ruff clean. IGDB lookup works live.
- The userscript has only run against a fake Backloggd. The real page markup is unverified.

## Next Step
- The user runs the userscript on their backlog page, then `python3 export.py`. If it finds no games, get a saved copy of the page and fix `CARDS` / `parsePage` in `backloggd-exporter.user.js`.
