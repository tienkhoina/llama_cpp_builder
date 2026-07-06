from __future__ import annotations

from pathlib import Path
from typing import Mapping

from builders.utils.process import ProcessResult, run_process


def run_command(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
    progress: bool = False,
) -> ProcessResult:
    """
    Execute a system command.

    This is the public command execution API used by the
    Detect, Planner and Builder layers.
    """

    return run_process(
        command=command,
        cwd=cwd,
        env=env,
        timeout=timeout,
        progress=progress
    )