from __future__ import annotations

import shutil

from builders.detect.tool import Tool
from builders.utils.command import run_command


def detect_cmake() -> Tool | None:
    """
    Detect CMake installation.

    Returns
    -------
    Tool | None
    """

    path = shutil.which("cmake")

    if path is None:
        return None

    result = run_command([path, "--version"])

    if not result.success:
        return None

    version = result.stdout.splitlines()[0].strip()

    return Tool(
        name="CMake",
        version=version,
        path=path,
    )