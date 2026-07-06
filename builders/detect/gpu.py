from __future__ import annotations

import shutil
from dataclasses import dataclass

from builders.detect.common import DetectionResult
from builders.utils.command import run_command


@dataclass(slots=True)
class GPU:
    backend: str
    available: bool
    version: str | None
    device: str | None


@dataclass(slots=True)
class GPUResult(DetectionResult):
    available: list[GPU]


_BACKENDS = [
    {
        "backend": "CUDA",
        "executable": "nvcc",
        "version_args": ["--version"],
    },
    {
        "backend": "HIP",
        "executable": "hipcc",
        "version_args": ["--version"],
    },
    {
        "backend": "SYCL",
        "executable": "icpx",
        "version_args": ["--version"],
    },
    {
        "backend": "OpenCL",
        "executable": "clinfo",
        "version_args": [],
    },
    {
        "backend": "Vulkan",
        "executable": "vulkaninfo",
        "version_args": ["--summary"],
    },
    {
        "backend": "Metal",
        "executable": "xcrun",
        "version_args": ["--version"],
    },
]


def _detect_backend(spec: dict) -> GPU | None:
    path = shutil.which(spec["executable"])

    if path is None:
        return None

    result = run_command([path, *spec["version_args"]])

    if not result.success:
        return None

    output = result.stdout or result.stderr
    version = output.splitlines()[0].strip() if output else None

    return GPU(
        backend=spec["backend"],
        available=True,
        version=version,
        device=None,
    )


def detect_gpu() -> GPUResult:
    available: list[GPU] = []

    for spec in _BACKENDS:
        backend = _detect_backend(spec)

        if backend is not None:
            available.append(backend)

    return GPUResult(
        found=bool(available),
        message=(
            "GPU build backend(s) detected."
            if available
            else "No supported GPU build backend detected."
        ),
        suggestion=(
            None
            if available
            else (
                "No supported GPU build toolkit was found.\n"
                "Install the toolkit required for the backend you want to build:\n"
                "  • CUDA   : NVIDIA CUDA Toolkit (nvcc)\n"
                "  • HIP    : ROCm (hipcc)\n"
                "  • SYCL   : Intel oneAPI (icpx)\n"
                "  • Vulkan : Vulkan SDK (vulkaninfo)\n"
                "  • OpenCL : OpenCL SDK (clinfo)\n"
                "  • Metal  : Xcode Command Line Tools (xcrun)\n"
                "If no GPU toolkit is available, the builder will fall back to the CPU backend."
            )
        ),
        available=available,
    )