"""Optional photo filters for the art: none, duotone or comic."""

from __future__ import annotations

from PIL import Image, ImageFilter, ImageOps

STYLES = ("none", "duotone", "comic")
# Edge strength (0-255) that becomes an ink line in the comic style.
COMIC_EDGE_THRESHOLD = 10
# Long side, in pixels, that cut-outs are enlarged to before filtering.
WORK_SIZE = 600


def apply_style(cutout: Image.Image, style: str) -> Image.Image:
    """Return the RGBA cut-out with the filter applied; transparency is kept.

    Small cut-outs come back enlarged (long side WORK_SIZE); the card scales them to fit anyway.
    """
    if style == "none":
        return cutout
    if style not in STYLES:
        raise ValueError(f"Unknown style {style!r}; pick one of {', '.join(STYLES)}")
    # Filter at roughly the size the art is printed, so small cut-outs don't go blocky.
    long_side = max(cutout.size)
    if long_side < WORK_SIZE:
        scale = WORK_SIZE / long_side
        size = (round(cutout.width * scale), round(cutout.height * scale))
        cutout = cutout.resize(size, Image.Resampling.LANCZOS)
    alpha = cutout.getchannel("A")
    rgb = cutout.convert("RGB")
    if style == "duotone":
        grey = ImageOps.autocontrast(ImageOps.grayscale(rgb), cutoff=1)
        out = ImageOps.colorize(grey, black=(40, 12, 70), white=(255, 214, 120), mid=(190, 70, 90))
    else:  # comic: flat colours with dark ink outlines
        flat = ImageOps.posterize(rgb.filter(ImageFilter.MedianFilter(5)), 3)
        # Edges of a blurred copy, so skin texture and noise don't turn into ink.
        soft = ImageOps.grayscale(rgb).filter(ImageFilter.GaussianBlur(2))
        edges = soft.filter(ImageFilter.FIND_EDGES)
        ink = edges.point(lambda v: 0 if v > COMIC_EDGE_THRESHOLD else 255)
        out = Image.composite(flat, Image.new("RGB", rgb.size, (15, 10, 20)), ink)
    out = out.convert("RGBA")
    out.putalpha(alpha)
    return out
