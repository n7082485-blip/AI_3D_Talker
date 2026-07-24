"""Test process configuration applied before Qt creates QApplication."""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
