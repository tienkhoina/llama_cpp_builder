from __future__ import annotations

from builders.detect.environment import BuildEnvironment
from builders.detect.generator import Generator
from builders.planner.common import PlannerResult


def _normalize(name: str) -> str:
    return (
        name.lower()
        .replace("-", " ")
        .replace("_", " ")
        .strip()
    )


def _matches(requested: str, generator: Generator) -> bool:
    requested = _normalize(requested)
    name = _normalize(generator.name)

    return (
        name == requested
        or name.startswith(requested + " ")
    )


def select_generator(
    environment: BuildEnvironment,
) -> tuple[Generator | None, PlannerResult]:

    requested = environment.request.generator
    generator_result = environment.generators

    if requested is not None:

        for generator in generator_result.available:

            if _matches(requested, generator):
                return generator, PlannerResult(
                    success=True,
                    message="Generator selected.",
                )

        available = ", ".join(
            g.name
            for g in generator_result.available
        )

        return None, PlannerResult(
            success=False,
            message=f"Requested generator '{requested}' is not available.",
            suggestion=(
                f"Available generators: {available}"
                if available
                else generator_result.suggestion
            ),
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