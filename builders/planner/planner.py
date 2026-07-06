from __future__ import annotations

from builders.detect.environment import BuildEnvironment

from builders.planner.backend import select_backend
from builders.planner.command import (
    create_build_command,
    create_configure_command,
)
from builders.planner.common import PlannerResult
from builders.planner.compiler import select_compiler
from builders.planner.configuration import BuildConfiguration
from builders.planner.generator import select_generator
from builders.planner.tool import validate_tools


def plan_build(
    environment: BuildEnvironment,
) -> tuple[BuildConfiguration | None, PlannerResult]:
    """
    Create a complete build plan.
    """

    result = validate_tools(environment)
    if not result.success:
        return None, result

    compiler, result = select_compiler(environment)
    if not result.success or compiler is None:
        return None, result

    generator, result = select_generator(environment)
    if not result.success or generator is None:
        return None, result

    backend, result = select_backend(environment)
    if not result.success:
        return None, result

    configuration = BuildConfiguration(
        request=environment.request,
        compiler=compiler,
        generator=generator,
        backend=backend,
        configure_command=[],
        build_command=[],
    )

    configuration.configure_command = (
        create_configure_command(configuration)
    )

    configuration.build_command = (
        create_build_command(configuration)
    )

    return configuration, PlannerResult(
        success=True,
        message="Build plan created.",
    )