"""Find the person's joints and cut-out mask with MediaPipe Pose Landmarker."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps, UnidentifiedImageError

from . import models
from .landmarks import NUM_LANDMARKS


class PoseError(Exception):
    """A photo we can't turn into cards, with a message meant for the user."""


class ImageReadError(PoseError):
    pass


class NoPersonError(PoseError):
    pass


class MultiplePeopleError(PoseError):
    pass


@dataclass
class PoseResult:
    """Joints and mask for one person, in pixel coordinates of the input image."""

    # Shape (33, 4): x and y in pixels, z (relative depth), visibility in 0..1.
    landmarks: np.ndarray
    # Shape (height, width), uint8, 0 = background, 255 = person.
    mask: np.ndarray

    def point(self, index: int) -> tuple[float, float]:
        x, y = self.landmarks[index, :2]
        return float(x), float(y)

    def visibility(self, index: int) -> float:
        return float(self.landmarks[index, 3])


def load_image(path: str | Path) -> Image.Image:
    """Open a photo as RGB, applying the phone's EXIF rotation. Reads HEIC too."""
    try:
        from pillow_heif import register_heif_opener

        register_heif_opener()
    except ImportError:  # HEIC support is optional
        pass
    try:
        image = Image.open(path)
        image = ImageOps.exif_transpose(image)
        return image.convert("RGB")
    except (UnidentifiedImageError, OSError) as err:
        raise ImageReadError(
            f"Can't read {Path(path).name} as a photo. Use a JPEG, PNG or HEIC file."
        ) from err


def detect_pose(image: Image.Image, model_path: str | Path | None = None) -> PoseResult:
    """Run pose and segmentation on one photo; expects exactly one person."""
    import mediapipe as mp
    from mediapipe.tasks.python import BaseOptions
    from mediapipe.tasks.python.vision import (
        PoseLandmarker,
        PoseLandmarkerOptions,
        RunningMode,
    )

    model_path = Path(model_path) if model_path else models.pose_model_path()
    options = PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=str(model_path)),
        running_mode=RunningMode.IMAGE,
        num_poses=2,  # ask for two so we can tell the user when there are several people
        output_segmentation_masks=True,
    )
    rgb = np.ascontiguousarray(np.asarray(image.convert("RGB"), dtype=np.uint8))
    with PoseLandmarker.create_from_options(options) as landmarker:
        result = landmarker.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb))

    if not result.pose_landmarks:
        raise NoPersonError(
            "No person found in the photo. Use a photo of one person, "
            "full body, facing the camera."
        )
    if len(result.pose_landmarks) > 1:
        raise MultiplePeopleError(
            "Found more than one person in the photo. Crop it so only your friend is in it."
        )

    width, height = image.size
    landmarks = np.array(
        [
            (lm.x * width, lm.y * height, lm.z * width, lm.visibility or 0.0)
            for lm in result.pose_landmarks[0]
        ],
        dtype=np.float32,
    )
    assert landmarks.shape == (NUM_LANDMARKS, 4)

    mask_float = result.segmentation_masks[0].numpy_view()
    mask = (np.clip(np.squeeze(mask_float), 0.0, 1.0) * 255).astype(np.uint8)
    return PoseResult(landmarks=landmarks, mask=mask)
