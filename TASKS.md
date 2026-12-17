# TASKS.md — Project State & Continuity Tracker

## Current Focus
First real export of played games.

## Immediate Next Steps
1. [ ] Export played games from the real site and check that ratings and statuses come through (card markup for these is not yet verified live).

## Later
- [ ] Export lists (`/u/<user>/lists/`), keeping order and notes.
- [ ] Export playing and wishlist (`type:playing`, `type:wishlist`; add them to `KINDS` in both files).
- [ ] Export the journal: `GET /log/edit/<game_id>` (JSON, needs the user's login, undocumented), one request per game. `playthroughs.*.play_dates[]` has `range_start_date`, `range_end_date`, `hours`, `minutes`, `note`; each playthrough also has platform ID, start and finish dates, rating and review. Fallback: scrape `.journal_entry` on `/u/<user>/journal/` (day, game and time only; paging unknown).
- [ ] Use the platform logged on Backloggd when there is one.

## Active Bugs / Blockers
- None.

## Recently Completed
- [2026-12-17] Added `@icon` to the userscript (0.2.2).
- [2026-12-17] Buttons also show on `/u/<user>/played/`, and the played export reads that page (0.2.1); not yet run on the real site.
- [2026-12-17] Played games export with ratings and status, and `--no-rating`; 10 tests passing.
- [2026-12-17] First real backlog export: all 6543 games collected, 35 no longer on IGDB (listed by name only).
- [2026-12-17] Userscript and `export.py` for the backlog; 7 tests passing, IGDB lookup checked live with sample games.
- [2026-12-17] Initialized project scaffold and repository.
