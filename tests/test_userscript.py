"""Runs the userscript in Chromium against a fake Backloggd; the real site is never contacted."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

sync_api = pytest.importorskip("playwright.sync_api")

SCRIPT = Path(__file__).parent.parent / "backloggd-exporter.user.js"
PER_PAGE = 40


def card(n: int) -> str:
    return (
        f'<div class="card game-cover" game_id="{n}"><a class="cover-link" href="/games/game-{n}/"></a>'
        f'<img class="card-img" alt="Game {n}"><div class="game-text-centered"> Game {n} </div></div>'
    )


def listing(page: int, count: int, stated: int | None) -> str:
    last = max(1, -(-count // PER_PAGE))
    start = (min(page, last) - 1) * PER_PAGE  # past the end the site repeats the last page
    cards = "".join(card(n) for n in range(start + 1, min(start + PER_PAGE, count) + 1))
    subtitle = "" if stated is None else f'<p class="subtitle-text">Showing {stated:,} games</p>'
    placeholder = '<turbo-frame><div class="card game-cover empty-card"></div></turbo-frame>'
    return f'<body>{subtitle}<div id="user_games">{cards}</div>{placeholder}</body>'


@pytest.fixture(scope="module")
def browser() -> Iterator[sync_api.Browser]:
    with sync_api.sync_playwright() as p:
        chromium = p.chromium.launch()
        yield chromium
        chromium.close()


def open_page(browser, path: str, count: int = 0, stated: int | None = None, check_from: int = 999):
    page = browser.new_page()
    page.requested = []

    def serve(route) -> None:
        number = int(parse_qs(urlparse(route.request.url).query).get("page", ["1"])[0])
        page.requested.append(route.request.url)
        html = listing(number, count, stated)
        if number >= check_from:
            html = '<script id="anubis_challenge" type="application/json">{}</script>'
        route.fulfill(content_type="text/html", body=html)

    page.route("**/*", serve)
    page.goto(f"https://backloggd.com{path}")
    page.add_script_tag(content=SCRIPT.read_text().replace("DELAY_MS = 1500", "DELAY_MS = 1"))
    return page


@pytest.mark.parametrize(("count", "stated", "pages"), [(94, 94, 3), (94, None, 4), (1, 1, 1)])
def test_exports_every_page(browser, count: int, stated: int | None, pages: int) -> None:
    page = open_page(browser, "/u/someone/backlog/", count, stated)
    with page.expect_download() as download:
        page.click("#tm-backloggd-export")
    data = json.loads(Path(download.value.path()).read_text())
    assert [g["id"] for g in data["games"]] == list(range(1, count + 1))
    assert data["games"][0] == {"id": 1, "name": "Game 1", "slug": "game-1"}
    assert (data["user"], data["total"]) == ("someone", stated)
    assert download.value.suggested_filename.startswith("backloggd-backlog-someone-")
    assert len(page.requested) == 1 + pages


def test_stops_at_the_bot_check_without_saving(browser) -> None:
    page = open_page(browser, "/u/someone/backlog/", 94, 94, check_from=2)
    messages: list[str] = []
    page.on("dialog", lambda d: (messages.append(d.message), d.accept()))
    page.on("download", lambda _: pytest.fail("saved an incomplete export"))
    page.click("#tm-backloggd-export")
    page.wait_for_function("!document.querySelector('#tm-backloggd-export').disabled")
    assert "Reload this page" in messages[0]


def test_button_only_on_backlog_pages(browser) -> None:
    for path, shown in [
        ("/u/someone/games/added/type:backlog/", 1),
        ("/u/someone/", 0),
        ("/u/someone/games/added/type:played/", 0),
    ]:
        assert open_page(browser, path).locator("#tm-backloggd-export").count() == shown
