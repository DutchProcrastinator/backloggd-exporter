# HANDOFF.md

## Completed
- Userscript 0.2.0 with Export backlog and Export played buttons; `export.py` writes text and CSV, with `--no-rating`.
- Real backlog exported: 6543 of 6543 games.

## Current State
- 10 tests pass, ruff clean, pushed to `origin/main`.
- The played export has only run against a fake Backloggd; rating and status markup is unverified live.

## Next Step
- The user updates the userscript, clicks Export played, then runs `python3 export.py`. If ratings are missing, get a saved copy of the page and fix `ratingOf` / `statusOf` in `backloggd-exporter.user.js`.
