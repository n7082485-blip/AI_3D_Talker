from pathlib import Path

import tomli

from ai_3d_talker import __version__
from ai_3d_talker.main import main


def test_package_version() -> None:
    assert __version__ == "1.0.0"


def test_release_metadata_uses_package_version() -> None:
    project_root = Path(__file__).resolve().parents[2]
    pyproject = tomli.loads((project_root / "pyproject.toml").read_text(encoding="utf-8"))
    version_info = (project_root / "packaging/windows/version_info.txt").read_text(encoding="utf-8")

    assert pyproject["project"]["version"] == __version__
    assert f"FileVersion', u'{__version__}" in version_info
    assert f"ProductVersion', u'{__version__}" in version_info


def test_desktop_entry_point_is_callable() -> None:
    assert callable(main)
