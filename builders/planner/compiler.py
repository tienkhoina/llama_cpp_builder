from __future__ import annotations

from builders.detect.compiler import Compiler
from builders.detect.environment import BuildEnvironment
from builders.planner.common import PlannerResult


def select_compiler(
    environment: BuildEnvironment,
) -> tuple[Compiler | None, PlannerResult]:

    requested = environment.request.compiler
    compiler_result = environment.compilers

    if requested is not None:
        for compiler in compiler_result.available:
            if compiler.name.lower() == requested.lower():
                return compiler, PlannerResult(
                    success=True,
                    message="Compiler selected.",
                )

        return None, PlannerResult(
            success=False,
            message=f"Requested compiler '{requested}' is not available.",
            suggestion=compiler_result.suggestion,
        )

    if compiler_result.selected is not None:
        return compiler_result.selected, PlannerResult(
            success=True,
            message="Default compiler selected.",
        )

    return None, PlannerResult(
        success=False,
        message="No compiler available.",
        suggestion=compiler_result.suggestion,
    )