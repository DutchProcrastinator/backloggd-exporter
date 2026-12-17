from __future__ import annotations

import csv
import os
from pathlib import Path

import export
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


def test_ratings_show_as_stars_and_can_be_left_out(tmp_path: Path) -> None:
    entries = [
        {"id": 1, "name": "Doom", "slug": "doom", "rating": 9, "status": "Completed"},
        {"id": 2, "name": "Renamed", "slug": "renamed--1", "rating": 8, "status": None},
        {"id": 3, "name": "Something Else", "slug": "something-else", "rating": None},
    ]
    games, _ = look_up(entries, fake_query)
    text, table = write_exports(games, tmp_path / "with")
    assert text.read_text(encoding="utf-8").splitlines() == [
        "Doom (1993) [DOS] ★4.5",
        "Renamed (2020) ★4",
        "Something Else",
    ]
    doom = next(csv.DictReader(table.open(encoding="utf-8")))
    assert (doom["rating"], doom["status"]) == ("4.5", "Completed")

    text, table = write_exports(games, tmp_path / "without", ratings=False)
    assert "★" not in text.read_text(encoding="utf-8")
    doom = next(csv.DictReader(table.open(encoding="utf-8")))
    assert "rating" not in doom
    assert (doom["status"], doom["url"]) == ("Completed", "https://backloggd.com/games/doom/")


def test_takes_the_newest_download_of_each_kind(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(export, "DOWNLOADS", tmp_path)
    for age, name in enumerate(["backlog-me-2", "backlog-me-1", "played-me-1"]):
        file = tmp_path / f"backloggd-{name}.json"
        file.touch()
        os.utime(file, (1000 - age, 1000 - age))
    names = [f.name for f in export.newest_downloads()]
    assert names == ["backloggd-backlog-me-2.json", "backloggd-played-me-1.json"]
