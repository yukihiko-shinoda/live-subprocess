# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT

"""Tests for `livesubprocess/factory.py`."""

from __future__ import annotations

import asyncio
import os
import sys

import pytest

from livesubprocess.factory import LiveSubProcessFactory


class TestLiveSubProcessFactory:
    """Tests for LiveSubProcessFactory."""

    @pytest.mark.skipif(os.name == "nt", reason="PTY is not supported on Windows")
    def test_create_pty(self, capfdbinary: pytest.CaptureFixture[bytes]) -> None:
        """Test that the PTY runs a command on a TTY, displays its output, and returns the normalized one."""
        expected_returncode = 3
        script = (
            "import sys; print(sys.stdout.isatty()); sys.stdout.flush(); print('error', file=sys.stderr); sys.exit(3)"
        )
        stdout, returncode = asyncio.run(LiveSubProcessFactory.create_pty().run([sys.executable, "-c", script]))
        assert stdout == "True\nerror"
        assert returncode == expected_returncode
        assert capfdbinary.readouterr().out == b"True\r\nerror\r\n"
