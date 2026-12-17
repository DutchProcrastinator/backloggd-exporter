from __future__ import annotations

import csv
from pathlib import Path

from export import Game, look_up, write_exports

ROWS = [
    {
        "id": 1,
        "name": "Doom",
        "slug": "doom",
        "first_release_date": 755568000,
        "platforms": [{"name": "Super Nintendo Entertainment System"}, {"name": "DOS"}],
    },
    {"id": 2, "name": "Renamed", "slug": "renamed--1", "first_release_date": 1577836800},
    {"id": 3, "name": "Something Else", "slug": "something-else"},
]


def fake_query(query: str) -> list[dict]:
    if "where slug" in query:
        return [r for r in ROWS if f'"{r["slug"]}"' in query]
    ids = query.split("id = (")[1].split(")")[0].split(",")
    return [r for r in ROWS if str(r["id"]) in ids]


def test_look_up_by_slug_then_by_id_if_the_name_agrees() -> None:
    entries = [
        {"id": 1, "name": "Doom", "slug": "doom"},
        {"id": 2, "name": "Renamed", "slug": "old-slug"},
        {"id": 3, "name": "Not That One", "slug": "not-that-one"},
    ]
    games, unknown = look_up(entries, fake_query)
    assert [str(g) for g in games] == ["Doom (1993) [DOS]", "Renamed (2020)", "Not That One"]
    assert unknown == ["Not That One"]


def test_write_exports_sorts_and_keeps_all_platforms(tmp_path: Path) -> None:
    games = [
        Game("zelda", "zelda", 1986, ("Nintendo Entertainment System",)),
        Game("Ōkami", "okami", 2006, ("Wii", "PlayStation 5")),
        Game("Abe", "abe"),
    ]
    text, table = write_exports(games, tmp_path / "out" / "a.b")
    assert text.read_text(encoding="utf-8").splitlines() == [
        "Abe",
        "zelda (1986) [NES]",
        "Ōkami (2006) [PS5]",
    ]
    rows = list(csv.DictReader(table.open(encoding="utf-8")))
    assert rows[2]["all_platforms"] == "Wii; PlayStation 5"
