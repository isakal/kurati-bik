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
    result = runner.invoke(
        app, ["make", str(photo), "--out", str(out), "--debug", "--name", "Friend"]
    )
    assert result.exit_code == 0, result.output
    for name in ("debug_pose.png", "debug_mask.png", "debug_parts.png"):
        assert (out / name).exists()
    # The fake pose has random joints, so only check the run finished with some output.
    assert "cards for Friend" in result.output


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


def test_cards_are_written(tmp_path, monkeypatch):
    from test_parts import stick_figure

    image, pose = stick_figure()
    photo = tmp_path / "marko_beach.png"
    image.save(photo)
    monkeypatch.setattr("kurati_bik.pose.detect_pose", lambda img: pose)
    out = tmp_path / "cards"
    result = runner.invoke(app, ["make", str(photo), "--out", str(out)])
    assert result.exit_code == 0, result.output
    assert "5 of 5 cards for Marko Beach" in result.output
    for part in ("head", "left_arm", "right_arm", "left_leg", "right_leg"):
        assert (out / f"{part}.png").exists()
    assert not (out / "cutouts").exists()


def test_name_from_file():
    from pathlib import Path

    from kurati_bik.cli import _name_from_file

    assert _name_from_file(Path("marko_beach-2024.jpg")) == "Marko Beach 2024"
    assert _name_from_file(Path("IMG_0042.HEIC")) == "IMG 0042"


def _stick_photo(tmp_path, monkeypatch, name="ana.png"):
    from test_parts import stick_figure

    image, pose = stick_figure()
    photo = tmp_path / name
    image.save(photo)
    monkeypatch.setattr("kurati_bik.pose.detect_pose", lambda img: pose)
    return photo


def test_parts_option(tmp_path, monkeypatch):
    photo = _stick_photo(tmp_path, monkeypatch)
    out = tmp_path / "cards"
    result = runner.invoke(app, ["make", str(photo), "-o", str(out), "--parts", "head,left-arm"])
    assert result.exit_code == 0, result.output
    assert sorted(p.name for p in out.iterdir()) == ["head.png", "left_arm.png"]


def test_unknown_part(tmp_path, monkeypatch):
    photo = _stick_photo(tmp_path, monkeypatch)
    result = runner.invoke(app, ["make", str(photo), "--parts", "tail"])
    assert result.exit_code == 2
    assert "unknown part tail" in result.output


def test_jpg_format_and_style(tmp_path, monkeypatch):
    from PIL import Image

    photo = _stick_photo(tmp_path, monkeypatch)
    out = tmp_path / "cards"
    args = ["make", str(photo), "-o", str(out), "-p", "head", "-f", "jpg", "--style", "comic"]
    result = runner.invoke(app, args)
    assert result.exit_code == 0, result.output
    with Image.open(out / "head.jpg") as card:
        assert card.format == "JPEG" and card.size == (813, 1185)


def test_not_an_image(tmp_path):
    photo = tmp_path / "notes.jpg"
    photo.write_text("definitely not a photo")
    result = runner.invoke(app, ["make", str(photo)])
    assert result.exit_code == 1
    assert "Can't read notes.jpg as a photo" in result.output


def test_sheet_and_foil(tmp_path, monkeypatch):
    photo = _stick_photo(tmp_path, monkeypatch)
    out = tmp_path / "cards"
    result = runner.invoke(app, ["make", str(photo), "-o", str(out), "--sheet", "--foil", "rainbow"])
    assert result.exit_code == 0, result.output
    assert (out / "sheet.png").exists()
