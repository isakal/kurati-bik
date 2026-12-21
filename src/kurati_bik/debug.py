"""Debug overlay: the person mask and skeleton drawn over the photo."""

from __future__ import annotations

import numpy as np
from PIL import Image, ImageDraw

from .landmarks import BONES
from .pose import PoseResult

# One colour per part, so a mix-up between left and right is easy to spot.
PART_COLOURS: dict[str, tuple[int, int, int]] = {
    "head": (255, 214, 10),
    "torso": (230, 230, 230),
    "left_arm": (0, 200, 255),
    "right_arm": (255, 70, 160),
    "left_leg": (40, 220, 90),
    "right_leg": (255, 140, 0),
}
MIN_VISIBILITY = 0.3


def draw_debug(image: Image.Image, pose: PoseResult) -> Image.Image:
    """Return a copy of the photo with the mask tinted and the skeleton drawn on top."""
    base = image.convert("RGB")
    width, height = base.size
    scale = max(width, height) / 1000

    # Darken the background so the mask edge is easy to judge.
    dim = Image.new("RGB", base.size, (0, 0, 0))
    mask = Image.fromarray(pose.mask, mode="L").resize(base.size)
    out = Image.blend(dim, base, 0.35)
    out.paste(base, mask=mask)

    draw = ImageDraw.Draw(out)
    line_width = max(2, round(4 * scale))
    radius = max(3, round(6 * scale))
    for part, bones in BONES.items():
        colour = PART_COLOURS[part]
        for a, b in bones:
            if min(pose.visibility(a), pose.visibility(b)) < MIN_VISIBILITY:
                continue
            draw.line([pose.point(a), pose.point(b)], fill=colour, width=line_width)
    for x, y, _z, vis in pose.landmarks:
        if vis < MIN_VISIBILITY:
            continue
        draw.ellipse(
            [x - radius, y - radius, x + radius, y + radius],
            fill=(255, 255, 255),
            outline=(0, 0, 0),
            width=max(1, radius // 3),
        )
    return out


def draw_parts(image: Image.Image, labels: np.ndarray) -> Image.Image:
    """Colour each body part on top of the photo, using the skeleton colours."""
    from .parts import LABELS, TORSO

    colours = np.zeros((256, 3), dtype=np.uint8)
    colours[TORSO] = PART_COLOURS["torso"]
    for name, label in LABELS.items():
        colours[label] = PART_COLOURS[name]
    tint = Image.fromarray(colours[labels])
    alpha = Image.fromarray(np.where(labels > 0, 150, 0).astype(np.uint8))
    out = image.convert("RGB").copy()
    out.paste(tint, mask=alpha)
    return out


def mask_image(pose: PoseResult) -> Image.Image:
    return Image.fromarray(np.asarray(pose.mask, dtype=np.uint8), mode="L")
