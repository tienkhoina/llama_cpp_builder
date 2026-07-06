from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(slots=True)
class BuildArtifacts:
    build_directory: Path

    configure_success: bool = False
    compile_success: bool = False