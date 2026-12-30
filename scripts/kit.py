"""Shared drawing helpers for the profile graphics. Standard library only.

GitHub shows SVG files as images, so they cannot load fonts. Text is therefore
drawn from the glyph outlines in glyphs.json and looks the same on every device.
"""

import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
GLYPHS = json.loads((ROOT / "scripts" / "glyphs.json").read_text(encoding="utf-8"))

DEEP = "#080C10"
BACKGROUND = "#0D1117"
SURFACE = "#161B22"
BORDER = "#30363D"
EMERALD = "#00C896"
BRIGHT = "#34D399"
DARK_EMERALD = "#065F46"
GOLD = "#D4AF37"
TEXT = "#E6EDF3"
MUTED = "#8B949E"


def width(text: str, size: float, font: str = "regular", tracking: float = 0) -> float:
    """Return the drawn width of a text run in pixels."""
    advance = sum(GLYPHS[font][char][0] for char in text) * size / 1000
    return advance + tracking * max(len(text) - 1, 0)


def wrap(text: str, size: float, limit: float, font: str = "regular") -> list[str]:
    """Break text into lines that fit within limit pixels."""
    lines = [""]
    for word in text.split():
        candidate = f"{lines[-1]} {word}".strip()
        if width(candidate, size, font) <= limit:
            lines[-1] = candidate
        else:
            lines.append(word)
    return lines


class Canvas:
    """Collect SVG elements and define each used glyph once."""

    def __init__(self, w: int, h: int, title: str, description: str = "") -> None:
        self.w, self.h = w, h
        self.title, self.description = title, description
        self.body: list[str] = []
        self.defs: dict[str, str] = {}
        self.style = ""

    def add(self, *elements: str) -> None:
        self.body.extend(elements)

    def text(
        self,
        x: float,
        y: float,
        text: str,
        size: float,
        fill: str = TEXT,
        font: str = "regular",
        tracking: float = 0,
    ) -> float:
        """Draw text with its baseline at y and return the x position after it."""
        cursor, uses = 0.0, []
        for char in text:
            advance, path = GLYPHS[font][char]
            if path:
                key = f"{font[0]}{ord(char):x}"
                self.defs[key] = f'<path id="{key}" d="{path}"/>'
                uses.append(f'<use href="#{key}" x="{cursor:.0f}"/>')
            cursor += advance + tracking * 1000 / size
        self.add(
            f'<g fill="{fill}" transform="translate({x:g} {y:g}) scale({size / 1000:g})">'
            f"{''.join(uses)}</g>"
        )
        return x + width(text, size, font, tracking)

    def panel(self, fill: str = BACKGROUND, radius: int = 12) -> None:
        self.add(
            f'<rect x=".5" y=".5" width="{self.w - 1}" height="{self.h - 1}" '
            f'rx="{radius}" fill="{fill}" stroke="{BORDER}"/>'
        )

    def render(self) -> str:
        style = f"<style>{self.style}</style>" if self.style else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" '
            f'viewBox="0 0 {self.w} {self.h}" fill="none" role="img" aria-labelledby="t d">\n'
            f'<title id="t">{escape(self.title)}</title>\n'
            f'<desc id="d">{escape(self.description or self.title)}</desc>\n'
            f"{style}<defs>{''.join(self.defs.values())}</defs>\n" + "\n".join(self.body) + "\n</svg>\n"
        )

    def save(self, name: str) -> bool:
        """Write the file only when its content changed."""
        path, content = ASSETS / name, self.render()
        if path.exists() and path.read_text(encoding="utf-8") == content:
            return False
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")
        return True
