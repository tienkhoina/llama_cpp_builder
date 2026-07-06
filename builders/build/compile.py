from __future__ import annotations

from builders.build.common import BuildArtifacts
from builders.build.result import BuildResult
from builders.planner.configuration import BuildConfiguration
from builders.utils.command import run_command


def compile(
    configuration: BuildConfiguration,
    artifacts: BuildArtifacts,
) -> tuple[BuildArtifacts | None, BuildResult]:

    result = run_command(
        configuration.build_command,
        progress=True,
    )

    if not result.success:
        return None, BuildResult(
            success=False,
            message="Build failed.",
            suggestion=result.stderr,
        )

    artifacts.compile_success = True

    return artifacts, BuildResult(
        success=True,
        message="Build completed.",
    )