from __future__ import annotations

from builders.detect.environment import BuildEnvironment
from builders.planner.common import PlannerResult


_REQUIRED_TOOLS = (
    "CMake",
)


def validate_tools(
    environment: BuildEnvironment,
) -> PlannerResult:
    """
    Validate required build tools.

    Planner does not detect tools. It only validates
    the detection results produced by Detect.
    """

    available = {
        tool.name
        for tool in environment.tools.available
    }

    missing: list[str] = []

    for tool in _REQUIRED_TOOLS:
        if tool not in available:
            missing.append(tool)

    if missing:
        return PlannerResult(
            success=False,
            message=(
                "Missing required build tool(s): "
                + ", ".join(missing)
            ),
            suggestion=environment.tools.suggestion,
        )

    return PlannerResult(
        success=True,
        message="Required build tools are available.",
    )