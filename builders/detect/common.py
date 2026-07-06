from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class DetectionResult:
    found: bool
    message: str
    suggestion: str | None = field(default=None, kw_only=True)