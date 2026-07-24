import pytest

from ai_3d_talker import __version__
from ai_3d_talker.main import main


def test_package_version() -> None:
    assert __version__ == "0.1.0"


def test_bootstrap_entry_point(capsys: pytest.CaptureFixture[str]) -> None:
    assert main() == 0
    captured = capsys.readouterr()
    assert "engineering bootstrap is ready" in captured.out
