"""Split the person into the five card parts: head, two arms and two legs.

Every pixel of the person mask goes to the body part whose skeleton is nearest
(a weighted Voronoi split over bone segments). The torso is its own region so
that chest pixels never end up on an arm card. Each part is then rotated
upright (shoulder or hip at the top) and cropped to a transparent PNG.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from . import landmarks as L
from .pose import PoseResult

PART_NAMES = ("head", "left_arm", "right_arm", "left_leg", "right_leg")

# Labels in the part map. 0 is background, TORSO is cut away.
BACKGROUND, TORSO = 0, 6
LABELS = {name: i + 1 for i, name in enumerate(PART_NAMES)}

# Work at this size for the split; the result is scaled back to the photo.
WORK_SIZE = 768
# Parts with joints less visible than this are reported as missing.
MIN_VISIBILITY = 0.5
# Padding around each crop, as a share of the crop's longer side.
CROP_PADDING = 0.06
# Largest head tilt we correct, in degrees.
MAX_HEAD_TILT = 35.0


class PartMissing(Exception):
    """A part that is out of frame or hidden, with a message for the user."""


@dataclass
class Cutout:
    name: str
    image: Image.Image  # RGBA, transparent outside the part
    angle: float  # degrees the part was rotated to stand upright


def _mid(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    return (a + b) / 2


def _segment_distance(px: np.ndarray, py: np.ndarray, a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Distance from every pixel to the segment a-b."""
    ab = b - a
    length2 = float(ab @ ab)
    if length2 < 1e-6:
        return np.hypot(px - a[0], py - a[1])
    t = ((px - a[0]) * ab[0] + (py - a[1]) * ab[1]) / length2
    t = np.clip(t, 0.0, 1.0)
    return np.hypot(px - (a[0] + t * ab[0]), py - (a[1] + t * ab[1]))


def _part_segments(p: np.ndarray) -> dict[str, list[tuple[np.ndarray, np.ndarray]]]:
    """Bone segments for each part, from landmark points p (33 x 2)."""
    ear_mid = _mid(p[L.LEFT_EAR], p[L.RIGHT_EAR])
    mouth_mid = _mid(p[9], p[10])
    up = ear_mid - mouth_mid  # roughly "up" along the face
    head_top = ear_mid + up * 2.0

    def hand(side: str) -> np.ndarray:
        if side == "left":
            return _mid(p[L.LEFT_INDEX], p[L.LEFT_PINKY])
        return _mid(p[L.RIGHT_INDEX], p[L.RIGHT_PINKY])

    return {
        "head": [(mouth_mid, head_top), (p[L.LEFT_EAR], p[L.RIGHT_EAR])],
        "left_arm": [
            (p[L.LEFT_SHOULDER], p[L.LEFT_ELBOW]),
            (p[L.LEFT_ELBOW], p[L.LEFT_WRIST]),
            (p[L.LEFT_WRIST], hand("left")),
            (p[L.LEFT_WRIST], p[L.LEFT_THUMB]),
        ],
        "right_arm": [
            (p[L.RIGHT_SHOULDER], p[L.RIGHT_ELBOW]),
            (p[L.RIGHT_ELBOW], p[L.RIGHT_WRIST]),
            (p[L.RIGHT_WRIST], hand("right")),
            (p[L.RIGHT_WRIST], p[L.RIGHT_THUMB]),
        ],
        "left_leg": [
            (p[L.LEFT_HIP], p[L.LEFT_KNEE]),
            (p[L.LEFT_KNEE], p[L.LEFT_ANKLE]),
            (p[L.LEFT_ANKLE], p[L.LEFT_HEEL]),
            (p[L.LEFT_HEEL], p[L.LEFT_FOOT]),
            (p[L.LEFT_ANKLE], p[L.LEFT_FOOT]),
        ],
        "right_leg": [
            (p[L.RIGHT_HIP], p[L.RIGHT_KNEE]),
            (p[L.RIGHT_KNEE], p[L.RIGHT_ANKLE]),
            (p[L.RIGHT_ANKLE], p[L.RIGHT_HEEL]),
            (p[L.RIGHT_HEEL], p[L.RIGHT_FOOT]),
            (p[L.RIGHT_ANKLE], p[L.RIGHT_FOOT]),
        ],
    }


def _torso_polygon(p: np.ndarray) -> list[np.ndarray]:
    """Shoulders and hips, pulled in a little so arms and legs keep their joints."""
    corners = [p[L.LEFT_SHOULDER], p[L.RIGHT_SHOULDER], p[L.RIGHT_HIP], p[L.LEFT_HIP]]
    centre = np.mean(corners, axis=0)
    return [centre + (c - centre) * 0.8 for c in corners]


