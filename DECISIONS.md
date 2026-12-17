# DECISIONS.md — Architecture Decision Log

- [2026-12-17] Games are collected by a userscript in the user's own browser, not by Playwright as in backloggd-importer — Backloggd now serves a bot check (Anubis) to automated clients, and this project does not get around it.
- [2026-12-17] Year and platforms come from IGDB, by slug with the game ID as fallback — the backlog page has neither, and one batched query replaces a page load per game.
- [2026-12-17] `[system]` is the best platform by the user's ranking from backloggd-importer, not a platform logged on Backloggd — reading logs takes one request per game to an internal API, and backlog games usually have no platform set.
- [2026-12-17] A CSV is written next to the text list, with all platforms and the URL — the list is for reading, the CSV for sorting and reuse.
- [2026-12-17] Python standard library only — two HTTP calls do not need a dependency or a venv.
- [2026-12-17] The page markup the userscript relies on was taken from the Toolkittd extension's tests (jolacdev/Toolkittd, September 2026) — the live page could not be inspected.
- [2026-12-17] Ratings are always collected and left out by `export.py --no-rating`, not in the userscript — the choice can change without exporting again.
- [2026-12-17] Played status (Completed, Shelved) goes in the CSV only — the text list keeps the requested format plus the rating.
- [2026-12-17] Backloggd's `game_id` is the IGDB ID (6505 of 6543 backlog games had the same ID and slug on both; the others are gone from IGDB).
- [2026-12-17] The played export reads `/u/<user>/played/` instead of `/games/added/type:played/` — the user uses that page and it mirrors `/backlog/`, which is known to work; the old address was never confirmed on the real site.
