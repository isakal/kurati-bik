from typer.testing import CliRunner

from kurati_bik import __version__
from kurati_bik.cli import app

runner = CliRunner()


def test_version():
    result = runner.invoke(app, ["--version"])
    assert result.exit_code == 0
    assert __version__ in result.output


def test_missing_photo(tmp_path):
    result = runner.invoke(app, ["make", str(tmp_path / "nope.jpg")])
    assert result.exit_code != 0


def test_debug_writes_files(tmp_path, monkeypatch, fake_pose):
    image, pose = fake_pose
    photo = tmp_path / "friend.png"
    image.save(photo)
    monkeypatch.setattr("kurati_bik.pose.detect_pose", lambda img: pose)
    out = tmp_path / "cards"
    result = runner.invoke(app, ["make", str(photo), "--out", str(out), "--debug"])
    assert result.exit_code == 0, result.output
    for name in ("debug_pose.png", "debug_mask.png", "debug_parts.png"):
        assert (out / name).exists()
    # The fake pose has random joints, so only check that the cut-out folder is there.
    assert (out / "cutouts").is_dir()


def test_no_person_message(tmp_path, monkeypatch):
    from kurati_bik.pose import NoPersonError

    photo = tmp_path / "sky.png"
    from PIL import Image

    Image.new("RGB", (50, 50)).save(photo)

    def fail(img):
        raise NoPersonError("No person found in the photo.")

    monkeypatch.setattr("kurati_bik.pose.detect_pose", fail)
    result = runner.invoke(app, ["make", str(photo)])
    assert result.exit_code == 1
    assert "No person found" in result.output
