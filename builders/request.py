from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class BuildRequest:
    source_directory: Path
    build_directory: Path

    backend: str | None = None
    compiler: str | None = None
    generator: str | None = None

    build_type: str = "Release"

    jobs: int | None = None

    clean: bool = False
    verbose: bool = False