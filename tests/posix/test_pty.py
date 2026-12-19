# SPDX-FileCopyrightText: Copyright (c) 2026 Yukihiko Shinoda
# SPDX-License-Identifier: MIT

"""Tests for `livesubprocess/posix/pty.py`."""

from __future__ import annotations

import asyncio
import sys
from asyncio.subprocess import Process

import pytest

from livesubprocess.posix.pty import LivePtyProcessPosix


class FakeProcessWithoutReturncode(Process):
    """Process whose wait() finishes while returncode stays None.

    A real process always has a returncode after wait(), so the defensive check is unreachable with a genuine one.
    """

    @property
    def returncode(self) -> int | None:
        return None

    async def wait(self) -> int:
        return 0


class TestLivePtyProcessPosix:
    """Tests for LivePtyProcessPosix."""

    def test_wait_returncode_none(self, master_fd_at_eof: int) -> None:
        """Test wait() raises RuntimeError when returncode is None after exit."""

        async def wait() -> None:
            # Reason: Process.__init__() requires the transport of a launched process.
            process = FakeProcessWithoutReturncode.__new__(FakeProcessWithoutReturncode)
            await LivePtyProcessPosix(master_fd_at_eof, process).wait()

        with pytest.raises(RuntimeError, match="Process finished but returncode is None"):
            asyncio.run(wait())

    def test_create_process_with_env(self) -> None:
        """Test that the child process receives the specified environment variables."""

        async def run() -> tuple[str, int]:
            command = [sys.executable, "-c", "import os; print(os.environ['LIVE_SUBPROCESS_TEST'])"]
            process = await LivePtyProcessPosix.create_process(command, {"LIVE_SUBPROCESS_TEST": "value"})
            return await process.wait()

        assert asyncio.run(run()) == ("value", 0)
