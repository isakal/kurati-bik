import numpy as np
import pytest
from PIL import Image, ImageDraw

from kurati_bik import landmarks as L
from kurati_bik.parts import LABELS, PART_NAMES, TORSO, cut_parts, part_map
from kurati_bik.pose import PoseResult


def stick_figure(arms_out: bool = False) -> tuple[Image.Image, PoseResult]:
    """A 400 x 600 figure facing the camera: its left side is on the picture's right."""
    pts = np.zeros((33, 2), dtype=np.float32)
    # Face (person's left = larger x).
    pts[L.NOSE] = (200, 80)
    for i in range(1, 7):
        pts[i] = (200 + (10 if i <= 3 else -10), 70)
    pts[L.LEFT_EAR], pts[L.RIGHT_EAR] = (225, 75), (175, 75)
    pts[9], pts[10] = (210, 100), (190, 100)
    pts[L.LEFT_SHOULDER], pts[L.RIGHT_SHOULDER] = (250, 150), (150, 150)
    pts[L.LEFT_HIP], pts[L.RIGHT_HIP] = (235, 330), (165, 330)
    if arms_out:
        pts[L.LEFT_ELBOW], pts[L.LEFT_WRIST] = (320, 150), (390, 150)
        pts[L.RIGHT_ELBOW], pts[L.RIGHT_WRIST] = (80, 150), (10, 150)
    else:
        pts[L.LEFT_ELBOW], pts[L.LEFT_WRIST] = (285, 240), (300, 320)
        pts[L.RIGHT_ELBOW], pts[L.RIGHT_WRIST] = (115, 240), (100, 320)
    for side, wrist in (("LEFT", L.LEFT_WRIST), ("RIGHT", L.RIGHT_WRIST)):
        for name in ("PINKY", "INDEX", "THUMB"):
            pts[getattr(L, f"{side}_{name}")] = pts[wrist] + (0, 15)
    pts[L.LEFT_KNEE], pts[L.LEFT_ANKLE] = (240, 450), (240, 560)
    pts[L.RIGHT_KNEE], pts[L.RIGHT_ANKLE] = (160, 450), (160, 560)
    for side, ankle in (("LEFT", L.LEFT_ANKLE), ("RIGHT", L.RIGHT_ANKLE)):
        pts[getattr(L, f"{side}_HEEL")] = pts[ankle] + (0, 10)
        pts[getattr(L, f"{side}_FOOT")] = pts[ankle] + (15, 15)

    mask = Image.new("L", (400, 600), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse([170, 40, 230, 115], fill=255)
    draw.polygon([tuple(pts[i]) for i in (11, 12, 24, 23)], fill=255)
    for bones in L.BONES.values():
        for a, b in bones:
            draw.line([tuple(pts[a]), tuple(pts[b])], fill=255, width=24)
    landmarks = np.zeros((33, 4), dtype=np.float32)
    landmarks[:, :2] = pts
    landmarks[:, 3] = 1.0
    image = Image.new("RGB", (400, 600), (90, 140, 200))
    return image, PoseResult(landmarks=landmarks, mask=np.asarray(mask))


def label_at(labels, x, y):
    return int(labels[y, x])


def test_part_map_assigns_each_region():
    _, pose = stick_figure()
    labels = part_map(pose)
    assert labels.shape == (600, 400)
    assert label_at(labels, 200, 75) == LABELS["head"]
    assert label_at(labels, 200, 240) == TORSO
    assert label_at(labels, 295, 290) == LABELS["left_arm"]  # picture's right
    assert label_at(labels, 105, 290) == LABELS["right_arm"]
    assert label_at(labels, 240, 520) == LABELS["left_leg"]
    assert label_at(labels, 160, 520) == LABELS["right_leg"]
    assert label_at(labels, 5, 5) == 0  # background


def test_cut_parts_gives_five_transparent_pngs():
    image, pose = stick_figure()
    cutouts, problems = cut_parts(image, pose)
    assert problems == {}
    assert list(cutouts) == list(PART_NAMES)
    for cut in cutouts.values():
        assert cut.image.mode == "RGBA"
        alpha = np.asarray(cut.image.getchannel("A"))
        assert alpha.max() == 255 and alpha[0, 0] == 0  # padded, transparent corner


def test_outstretched_arms_are_turned_to_hang_down():
    image, pose = stick_figure(arms_out=True)
    cutouts, _ = cut_parts(image, pose)
    for name in ("left_arm", "right_arm"):
        cut = cutouts[name]
        assert abs(abs(cut.angle) - 90) < 1
        assert cut.image.height > cut.image.width * 2  # now tall and thin


def test_left_arm_comes_from_the_pictures_right():
    image, pose = stick_figure()
    # Paint the picture's right half red so we can tell which arm we got.
    pixels = np.asarray(image).copy()
    pixels[:, 200:] = (255, 0, 0)
    cutouts, _ = cut_parts(Image.fromarray(pixels), pose)
    left = np.asarray(cutouts["left_arm"].image)
    opaque = left[left[..., 3] == 255]
    assert opaque[:, 0].mean() > 200  # red


def test_mirror_swaps_sides():
    image, pose = stick_figure()
    pixels = np.asarray(image).copy()
    pixels[:, 200:] = (255, 0, 0)
    cutouts, _ = cut_parts(Image.fromarray(pixels), pose, mirror=True)
    left = np.asarray(cutouts["left_arm"].image)
    opaque = left[left[..., 3] == 255]
    assert opaque[:, 0].mean() < 150  # not red: the picture's left side


def test_hidden_legs_are_reported_not_cut():
    image, pose = stick_figure()
    for i in L.PARTS["left_leg"] + L.PARTS["right_leg"]:
        pose.landmarks[i, 3] = 0.1
    cutouts, problems = cut_parts(image, pose)
    assert set(cutouts) == {"head", "left_arm", "right_arm"}
    assert set(problems) == {"left_leg", "right_leg"}
    assert "full-body photo" in problems["left_leg"]


@pytest.mark.parametrize("tilt", [10, -10])
def test_head_is_levelled(tilt):
    image, pose = stick_figure()
    # Drop one ear to tilt the head.
    pose.landmarks[L.LEFT_EAR, 1] += tilt * 2.5
    cutouts, _ = cut_parts(image, pose)
    assert 0 < abs(cutouts["head"].angle) <= 35
