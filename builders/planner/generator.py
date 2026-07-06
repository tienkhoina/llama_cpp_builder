from __future__ import annotations

from builders.detect.environment import BuildEnvironment
from builders.detect.generator import Generator
from builders.planner.common import PlannerResult


def select_generator(
    environment: BuildEnvironment,
) -> tuple[Generator | None, PlannerResult]:

    requested = environment.request.generator
    generator_result = environment.generators

    if requested is not None:
        for generator in generator_result.available:
            if generator.name.lower() == requested.lower():
                return generator, PlannerResult(
                    success=True,
                    message="Generator selected.",
                )

        return None, PlannerResult(
            success=False,
            message=f"Requested generator '{requested}' is not available.",
            suggestion=generator_result.suggestion,
        )

    if generator_result.selected is not None:
        return generator_result.selected, PlannerResult(
            success=True,
            message="Default generator selected.",
        )

    return None, PlannerResult(
        success=False,
        message="No generator available.",
        suggestion=generator_result.suggestion,
    )