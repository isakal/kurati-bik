import shutil
from importlib import resources

import pytest

from kurati_bik import fonts


@pytest.fixture(autouse=True)
def fresh_cache(monkeypatch, tmp_path):
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    monkeypatch.delenv("KURATI_BIK_FONTS", raising=False)
    for f in (fonts._installed, fonts.choose, fonts.font):
        f.cache_clear()
    yield
    for f in (fonts._installed, fonts.choose, fonts.font):
        f.cache_clear()


def test_falls_back_to_bundled_fonts():
    assert fonts.choose("name").path.endswith("Cinzel.ttf")
    assert fonts.choose("lore").path.endswith("EBGaramond-Italic.ttf")
    assert not fonts.uses_template_fonts()
    assert fonts.font("effect", 20).size == 20


def test_uses_template_fonts_when_present(tmp_path, monkeypatch):
    folder = tmp_path / "template-fonts"
    folder.mkdir()
    bundled = resources.files("kurati_bik") / "assets" / "fonts" / "Cinzel.ttf"
    # Stand-in file with the template font's name (case differs on purpose).
    shutil.copy(str(bundled), folder / "MATRIX REGULAR SMALL CAPS.TTF")
    monkeypatch.setenv("KURATI_BIK_FONTS", str(folder))
    choice = fonts.choose("name")
    assert choice.path.endswith("MATRIX REGULAR SMALL CAPS.TTF")
    assert choice.variation is None
    assert fonts.uses_template_fonts()
