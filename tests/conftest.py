import numpy as np
import pytest
from PIL import Image

from kurati_bik.pose import PoseResult


@pytest.fixture
def fake_pose() -> tuple[Image.Image, PoseResult]:
    """A 200 x 300 grey image with a simple stick figure and a rectangular mask."""
    image = Image.new("RGB", (200, 300), (120, 120, 120))
    rng = np.random.default_rng(0)
    landmarks = np.zeros((33, 4), dtype=np.float32)
    landmarks[:, 0] = rng.uniform(60, 140, 33)
    landmarks[:, 1] = np.linspace(20, 280, 33)
    landmarks[:, 3] = 1.0
    landmarks[5, 3] = 0.0  # one hidden point, should be skipped
    mask = np.zeros((300, 200), dtype=np.uint8)
    mask[20:280, 60:140] = 255
    return image, PoseResult(landmarks=landmarks, mask=mask)
