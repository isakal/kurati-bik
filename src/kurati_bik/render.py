"""Draw a finished card: frame, art, name, level, text and stats."""

from __future__ import annotations

import colorsys
import json
import math
from functools import cache
from importlib import resources

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from .texts import CardText

Box = tuple[int, int, int, int]

TEXT_COLOUR = (20, 16, 12)
SET_CODE = "FRND"


@cache
def _template() -> dict:
    path = resources.files("kurati_bik") / "assets" / "frames" / "template.json"
    return json.loads(path.read_text())


@cache
def _frame(kind: str) -> Image.Image:
    name = _template()["frames"][kind]
    path = resources.files("kurati_bik") / "assets" / "frames" / name
    with path.open("rb") as fh:
        return Image.open(fh).convert("RGBA")


def _box(name: str) -> Box:
    return tuple(_template()["boxes"][name])  # type: ignore[return-value]


@cache
def _font(name: str, size: int, weight: str | None = None) -> ImageFont.FreeTypeFont:
    path = resources.files("kurati_bik") / "assets" / "fonts" / f"{name}.ttf"
    font = ImageFont.truetype(str(path), size)
    if weight:
        font.set_variation_by_name(weight)
    return font


FOILS = ("none", "gold", "rainbow")


def _foil_fill(size: tuple[int, int], foil: str) -> Image.Image:
    """A shiny gradient to fill the card name with."""
    width, height = size
    strip = Image.new("RGB", (width, 1))
    px = strip.load()
    for x in range(width):
        t = x / max(1, width - 1)
        if foil == "gold":
            # Gold that brightens and dims across the name, like light on foil.
            shine = 0.5 + 0.5 * math.cos(t * math.pi * 3)
            px[x, 0] = (int(150 + 105 * shine), int(105 + 115 * shine), int(25 + 90 * shine))
        else:
            hue = (t * 1.2) % 1.0
            r, g, b = colorsys.hsv_to_rgb(hue, 0.55, 1.0)
            px[x, 0] = (int(r * 255), int(g * 255), int(b * 255))
    return strip.resize((width, height))


def _fit_line(
    draw: ImageDraw.ImageDraw,
    text: str,
    font: ImageFont.FreeTypeFont,
    width: int,
    foil: str = "none",
) -> Image.Image:
    """Render one line; if it's too wide, squeeze it horizontally like real card names."""
    left, top, right, bottom = draw.textbbox((0, 0), text, font=font)
    size = (right - left + 4, bottom - top + 4)
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).text((2 - left, 2 - top), text, font=font, fill=255)
    if foil == "none":
        line = Image.new("RGBA", size, TEXT_COLOUR + (0,))
        line.putalpha(mask)
    else:
        # Foil letters with a thin dark edge so they stay readable on the frame.
        edge = mask.filter(ImageFilter.MaxFilter(3))
        line = Image.new("RGBA", size, (30, 20, 10, 0))
        line.putalpha(edge)
        shiny = _foil_fill(size, foil).convert("RGBA")
        shiny.putalpha(mask)
        line.alpha_composite(shiny)
    if line.width > width:
        line = line.resize((width, line.height), Image.Resampling.LANCZOS)
    return line


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def _draw_paragraph(card: Image.Image, text: str, box: Box, italic: bool) -> None:
    """Wrap text into the box, shrinking the font until it fits."""
    draw = ImageDraw.Draw(card)
    left, top, right, bottom = box
    width, height = right - left, bottom - top
    name = "EBGaramond-Italic" if italic else "EBGaramond"
    for size in range(30, 11, -1):
        font = _font(name, size, "Medium Italic" if italic else "Medium")
        lines = _wrap(draw, text, font, width)
        line_height = round(size * 1.08)
        if len(lines) * line_height <= height:
            break
    for i, line in enumerate(lines):
        y = top + i * line_height
        if i < len(lines) - 1 and len(lines) > 1:
            _draw_justified(draw, line, font, left, y, width)
        else:
            draw.text((left, y), line, font=font, fill=TEXT_COLOUR)


def _draw_justified(draw, line, font, x, y, width) -> None:
    words = line.split()
    if len(words) == 1:
        draw.text((x, y), line, font=font, fill=TEXT_COLOUR)
        return
    total = sum(draw.textlength(w, font=font) for w in words)
    gap = (width - total) / (len(words) - 1)
    if gap > draw.textlength("    ", font=font):  # too loose: leave it ragged
        draw.text((x, y), line, font=font, fill=TEXT_COLOUR)
        return
    for word in words:
        draw.text((x, y), word, font=font, fill=TEXT_COLOUR)
        x += draw.textlength(word, font=font) + gap


def _art_background(size: tuple[int, int]) -> Image.Image:
    """A dark violet glow behind the cut-out, our own design."""
    w, h = size
    small = Image.new("RGB", (64, 64))
    px = small.load()
    for y in range(64):
        for x in range(64):
            d = math.hypot(x - 32, y - 28) / 45
            t = max(0.0, 1.0 - d)
            px[x, y] = (int(25 + 90 * t), int(10 + 40 * t), int(40 + 120 * t))
    return small.resize((w, h), Image.Resampling.BICUBIC).filter(ImageFilter.GaussianBlur(4))


