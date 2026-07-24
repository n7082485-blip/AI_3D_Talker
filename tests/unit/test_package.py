from ai_3d_talker import __version__
from ai_3d_talker.main import main


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_desktop_entry_point_is_callable() -> None:
    assert callable(main)