def part_map(pose: PoseResult) -> np.ndarray:
    """Label every person pixel with its part (see LABELS), at the photo's size."""
    height, width = pose.mask.shape
    scale = min(1.0, WORK_SIZE / max(width, height))
    w, h = max(1, round(width * scale)), max(1, round(height * scale))
    p = pose.landmarks[:, :2] * scale

    py, px = np.mgrid[0:h, 0:w].astype(np.float32)
    shoulder_width = float(np.linalg.norm(p[L.LEFT_SHOULDER] - p[L.RIGHT_SHOULDER]))
    ear_width = float(np.linalg.norm(p[L.LEFT_EAR] - p[L.RIGHT_EAR]))

    scores = []
    # Torso: zero inside the (inset) polygon, distance to its edges outside.
    poly = _torso_polygon(p)
    inside = Image.new("L", (w, h), 0)
    ImageDraw.Draw(inside).polygon([tuple(c) for c in poly], fill=1)
    torso = np.min(
        [_segment_distance(px, py, poly[i], poly[(i + 1) % 4]) for i in range(4)], axis=0
    )
    torso[np.asarray(inside, dtype=bool)] = 0.0
    scores.append(torso)

    # Limbs and head: distance to their bones, the head counted as a fat capsule.
    radius = {"head": max(ear_width * 0.6, shoulder_width * 0.15)}
    segments = _part_segments(p)
    for name in PART_NAMES:
        d = np.min([_segment_distance(px, py, a, b) for a, b in segments[name]], axis=0)
        scores.append(d - radius.get(name, 0.0))

    order = np.array([TORSO] + [LABELS[n] for n in PART_NAMES], dtype=np.uint8)
    labels_small = order[np.argmin(np.stack(scores), axis=0)]
    labels = np.asarray(
        Image.fromarray(labels_small).resize((width, height), Image.Resampling.NEAREST)
    )
    return np.where(pose.mask >= 128, labels, BACKGROUND).astype(np.uint8)


def _visible(pose: PoseResult, name: str) -> bool:
    if name == "head":
        key = (L.NOSE, L.LEFT_EAR, L.RIGHT_EAR)
        return max(pose.visibility(i) for i in key) >= MIN_VISIBILITY
    joints = L.PARTS[name][:3]  # shoulder/elbow/wrist or hip/knee/ankle
    return min(pose.visibility(i) for i in joints) >= MIN_VISIBILITY


def _upright_angle(pose: PoseResult, name: str) -> float:
    """Degrees to rotate (counter-clockwise, PIL convention) so the part stands upright."""
    if name == "head":
        # Level the eyes: the person's right ear sits on the left of the picture.
        # Which ear is on which side flips when the person faces away, so fold the
        # angle into -90..90, and cap it: heads are never tilted very far.
        (rx, ry), (lx, ly) = pose.point(L.RIGHT_EAR), pose.point(L.LEFT_EAR)
        angle = math.degrees(math.atan2(ly - ry, lx - rx))
        if angle > 90:
            angle -= 180
        elif angle < -90:
            angle += 180
        return max(-MAX_HEAD_TILT, min(MAX_HEAD_TILT, angle))
    top, bottom = {
        "left_arm": (L.LEFT_SHOULDER, L.LEFT_WRIST),
        "right_arm": (L.RIGHT_SHOULDER, L.RIGHT_WRIST),
        "left_leg": (L.LEFT_HIP, L.LEFT_ANKLE),
        "right_leg": (L.RIGHT_HIP, L.RIGHT_ANKLE),
    }[name]
    (x0, y0), (x1, y1) = pose.point(top), pose.point(bottom)
    # The limb's angle from "straight down"; turning it back by that much makes it hang down.
    return -math.degrees(math.atan2(x1 - x0, y1 - y0))


def cut_part(image: Image.Image, labels: np.ndarray, pose: PoseResult, name: str) -> Cutout:
    """Cut one part out of the photo, rotate it upright and crop it."""
    if not _visible(pose, name):
        nice = name.replace("_", " ")
        raise PartMissing(
            f"Can't see the {nice} clearly. Use a full-body photo with arms and legs in view."
        )
    part = labels == LABELS[name]
    if not part.any():
        raise PartMissing(f"The {name.replace('_', ' ')} came out empty.")

    # Soft edge: feather the hard label mask by about 1.5 px.
    alpha = Image.fromarray((part * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5))
    rgba = image.convert("RGB").copy()
    rgba.putalpha(alpha)

    # Crop loosely first so rotating stays cheap on big photos.
    rgba = rgba.crop(rgba.getbbox())
    angle = _upright_angle(pose, name)
    rgba = rgba.rotate(angle, resample=Image.Resampling.BICUBIC, expand=True)
    box = rgba.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    rgba = rgba.crop(box)

    pad = round(max(rgba.size) * CROP_PADDING)
    padded = Image.new("RGBA", (rgba.width + 2 * pad, rgba.height + 2 * pad), (0, 0, 0, 0))
    padded.paste(rgba, (pad, pad))
    return Cutout(name=name, image=padded, angle=angle)


def cut_parts(
    image: Image.Image, pose: PoseResult, mirror: bool = False
) -> tuple[dict[str, Cutout], dict[str, str]]:
    """All five cut-outs, plus a message for each part that couldn't be cut.

    With mirror=True, "left" means the left side of the picture instead of the
    person's own left.
    """
    labels = part_map(pose)
    cutouts: dict[str, Cutout] = {}
    problems: dict[str, str] = {}
    for name in PART_NAMES:
        try:
            cutouts[name] = cut_part(image, labels, pose, name)
        except PartMissing as err:
            problems[name] = str(err)
    if mirror:
        swap = {
            "head": "head",
            "left_arm": "right_arm",
            "right_arm": "left_arm",
            "left_leg": "right_leg",
            "right_leg": "left_leg",
        }
        cutouts = {swap[k]: Cutout(swap[k], v.image, v.angle) for k, v in cutouts.items()}
        problems = {swap[k]: v for k, v in problems.items()}
    return cutouts, problems
