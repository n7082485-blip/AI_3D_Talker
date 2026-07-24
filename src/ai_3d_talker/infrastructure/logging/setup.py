"""Rotating, secret-aware application logging."""

from __future__ import annotations

import logging
from collections.abc import Iterable, Mapping
from logging.handlers import RotatingFileHandler
from pathlib import Path


class SecretRedactionFilter(logging.Filter):
    """Remove configured secret values before records reach any handler."""

    def __init__(self, secrets: Iterable[str]) -> None:
        super().__init__()
        self._secrets = tuple(secret for secret in secrets if secret)

    def _redact_text(self, value: str) -> str:
        result = value
        for secret in self._secrets:
            result = result.replace(secret, "***REDACTED***")
        return result

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = self._redact_text(str(record.msg))
        if isinstance(record.args, tuple):
            record.args = tuple(self._redact_text(str(arg)) for arg in record.args)
        elif isinstance(record.args, Mapping):
            record.args = {key: self._redact_text(str(value)) for key, value in record.args.items()}
        return True


def configure_logging(
    *,
    data_dir: Path,
    level: str = "INFO",
    secrets: Iterable[str] = (),
) -> Path:
    """Configure the project logger and return the active log file path."""
    log_dir = data_dir / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    log_path = log_dir / "ai_3d_talker.log"

    logger = logging.getLogger("ai_3d_talker")
    logger.setLevel(level.upper())
    logger.propagate = False
    logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s %(levelname)s %(name)s %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S%z",
    )
    redaction_filter = SecretRedactionFilter(secrets)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)
    console_handler.addFilter(redaction_filter)

    file_handler = RotatingFileHandler(
        log_path,
        maxBytes=2 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    file_handler.addFilter(redaction_filter)

    logger.addHandler(console_handler)
    logger.addHandler(file_handler)
    return log_path
