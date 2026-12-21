import os
from pathlib import Path

import pytest
from PIL import Image

from kurati_bik.pose import MultiplePeopleError, NoPersonError, detect_pose, load_image


def test_load_image_applies_exif_rotation(tmp_path):
    # A 40 x 20 image tagged "rotate 90 degrees" should load as 20 x 40.
    image = Image.new("RGB", (40, 20), (255, 0, 0))
    exif = Image.Exif()
    exif[0x0112] = 6
    path = tmp_path / "rotated.jpg"
    image.save(path, exif=exif)
    assert load_image(path).size == (20, 40)


def test_load_image_converts_to_rgb(tmp_path):
    path = tmp_path / "grey.png"
    Image.new("L", (10, 10), 128).save(path)
    assert load_image(path).mode == "RGB"


SAMPLE = os.environ.get("KURATI_BIK_SAMPLE")
needs_sample = pytest.mark.skipif(not SAMPLE, reason="set KURATI_BIK_SAMPLE to a photo of one person")


@pytest.mark.slow
@needs_sample
def test_detects_one_person():
    image = load_image(Path(SAMPLE))
    pose = detect_pose(image)
    assert pose.landmarks.shape == (33, 4)
    assert pose.mask.shape == (image.height, image.width)
    assert pose.mask.max() == 255


@pytest.mark.slow
@needs_sample
def test_left_is_the_persons_own_left():
    # In a photo facing the camera, the person's left shoulder is on the right of the picture.
    pose = detect_pose(load_image(Path(SAMPLE)))
    assert pose.point(11)[0] > pose.point(12)[0]


@pytest.mark.slow
def test_no_person():
    with pytest.raises(NoPersonError):
        detect_pose(Image.new("RGB", (400, 600), (90, 160, 230)))


@pytest.mark.slow
@needs_sample
def test_two_people():
    one = load_image(Path(SAMPLE))
    two = Image.new("RGB", (one.width * 2, one.height))
    two.paste(one, (0, 0))
    two.paste(one, (one.width, 0))
    with pytest.raises(MultiplePeopleError):
        detect_pose(two)
