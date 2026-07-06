from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class PlannerResult:
    success: bool
    message: str
    suggestion: str | None = None