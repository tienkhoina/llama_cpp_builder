from __future__ import annotations

import os
import platform
import socket

from dataclasses import dataclass

from builders.detect.common import DetectionResult


@dataclass(slots=True)
class SystemResult(DetectionResult):
    os: str
    os_version: str
    architecture: str
    cpu: str
    memory_gb: float
    cpu_threads: int
    hostname: str


def detect_system() -> SystemResult:
    """
    Detect system information.

    Returns
    -------
    SystemResult
    """

    try:
        page_size = os.sysconf("SC_PAGE_SIZE")
        page_count = os.sysconf("SC_PHYS_PAGES")
        memory_gb = page_size * page_count / (1024**3)
    except Exception:
        memory_gb = 0.0

    return SystemResult(
        found=True,
        message="System detected.",
        suggestion=None,
        os=platform.system(),
        os_version=platform.release(),
        architecture=platform.machine(),
        cpu=platform.processor() or "Unknown",
        memory_gb=round(memory_gb, 2),
        cpu_threads=os.cpu_count() or 0,
        hostname=socket.gethostname(),
    )