def _place_art(card: Image.Image, cutout: Image.Image) -> None:
    left, top, right, bottom = _box("art")
    width, height = right - left, bottom - top
    art = _art_background((width, height)).convert("RGBA")
    # Fit the cut-out inside the window with a small margin, centred.
    margin = 0.04
    scale = min(width * (1 - 2 * margin) / cutout.width, height * (1 - 2 * margin) / cutout.height)
    size = (max(1, round(cutout.width * scale)), max(1, round(cutout.height * scale)))
    piece = cutout.resize(size, Image.Resampling.LANCZOS)
    # A soft glow around the figure so it separates from the background.
    glow_alpha = piece.getchannel("A").filter(ImageFilter.GaussianBlur(10))
    glow = Image.new("RGBA", size, (255, 210, 120, 0))
    glow.putalpha(glow_alpha.point(lambda v: int(v * 0.6)))
    offset = ((width - size[0]) // 2, (height - size[1]) // 2)
    art.alpha_composite(glow, offset)
    art.alpha_composite(piece, offset)
    card.alpha_composite(art, (left, top))


def _star(draw: ImageDraw.ImageDraw, cx: float, cy: float, r: float) -> None:
    """Our own level marker: a dark red gem with a gold four-point sparkle."""
    hexagon = [
        (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
        for a in range(30, 390, 60)
    ]
    draw.polygon(hexagon, fill=(150, 20, 25), outline=(240, 200, 90), width=max(2, round(r / 8)))
    s = r * 0.7
    sparkle = []
    for i in range(8):
        a = math.radians(i * 45 - 90)
        rr = s if i % 2 == 0 else s * 0.3
        sparkle.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    draw.polygon(sparkle, fill=(255, 220, 110))


def _draw_level(card: Image.Image, level: int) -> None:
    left, top, right, bottom = _box("level_row")
    draw = ImageDraw.Draw(card)
    size = bottom - top
    step = 54
    for i in range(level):
        cx = right - size / 2 - i * step
        _star(draw, cx, top + size / 2, size / 2 - 1)


def _draw_attribute(card: Image.Image) -> None:
    """Our own attribute badge: a violet orb with a gold ring and a white crescent."""
    left, top, right, bottom = _box("attribute")
    draw = ImageDraw.Draw(card)
    draw.ellipse([left, top, right, bottom], fill=(70, 25, 110), outline=(235, 195, 90), width=5)
    cx, cy = (left + right) / 2, (top + bottom) / 2
    r = (right - left) * 0.28
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(245, 240, 255))
    draw.ellipse([cx - r * 0.55, cy - r * 1.05, cx + r * 1.25, cy + r * 0.75], fill=(70, 25, 110))


def render_card(
    cutout: Image.Image, text: CardText, number: int = 1, foil: str = "none"
) -> Image.Image:
    """Return the finished card as an RGBA image at the template size.

    foil is "none", "gold" or "rainbow" and colours the card name.
    """
    if foil not in FOILS:
        raise ValueError(f"Unknown foil {foil!r}; pick one of {', '.join(FOILS)}")
    card = _frame(text.frame).copy()
    _place_art(card, cutout)
    draw = ImageDraw.Draw(card)

    # Name.
    left, top, right, bottom = _box("name")
    title = _fit_line(draw, text.title, _font("Cinzel", 50, "Bold"), right - left, foil)
    card.alpha_composite(title, (left, top + (bottom - top - title.height) // 2))

    _draw_attribute(card)
    _draw_level(card, text.level)

    # Set code under the art, right aligned.
    left, top, right, bottom = _box("set_id")
    code = f"{SET_CODE}-EN{number:03d}"
    font = _font("Cinzel", 18, "Bold")
    draw.text((right, top), code, font=font, fill=TEXT_COLOUR, anchor="ra")

    # Type line, then the card text under it.
    left, top, right, bottom = _box("type_line")
    type_font = _font("Cinzel", 25, "Bold")
    draw.text((left, top), f"[{text.type_line}]", font=type_font, fill=TEXT_COLOUR)
    text_box = _box("text")
    _draw_paragraph(card, text.body, text_box, italic=text.frame == "normal")

    # Stats with a rule above them.
    left, top, right, bottom = _box("atk_def")
    tl, _, tr, _ = text_box
    draw.line([(tl, top - 6), (tr, top - 6)], fill=TEXT_COLOUR, width=2)
    stats_font = _font("Cinzel", 26, "Bold")
    draw.text(
        (right, top + (bottom - top) // 2),
        f"ATK/{text.atk:>5}  DEF/{text.defence:>5}",
        font=stats_font,
        fill=TEXT_COLOUR,
        anchor="rm",
    )
    return card


# Where each card goes on the sheet, in card-sized cells. The friend faces the
# viewer, so their right arm and leg are on the left of the picture.
SHEET_CELLS: dict[str, tuple[float, float]] = {
    "right_arm": (0, 0),
    "head": (1, 0),
    "left_arm": (2, 0),
    "right_leg": (0.5, 1),
    "left_leg": (1.5, 1),
}


def render_sheet(cards: dict[str, Image.Image], scale: float = 0.5) -> Image.Image:
    """Lay the cards out as the whole figure on one image."""
    card_w, card_h = _template()["size"]
    w, h = round(card_w * scale), round(card_h * scale)
    gap = round(30 * scale)
    width = 3 * w + 4 * gap
    height = 2 * h + 3 * gap
    sheet = _art_background((width, height)).convert("RGBA")
    for part, card in cards.items():
        col, row = SHEET_CELLS[part]
        x = round(gap + col * (w + gap))
        y = round(gap + row * (h + gap))
        small = card.resize((w, h), Image.Resampling.LANCZOS)
        shadow = Image.new("RGBA", (w + 2 * gap, h + 2 * gap), (0, 0, 0, 0))
        ImageDraw.Draw(shadow).rectangle([gap, gap, gap + w, gap + h], fill=(0, 0, 0, 150))
        shadow = shadow.filter(ImageFilter.GaussianBlur(gap / 3))
        sheet.alpha_composite(shadow, (x - gap + 6, y - gap + 8))
        sheet.alpha_composite(small, (x, y))
    return sheet
