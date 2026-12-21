"""Download and cache the model files the tool needs."""

from __future__ import annotations

import os
import shutil
import tempfile
import urllib.request
from pathlib import Path

POSE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/"
    "pose_landmarker_full/float16/latest/pose_landmarker_full.task"
)
POSE_MODEL_NAME = "pose_landmarker_full.task"


def cache_dir() -> Path:
    """Folder for downloaded models: $KURATI_BIK_CACHE, else ~/.cache/kurati-bik."""
    override = os.environ.get("KURATI_BIK_CACHE")
    if override:
        return Path(override).expanduser()
    base = os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache"
    return Path(base) / "kurati-bik"


def pose_model_path(download: bool = True) -> Path:
    """Path to the pose model, downloading it on first use."""
    path = cache_dir() / POSE_MODEL_NAME
    if path.exists() or not download:
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    # Download to a temp file first so an interrupted download never leaves a broken model.
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        with urllib.request.urlopen(POSE_MODEL_URL, timeout=60) as response:
            shutil.copyfileobj(response, tmp)
    Path(tmp.name).replace(path)
    return path
