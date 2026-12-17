# AGENTS.md

backloggd-exporter: exports a Backloggd backlog and played games to text lists, `Game (year) [system] ★rating`, plus CSVs.
Stack: a Tampermonkey userscript (collects games in the user's browser) and a Python 3.11+ script, standard library only (adds year and platform from IGDB).

## Cold start
- Read `HANDOFF.md` (if present), `TASKS.md` and `DECISIONS.md` before exploring or editing.

## Files
- `backloggd-exporter.user.js`: the buttons; reads `/u/<user>/backlog/?page=N` or `/games/added/type:played/?page=N` and downloads JSON.
- `export.py`: JSON -> IGDB lookup -> `exports/*.txt` and `*.csv`; `--no-rating` leaves ratings out.
- `platforms.py`: platform ranking, copied from backloggd-importer, plus short names.

## Standards
- Backloggd serves a bot check (Anubis) and its robots.txt refuses AI crawlers. Never fetch it from a script or agent, and never solve or work around the check. Only the userscript reads it, in the user's browser.
- Keep the pause between page requests.
- Bump `@version` in the userscript on every change to it. Keep `@name` as it is: Tampermonkey treats a new name as a new script.
- Python: type hints, ruff. No runtime dependencies.
- Never commit `.env`, exports or other personal data (the repo is public).
- Keep this file under 60 lines.

## Verification
- Dev tools: `pip install pytest ruff playwright && playwright install chromium` in `.venv` (or use `../backloggd-importer/.venv/bin/python`).
- Tests: `python -m pytest -q` (the userscript runs in Chromium against a fake Backloggd).
- Lint: `ruff check .`

## State sync and Git
- Verify before reporting work done; keep `TASKS.md`, `DECISIONS.md`, `README.md` and `HANDOFF.md` current.
- Log decisions as `[YYYY-MM-DD] Decision — Reason`.
- Small commits after verified changes; always `git push` to `origin` without asking.
