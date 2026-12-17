# backloggd-exporter

Exports your [Backloggd](https://backloggd.com) backlog to a plain list:

```
Bloodborne (2015) [PS4]
Celeste (2018) [PC]
```

You also get a CSV with the name, year, system, all platforms and the Backloggd link.

Backloggd has no public API and blocks automated visits, so this works in two steps: a userscript collects the games in your own browser, then a Python script adds the year and system from IGDB.

## Setup
1. Install [Tampermonkey](https://www.tampermonkey.net/), then open [backloggd-exporter.user.js](https://raw.githubusercontent.com/DutchProcrastinator/backloggd-exporter/main/backloggd-exporter.user.js) and click Install.
2. Copy `.env.example` to `.env` and fill in your IGDB credentials. You can skip this if [backloggd-importer](https://github.com/DutchProcrastinator/backloggd-importer) is set up in the folder next to this one.

Needs Python 3.11 or newer, with no extra packages.

## Use
1. Open `https://backloggd.com/u/<you>/backlog/` and click **Export backlog** at the bottom right. It reads one page every 1.5 seconds and downloads a JSON file.
2. Run `python3 export.py`. It takes the newest export in `~/Downloads` (or a file you name) and writes a `.txt` and `.csv` to `exports/`.

The system is the best platform the game is available on, not the one you logged: PC first, then consoles from new to old, then handhelds. Change the order in `platforms.py`. Games IGDB does not know are listed by name only.

## Planned
Lists, journal, and played, playing and wishlist games.

## Project docs
`AGENTS.md` (rules for AI agents), `TASKS.md`, `DECISIONS.md`, `HANDOFF.md`.

## License
GPL-3.0-or-later. See `LICENSE`.
