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
BACKLOG = "button[data-kind=backlog]"
PLAYED = "button[data-kind=played]"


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
        page.click(BACKLOG)
    data = json.loads(Path(download.value.path()).read_text())
    assert [g["id"] for g in data["games"]] == list(range(1, count + 1))
    assert data["games"][0] == {
        "id": 1,
        "name": "Game 1",
        "slug": "game-1",
        "rating": None,
        "status": None,
    }
    assert (data["user"], data["total"]) == ("someone", stated)
    assert download.value.suggested_filename.startswith("backloggd-backlog-someone-")
    assert len(page.requested) == 1 + pages
    assert all("/u/someone/backlog/?page=" in url for url in page.requested[1:])


# The rating and status markup differs between versions of the site.
CARD = (
    '<div class="card game-cover" game_id="{n}" {attrs}><img class="card-img" alt="G">{inner}</div>'
)
RATED = [
    (
        CARD.format(n=1, attrs='data-rating="9" data-status-title="Completed"', inner=""),
        9,
        "Completed",
    ),
    (
        CARD.format(n=2, attrs="", inner='<i data-rating="7" data-status-title="Nonsense"></i>'),
        7,
        None,
    ),
    (
        '<div class="rating-hover">'
        + CARD.format(n=3, attrs="", inner="")
        + '<div class="stars-top" style="width: 50%"></div><p data-status-title="Shelved"></p></div>',
        5,
        "Shelved",
    ),
    (CARD.format(n=4, attrs='data-rating="0"', inner=""), None, None),
    (CARD.format(n=5, attrs="", inner=""), None, None),
]


def test_exports_played_games_with_rating_and_status(browser) -> None:
    page = open_page(browser, "/u/someone/played/")
    cards = "".join(html for html, _, _ in RATED)
    page.unroute("**/*")
    seen: list[str] = []

    def serve(route) -> None:
        seen.append(route.request.url)
        route.fulfill(
            content_type="text/html",
            body=f'<p class="subtitle-text">5 games</p><div id="user_games">{cards}</div>',
        )

    page.route("**/*", serve)
    with page.expect_download() as download:
        page.click(PLAYED)
    data = json.loads(Path(download.value.path()).read_text())
    assert [(g["rating"], g["status"]) for g in data["games"]] == [(r, s) for _, r, s in RATED]
    assert data["kind"] == "played"
    assert download.value.suggested_filename.startswith("backloggd-played-someone-")
    assert seen == ["https://backloggd.com/u/someone/played/?page=1"]


def test_stops_at_the_bot_check_without_saving(browser) -> None:
    page = open_page(browser, "/u/someone/backlog/", 94, 94, check_from=2)
    messages: list[str] = []
    page.on("dialog", lambda d: (messages.append(d.message), d.accept()))
    page.on("download", lambda _: pytest.fail("saved an incomplete export"))
    page.click(BACKLOG)
    page.wait_for_function("!document.querySelector('button[data-kind=backlog]').disabled")
    assert "Reload this page" in messages[0]


def test_buttons_only_on_game_list_pages(browser) -> None:
    for path, shown in [
        ("/u/someone/backlog/", 2),
        ("/u/someone/played/", 2),
        ("/u/someone/games/", 2),
        ("/u/someone/games/added/type:played/", 2),
        ("/u/someone/", 0),
        ("/games/backlog/", 0),
    ]:
        assert open_page(browser, path).locator("#tm-backloggd-export button").count() == shown
