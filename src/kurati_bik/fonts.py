"""Pick the fonts for each part of the card.

The card template's own fonts (Matrix, Stone Serif, Palatino) are commercial, so
they are not shipped with the tool. If they are installed on this machine, or
KURATI_BIK_FONTS points at a folder that holds them, the cards use them for the
real-card look. Otherwise the bundled open-licensed fonts are used.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from functools import cache
from importlib import resources
from pathlib import Path

from PIL import ImageFont


@dataclass(frozen=True)
class FontChoice:
    path: str
    variation: str | None = None  # named weight for the bundled variable fonts


# For each role: template font files to look for, in order, then the bundled fallback.
ROLES: dict[str, tuple[tuple[str, ...], FontChoice]] = {
    "name": (("Matrix Regular Small Caps.ttf",), FontChoice("Cinzel.ttf", "Bold")),
    "label": (("Matrix Bold Small Caps.ttf",), FontChoice("Cinzel.ttf", "Bold")),
    "type_line": (
        ("StoneSerifStd-Semibold.otf", "StoneSerifStd-Bold.otf", "Matrix Bold Small Caps.ttf"),
        FontChoice("Cinzel.ttf", "Bold"),
    ),
    "effect": (("Matrix Book.ttf",), FontChoice("EBGaramond.ttf", "Medium")),
    "lore": (("palai.ttf",), FontChoice("EBGaramond-Italic.ttf", "Medium Italic")),
    "small": (("StoneSerifStd-Medium.otf", "Stone Serif ITC Medium.ttf"), FontChoice("Cinzel.ttf", "Bold")),
}


def _search_dirs() -> list[Path]:
    dirs = []
    override = os.environ.get("KURATI_BIK_FONTS")
    if override:
        dirs.append(Path(override).expanduser())
    home = Path.home()
    dirs += [
        home / "Library" / "Fonts",
        Path("/Library/Fonts"),
        home / ".local" / "share" / "fonts",
        home / ".fonts",
    ]
    windir = os.environ.get("WINDIR")
    if windir:
        dirs.append(Path(windir) / "Fonts")
        local = os.environ.get("LOCALAPPDATA")
        if local:
            dirs.append(Path(local) / "Microsoft" / "Windows" / "Fonts")
    return dirs


@cache
def _installed() -> dict[str, str]:
    """Lower-case file name -> path, for every font file in the search folders."""
    found: dict[str, str] = {}
    for folder in _search_dirs():
        if not folder.is_dir():
            continue
        for path in folder.rglob("*"):
            if path.suffix.lower() in {".ttf", ".otf"}:
                found.setdefault(path.name.lower(), str(path))
    return found


@cache
def choose(role: str) -> FontChoice:
    wanted, fallback = ROLES[role]
    installed = _installed()
    for name in wanted:
        if name.lower() in installed:
            return FontChoice(installed[name.lower()])
    bundled = resources.files("kurati_bik") / "assets" / "fonts" / fallback.path
    return FontChoice(str(bundled), fallback.variation)


def uses_template_fonts() -> bool:
    return not choose("name").path.endswith("Cinzel.ttf")


@cache
def font(role: str, size: int) -> ImageFont.FreeTypeFont:
    choice = choose(role)
    loaded = ImageFont.truetype(choice.path, size)
    if choice.variation:
        loaded.set_variation_by_name(choice.variation)
    return loaded
