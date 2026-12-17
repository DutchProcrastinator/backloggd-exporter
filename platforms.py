"""Which platform to show when a game is on several: the user's own ranking, best first.

Copied from backloggd-importer (`backend/platforms.py`); keep the ranking in step with it.
"""
from __future__ import annotations

from collections.abc import Iterable

# IGDB platform names, best first. Each row is one tier; the order inside a row is the tie-break.
RANKING: tuple[tuple[str, ...], ...] = (
    # PC (Windows first, then the rest of the PC family)
    ("PC (Microsoft Windows)", "Linux", "Mac", "DOS"),
    ("Amiga", "Atari ST/STE", "Commodore C64/128/MAX"),
    # Home consoles, newest generation first
    ("PlayStation 5", "Nintendo Switch 2", "Xbox Series X|S"),
    ("PlayStation 4", "Nintendo Switch", "Wii U", "Xbox One"),
    ("PlayStation 3", "Wii", "Xbox 360"),
    ("PlayStation 2", "Nintendo GameCube", "Dreamcast", "Xbox"),
    ("PlayStation", "Nintendo 64", "Sega Saturn"),
    (
        "Super Nintendo Entertainment System",
        "Sega Mega Drive/Genesis",
        "Neo Geo AES",
        "Neo Geo MVS",
        "TurboGrafx-16/PC Engine",
    ),
    ("Nintendo Entertainment System", "Sega Master System/Mark III", "Atari 7800"),
    # Handhelds, newest first
    ("PlayStation Vita",),
    ("New Nintendo 3DS", "Nintendo 3DS"),
    ("PlayStation Portable", "Nintendo DSi", "Nintendo DS"),
    ("Game Boy Advance",),
    ("Game Boy Color", "Game Boy", "Sega Game Gear", "Atari Lynx"),
)

# Position 0 is the best platform.
_ORDER = {
    name.lower(): rank for rank, name in enumerate(n for tier in RANKING for n in tier)
}


def rank(platform: str) -> int:
    """How good a platform is (lower is better); an unknown platform ranks after every known one."""
    return _ORDER.get(platform.strip().lower(), len(_ORDER))


def best_platform(platforms: Iterable[str]) -> str | None:
    """The best of the platforms (the first one on a tie), or None if there are none."""
    return min(platforms, key=rank, default=None)


SHORT_NAMES = {
    "PC (Microsoft Windows)": "PC",
    "Commodore C64/128/MAX": "C64",
    "Xbox Series X|S": "Xbox Series",
    "Nintendo Switch": "Switch",
    "Nintendo Switch 2": "Switch 2",
    "PlayStation 5": "PS5",
    "PlayStation 4": "PS4",
    "PlayStation 3": "PS3",
    "PlayStation 2": "PS2",
    "PlayStation": "PS1",
    "PlayStation Vita": "PS Vita",
    "PlayStation Portable": "PSP",
    "Nintendo GameCube": "GameCube",
    "Nintendo 64": "N64",
    "Sega Saturn": "Saturn",
    "Super Nintendo Entertainment System": "SNES",
    "Nintendo Entertainment System": "NES",
    "Sega Mega Drive/Genesis": "Mega Drive",
    "Sega Master System/Mark III": "Master System",
    "TurboGrafx-16/PC Engine": "PC Engine",
    "New Nintendo 3DS": "New 3DS",
    "Nintendo 3DS": "3DS",
    "Nintendo DSi": "DSi",
    "Nintendo DS": "DS",
    "Game Boy Advance": "GBA",
    "Game Boy Color": "GBC",
}


def short_name(platform: str) -> str:
    """A compact label ("PC", "PS5"); a platform without one keeps its IGDB name."""
    return SHORT_NAMES.get(platform, platform)
