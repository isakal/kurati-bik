import numpy as np
import pytest
from PIL import Image

from kurati_bik.styles import STYLES, apply_style


@pytest.fixture
def cutout():
    rng = np.random.default_rng(1)
    pixels = rng.integers(0, 255, (60, 40, 4), dtype=np.uint8)
    pixels[..., 3] = 0
    pixels[10:50, 10:30, 3] = 255
    return Image.fromarray(pixels, "RGBA")


@pytest.mark.parametrize("style", STYLES)
def test_style_keeps_size_and_transparency(cutout, style):
    out = apply_style(cutout, style)
    assert out.mode == "RGBA"
    # Same shape (small cut-outs get enlarged for filtering), still see-through outside.
    assert out.width / out.height == pytest.approx(cutout.width / cutout.height, rel=0.02)
    alpha = np.asarray(out.getchannel("A"))
    assert alpha[0, 0] == 0 and alpha[out.height // 2, out.width // 2] == 255


def test_none_is_unchanged(cutout):
    assert apply_style(cutout, "none") is cutout


def test_duotone_changes_colours(cutout):
    assert not np.array_equal(np.asarray(apply_style(cutout, "duotone")), np.asarray(cutout))


def test_unknown_style(cutout):
    with pytest.raises(ValueError):
        apply_style(cutout, "sepia")
