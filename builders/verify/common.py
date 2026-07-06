from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class BuildReport:
    success: bool

    message: str
    suggestion: str | None = None