#!/usr/bin/env python3
"""Turn the userscript's JSON into a readable list: Game (year) [system].

Year and platforms come from IGDB, the database Backloggd itself uses. Standard library only.
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from platforms import best_platform, short_name

ROOT = Path(__file__).resolve().parent
# The importer uses the same IGDB credentials, so its .env works too.
ENV_FILES = (ROOT / ".env", ROOT.parent / "backloggd-importer" / ".env")
DOWNLOADS = Path.home() / "Downloads"
TOKEN_URL = "https://id.twitch.tv/oauth2/token"
GAMES_URL = "https://api.igdb.com/v4/games"
FIELDS = "fields name,slug,first_release_date,platforms.name;"
BATCH_SIZE = 200  # IGDB returns at most 500 rows per request
BATCH_DELAY = 0.3  # IGDB allows 4 requests per second

Query = Callable[[str], list[dict[str, Any]]]


@dataclass(frozen=True)
class Game:
    name: str
    slug: str
    year: int | None = None
    platforms: tuple[str, ...] = ()

    @property
    def system(self) -> str | None:
        best = best_platform(self.platforms)
        return None if best is None else short_name(best)

    def __str__(self) -> str:
        year = f" ({self.year})" if self.year else ""
        system = f" [{self.system}]" if self.system else ""
        return f"{self.name}{year}{system}"


def read_credentials(files: tuple[Path, ...]) -> tuple[str, str]:
    """IGDB client ID and secret from the environment, else from the first file having both."""
    sources: list[dict[str, str]] = [dict(os.environ)]
    for file in files:
        if file.is_file():
            pairs = (
                line.split("=", 1)
                for line in file.read_text().splitlines()
                if "=" in line and not line.lstrip().startswith("#")
            )
            sources.append({k.strip(): v.strip().strip("\"'") for k, v in pairs})
    for source in sources:
        client_id = source.get("IGDB_CLIENT_ID")
        secret = source.get("IGDB_CLIENT_SECRET")
        if client_id and secret:
            return client_id, secret
    sys.exit("No IGDB credentials found. Copy .env.example to .env and fill it in.")


def igdb(client_id: str, secret: str) -> Query:
    """A function that runs IGDB queries on the games endpoint."""

    def post(url: str, body: bytes, headers: dict[str, str]) -> Any:
        headers = {"User-Agent": "backloggd-exporter", **headers}
        request = urllib.request.Request(url, data=body, headers=headers)
        with urllib.request.urlopen(request, timeout=30) as reply:
            return json.load(reply)

    # Credentials go in the body, not the URL: URLs end up in logs.
    form = {
        "client_id": client_id,
        "client_secret": secret,
        "grant_type": "client_credentials",
    }
    token = post(TOKEN_URL, urllib.parse.urlencode(form).encode(), {})["access_token"]
    headers = {"Client-ID": client_id, "Authorization": f"Bearer {token}"}
    return lambda query: post(GAMES_URL, query.encode(), headers)


def look_up(entries: list[dict[str, Any]], query: Query) -> tuple[list[Game], list[str]]:
    """Add year and platforms. Returns all games, plus the names IGDB did not know.

    Matched by slug; IGDB sometimes renames one, so the rest are tried by ID, which only counts
    if the name agrees.
    """

    def fetch(field: str, values: list[str]) -> list[dict[str, Any]]:
        rows: list[dict[str, Any]] = []
        for start in range(0, len(values), BATCH_SIZE):
            if start:
                time.sleep(BATCH_DELAY)
            batch = ",".join(values[start : start + BATCH_SIZE])
            rows += query(f"{FIELDS} where {field} = ({batch}); limit 500;")
        return rows

    slugs = [json.dumps(e["slug"]) for e in entries if e["slug"]]
    by_slug = {row["slug"]: row for row in fetch("slug", slugs)}
    left = [str(int(e["id"])) for e in entries if e["slug"] not in by_slug]
    by_id = {row["id"]: row for row in fetch("id", left)}

    games: list[Game] = []
    unknown: list[str] = []
    for entry in entries:
        name = entry["name"] or entry["slug"]
        row = by_slug.get(entry["slug"])
        if row is None:
            row = by_id.get(int(entry["id"]))
            if row is None or row["name"].casefold() != name.casefold():
                unknown.append(name)
                games.append(Game(name, entry["slug"]))
                continue
        released = row.get("first_release_date")
        games.append(
            Game(
                name=name,
                slug=entry["slug"],
                year=None if released is None else datetime.fromtimestamp(released, UTC).year,
                platforms=tuple(p["name"] for p in row.get("platforms", [])),
            )
        )
    return games, unknown


def write_exports(games: list[Game], stem: Path) -> list[Path]:
    """Write `<stem>.txt` and `<stem>.csv`, sorted by name."""
    games = sorted(games, key=lambda g: (g.name.casefold(), g.year or 9999))
    stem.parent.mkdir(parents=True, exist_ok=True)
    text, table = stem.with_name(stem.name + ".txt"), stem.with_name(stem.name + ".csv")
    text.write_text("".join(f"{g}\n" for g in games), encoding="utf-8")
    with table.open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["name", "year", "system", "all_platforms", "url"])
        for g in games:
            url = f"https://backloggd.com/games/{g.slug}/"
            writer.writerow([g.name, g.year or "", g.system or "", "; ".join(g.platforms), url])
    return [text, table]


def newest_download() -> Path:
    files = list(DOWNLOADS.glob("backloggd-backlog-*.json"))
    if not files:
        sys.exit(f"No backloggd-backlog-*.json in {DOWNLOADS}. Export it with the userscript first.")
    return max(files, key=lambda f: f.stat().st_mtime)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("json", nargs="?", type=Path, help="default: the newest one in Downloads")
    parser.add_argument("-o", "--output", type=Path, default=ROOT / "exports", help="output folder")
    args = parser.parse_args()

    source = args.json or newest_download()
    data = json.loads(source.read_text(encoding="utf-8"))
    if data.get("format") != 1 or data.get("kind") != "backlog":
        sys.exit(f"{source} is not a backlog export from the userscript.")
    entries = data["games"]
    print(f"Read {len(entries)} games from {source}")
    if data["total"] is not None and len(entries) < data["total"]:
        print(f"Warning: Backloggd says there are {data['total']}, so some are missing.")

    try:
        games, unknown = look_up(entries, igdb(*read_credentials(ENV_FILES)))
    except urllib.error.URLError as error:
        sys.exit(f"IGDB lookup failed: {error}")
    for path in write_exports(games, args.output / source.stem):
        print(f"Wrote {path}")
    if unknown:
        print(f"{len(unknown)} not found on IGDB, listed by name only: {', '.join(unknown)}")


if __name__ == "__main__":
    main()
