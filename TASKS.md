# TASKS.md — Project State & Continuity Tracker

## Current Focus
First real backlog export.

## Immediate Next Steps
1. [ ] Run the userscript on the real backlog page and check the count against Backloggd (markup not yet verified live).
2. [ ] Run `export.py` on the result and check the list.

## Later
- [ ] Export lists (`/u/<user>/lists/`), keeping order and notes.
- [ ] Export played games with ratings: `/u/<user>/games/added/type:played/?page=N`, same cards as the backlog. `data-rating` on the card is 1-10 (halve it for stars); `data-status-title` or `play_type` gives Completed, Shelved, Abandoned and so on. Same for `type:playing` and `type:wishlist`.
- [ ] Export the journal: `GET /log/edit/<game_id>` (JSON, needs the user's login, undocumented), one request per game. `playthroughs.*.play_dates[]` has `range_start_date`, `range_end_date`, `hours`, `minutes`, `note`; each playthrough also has platform ID, start and finish dates, rating and review. Fallback: scrape `.journal_entry` on `/u/<user>/journal/` (day, game and time only; paging unknown).
- [ ] Use the platform logged on Backloggd when there is one.

## Active Bugs / Blockers
- None.

## Recently Completed
- [2026-12-17] Userscript and `export.py` for the backlog; 7 tests passing, IGDB lookup checked live with sample games.
- [2026-12-17] Initialized project scaffold and repository.
