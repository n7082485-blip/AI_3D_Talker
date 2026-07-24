import logging
from pathlib import Path

from ai_3d_talker.infrastructure.logging import configure_logging


def test_logging_redacts_secret(tmp_path: Path) -> None:
    secret = "secret-value-123"
    log_path = configure_logging(data_dir=tmp_path, secrets=[secret])
    logger = logging.getLogger("ai_3d_talker.test")

    logger.error("key=%s", secret)
    for handler in logging.getLogger("ai_3d_talker").handlers:
        handler.flush()

    contents = log_path.read_text(encoding="utf-8")
    assert secret not in contents
    assert "***REDACTED***" in contents
