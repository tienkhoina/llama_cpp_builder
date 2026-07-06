from __future__ import annotations

from builders.detect.environment import BuildEnvironment
from builders.detect.gpu import GPU
from builders.planner.common import PlannerResult


CPU_BACKEND = GPU(
    backend="CPU",
    available=True,
    version=None,
    device=None,
)


def select_backend(
    environment: BuildEnvironment,
) -> tuple[GPU, PlannerResult]:

    requested = environment.request.backend
    available = environment.gpu.available

    # User explicitly requests a backend.
    if requested is not None:
        if requested.upper() == "CPU":
            return CPU_BACKEND, PlannerResult(
                success=True,
                message="CPU backend selected.",
            )

        for backend in available:
            if backend.backend.lower() == requested.lower():
                return backend, PlannerResult(
                    success=True,
                    message="GPU backend selected.",
                )

        return CPU_BACKEND, PlannerResult(
            success=False,
            message=f"Requested backend '{requested}' is not available.",
            suggestion=environment.gpu.suggestion,
        )

    # Auto detect.
    if available:
        return available[0], PlannerResult(
            success=True,
            message="Default GPU backend selected.",
        )

    return CPU_BACKEND, PlannerResult(
        success=True,
        message="CPU backend selected.",
    )