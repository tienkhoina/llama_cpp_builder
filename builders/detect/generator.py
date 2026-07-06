from __future__ import annotations

import shutil
from dataclasses import dataclass

from builders.detect.common import DetectionResult
from builders.utils.command import run_command


@dataclass(slots=True)
class Generator:
    name: str
    version: str
    path: str


@dataclass(slots=True)
class GeneratorResult(DetectionResult):
    available: list[Generator]
    selected: Generator | None


GENERATORS = [
    {
        "name": "Ninja",
        "executable": "ninja",
        "version_args": ["--version"],
    },
    {
        "name": "Unix Makefiles",
        "executable": "make",
        "version_args": ["--version"],
    },
    {
        "name": "Visual Studio",
        "executable": "cl",
        "version_args": [],
    },
]


def _detect_generator(spec: dict) -> Generator | None:
    path = shutil.which(spec["executable"])

    if path is None:
        return None

    result = run_command([path, *spec["version_args"]])

    if not result.success:
        return None

    output = result.stdout or result.stderr
    version = output.splitlines()[0].strip()

    return Generator(
        name=spec["name"],
        version=version,
        path=path,
    )


def detect_generators() -> GeneratorResult:
    available: list[Generator] = []

    for spec in GENERATORS:
        generator = _detect_generator(spec)

        if generator is not None:
            available.append(generator)

    selected = available[0] if available else None

    return GeneratorResult(
        found=selected is not None,
        message="Generator detected." if selected else "No supported build generators found.",
        suggestion=None if selected else "Install Ninja or Make.",
        available=available,
        selected=selected,
    )