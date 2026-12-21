import numpy as np
import pytest
from PIL import Image

from kurati_bik.parts import PART_NAMES
from kurati_bik.render import _box, render_card
from kurati_bik.texts import card_text


@pytest.fixture
def cutout() -> Image.Image:
    image = Image.new("RGBA", (100, 300), (0, 0, 0, 0))
    image.paste((0, 200, 0, 255), (20, 20, 80, 280))
    return image


def test_card_size_and_art(cutout):
    card = render_card(cutout, card_text("left_arm", "Marko"))
    assert card.size == (813, 1185)
    left, top, right, bottom = _box("art")
    centre = card.getpixel(((left + right) // 2, (top + bottom) // 2))
    assert centre[:3] == (0, 200, 0)  # the cut-out sits in the middle of the window


def test_head_uses_effect_frame_and_limbs_normal():
    assert card_text("head", "A").frame == "effect"
    for part in PART_NAMES[1:]:
        assert card_text(part, "A").frame == "normal"


def test_frames_differ(cutout):
    head = np.asarray(render_card(cutout, card_text("head", "M")).convert("RGB"))
    arm = np.asarray(render_card(cutout, card_text("left_arm", "M")).convert("RGB"))
    # Sample the frame body beside the art window.
    assert not np.array_equal(head[500, 60], arm[500, 60])


def test_long_names_still_fit(cutout):
    text = card_text("head", "Bartholomew Maximilian von Something-Very-Long " * 2)
    card = render_card(cutout, text)
    assert card.size == (813, 1185)


def test_texts_use_the_name():
    for part in PART_NAMES:
        text = card_text(part, "Ivana")
        assert "Ivana" in text.title
