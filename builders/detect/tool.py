from __future__ import annotations

import shutil
from dataclasses import dataclass

from builders.detect.common import DetectionResult
from builders.utils.command import run_command


@dataclass(slots=True)
class Tool:
    name: str
    version: str
    path: str


@dataclass(slots=True)
class ToolResult(DetectionResult):
    available: list[Tool]


TOOLS = [
    ("Git", "git", ["--version"]),
    ("Python", "python", ["--version"]),
    ("CMake", "cmake", ["--version"]),
    ("Ninja", "ninja", ["--version"]),
    ("Make", "make", ["--version"]),
]


def _detect_tool(
    display_name: str,
    executable: str,
    version_args: list[str],
) -> Tool | None:

    path = shutil.which(executable)

    if path is None:
        return None

    result = run_command([path, *version_args])

    if not result.success:
        return None

    version = (
        result.stdout.strip()
        if result.stdout
        else result.stderr.strip()
    )

    version = version.splitlines()[0]

    return Tool(
        name=display_name,
        version=version,
        path=path,
    )


def detect_tools() -> ToolResult:

    available: list[Tool] = []

    for display_name, executable, version_args in TOOLS:

        tool = _detect_tool(
            display_name,
            executable,
            version_args,
        )

        if tool is not None:
            available.append(tool)

    return ToolResult(
        found=bool(available),
        message=(
            "Tools detected."
            if available
            else "No supported build tools found."
        ),
        suggestion=(
            None
            if available
            else "Install the required build tools (Git, Python, CMake, Ninja or Make)."
        ),
        available=available,
    )