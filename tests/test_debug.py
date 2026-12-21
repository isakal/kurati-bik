import numpy as np

from kurati_bik.debug import draw_debug, mask_image


def test_overlay_keeps_size_and_dims_background(fake_pose):
    image, pose = fake_pose
    out = draw_debug(image, pose)
    assert out.size == image.size
    pixels = np.asarray(out)
    # Background (outside the mask) is darkened, person area is not.
    assert pixels[5, 5].mean() < 120 * 0.5
    assert pixels[150, 100].mean() >= 100


def test_mask_image(fake_pose):
    _, pose = fake_pose
    mask = mask_image(pose)
    assert mask.mode == "L"
    assert mask.size == (200, 300)
