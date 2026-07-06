from __future__ import annotations

import shutil
from dataclasses import dataclass

from builders.detect.common import DetectionResult
from builders.utils.command import run_command


@dataclass(slots=True)
class Compiler:
    name: str
    version: str
    path: str


@dataclass(slots=True)
class CompilerResult(DetectionResult):
    available: list[Compiler]
    selected: Compiler | None


COMPILERS = [
    {
        "name": "GCC",
        "executables": ["gcc", "g++"],
        "version_args": ["--version"],
    },
    {
        "name": "Clang",
        "executables": ["clang", "clang++"],
        "version_args": ["--version"],
    },
    {
        "name": "MSVC",
        "executables": ["cl"],
        "version_args": [],
    },
]


def _detect_compiler(spec: dict) -> Compiler | None:
    for executable in spec["executables"]:
        path = shutil.which(executable)

        if path is None:
            continue

        result = run_command([path, *spec["version_args"]])

        if not result.success:
            continue

        output = result.stdout or result.stderr
        version = output.splitlines()[0].strip()

        return Compiler(
            name=spec["name"],
            version=version,
            path=path,
        )

    return None


def detect_compilers() -> CompilerResult:
    available: list[Compiler] = []

    for spec in COMPILERS:
        compiler = _detect_compiler(spec)

        if compiler is not None:
            available.append(compiler)

    selected = available[0] if available else None

    return CompilerResult(
        found=selected is not None,
        message="Compiler detected." if selected else "No supported compiler found.",
        suggestion=None if selected else "Install a supported C/C++ compiler.",
        available=available,
        selected=selected,
    )