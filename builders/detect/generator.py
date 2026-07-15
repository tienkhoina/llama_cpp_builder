from __future__ import annotations

import shutil
from dataclasses import dataclass

from builders.detect.common import DetectionResult
from builders.utils.command import run_command

import re

_GENERATOR_RE = re.compile(
    r"^\*?\s*(.+?)\s*=",
    re.MULTILINE,
)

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
        "aliases": ("Ninja",),
        "executable": "ninja",
        "version_args": ["--version"],
    },
    {
        "aliases": ("Unix Makefiles",),
        "executable": "make",
        "version_args": ["--version"],
    },
    {
        "aliases": ("Visual Studio",),
        "executable": "cl",
        "version_args": [],
    },
]

def _detect_cmake_generators() -> list[str]:
    result = run_command(["cmake", "--help"])

    if not result.success:
        return []

    generators: list[str] = []

    for match in _GENERATOR_RE.finditer(result.stdout):
        generators.append(match.group(1).strip())

    return generators

def _detect_generator(
    spec: dict,
    cmake_generators: list[str],
) -> Generator | None:

    path = shutil.which(spec["executable"])

    if path is None:
        return None

    cmake_name = None

    for generator in cmake_generators:
        for alias in spec["aliases"]:
            if generator.startswith(alias):
                cmake_name = generator
                break

        if cmake_name is not None:
            break

    if cmake_name is None:
        return None

    result = run_command([path, *spec["version_args"]])

    if not result.success:
        return None

    output = result.stdout or result.stderr
    version = output.splitlines()[0].strip()

    return Generator(
        name=cmake_name,
        version=version,
        path=path,
    )

def detect_generators() -> GeneratorResult:
    available: list[Generator] = []

    cmake_generators = _detect_cmake_generators()

    for spec in GENERATORS:
        generator = _detect_generator(
            spec,
            cmake_generators,
        )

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