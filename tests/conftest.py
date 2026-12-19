# Copyright (C) 2026 Yukihiko Shinoda

"""Configuration of pytest."""

from __future__ import annotations

import contextlib
import os
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from collections.abc import Generator
    from pathlib import Path


collect_ignore = []
if os.name == "nt":  # pragma: no cover
    collect_ignore.append("tests/posix/test_popen.py")
    collect_ignore.append("posix/test_pty.py")


@pytest.fixture
def path_file_input(resource_path_root: Path) -> Path:
    return resource_path_root / "sample.mp4"


@pytest.fixture
def master_fd_at_eof() -> Generator[int, None, None]:
    """Yield the master fd of a PTY whose slave side is already closed."""
    master_fd, slave_fd = os.openpty()
    os.close(slave_fd)
    yield master_fd
    # The code under test normally closes the fd by itself.
    with contextlib.suppress(OSError):
        os.close(master_fd)
