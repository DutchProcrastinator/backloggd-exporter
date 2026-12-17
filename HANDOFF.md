# HANDOFF.md

## Completed
- New project: a userscript (`backloggd-exporter.user.js`, 0.2.1) with Export backlog and Export played buttons, and `export.py`, which adds year and system from IGDB and writes text and CSV.
- `--no-rating` leaves ratings out of both files.
- Real backlog exported: 6543 of 6543 games. 35 are listed by name only because IGDB no longer has them.
- Looked up how to export the journal; details are in `TASKS.md`.

## Current State
- Working tree clean, everything pushed to `origin/main`. 10 tests pass, ruff clean.
- The played export has only run against a fake Backloggd. Rating and status markup is unverified on the real site.
- Old games with re-releases show the newer console (The Ignition Factor, 1994, is `[Switch]`), because the ranking in `platforms.py` puts newer consoles first.

## Next Step
- The user updates to userscript 0.2.1, opens `/u/<user>/played/`, clicks Export played, then runs `python3 export.py`. Check the count, ratings and statuses.
- If ratings or statuses are missing, get a saved copy of the page and fix `ratingOf` / `statusOf` in `backloggd-exporter.user.js` (tests in `tests/test_userscript.py`).
- After that: the journal export (see `TASKS.md`).
