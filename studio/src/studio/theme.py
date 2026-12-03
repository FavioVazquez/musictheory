"""The site's one theme switch (design spec 2026-11-30, design/critique/2026-11-30-spec-theme-switch.md; the kit in
web/theme/ is design's design/critique/theme-switch/ on main dd4aed7, copied byte for byte: never edit it here).

- head(): goes in <head> right after <meta charset> and viewport, before any stylesheet: sets data-theme (and the
  course's data-mode, and color-scheme) from localStorage 'mt-theme', the one key for the whole site, else the OS,
  before the first paint;
- button(lang): the switch for the top bar, the last control, 8 px after the sound control;
- template(lang): the button inside <template id="mt-theme-btn">, for pages whose bar is built by script;
- favicon(assets), favicon_links(prefix): design's favicon (its own spec): the files into a page's assets/, its links;
- css(), js(): mt-theme.css with the page's CSS; mt-theme.js once per page (MTTheme: set, sync, get; the 'mt-theme'
  event on document for canvases that redraw)."""
from __future__ import annotations

from pathlib import Path

KIT = Path(__file__).parent / "web" / "theme"
# the favicon (design's spec design/critique/2026-11-30-spec-favicon.md; files copied byte for byte from main 4bb4a7b)
FAVICON = Path(__file__).parent / "web" / "favicon"
FAVICON_FILES = ("favicon.svg", "favicon-32.png", "apple-touch-icon.png")


def _read(name: str) -> str:
    return (KIT / name).read_text(encoding="utf-8").rstrip("\n")


def head() -> str:
    return _read("head.html")


def button(lang: str = "en") -> str:
    return _read(f"button.{'es' if lang == 'es' else 'en'}.html")


def template(lang: str = "en") -> str:
    return f'<template id="mt-theme-btn">{button(lang)}</template>'


def css() -> str:
    return _read("mt-theme.css")


def js() -> str:
    return _read("mt-theme.js")


def favicon(assets: Path) -> None:
    """Copy the three favicon files into a page tree's assets/ (each system links its own copy)."""
    assets.mkdir(parents=True, exist_ok=True)
    for f in FAVICON_FILES:
        (assets / f).write_bytes((FAVICON / f).read_bytes())


def favicon_links(prefix: str = "assets/") -> str:
    """The spec's three <link>s, right after head(); prefix is the page's path to its assets/."""
    return (f'<link rel="icon" href="{prefix}favicon.svg" type="image/svg+xml">\n'
            f'<link rel="icon" href="{prefix}favicon-32.png" type="image/png" sizes="32x32">\n'
            f'<link rel="apple-touch-icon" href="{prefix}apple-touch-icon.png">')
