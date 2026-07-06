from __future__ import annotations

from builders.build.common import BuildArtifacts
from builders.build.result import BuildResult
from builders.planner.configuration import BuildConfiguration
from builders.utils.command import run_command


def configure(
    configuration: BuildConfiguration,
) -> tuple[BuildArtifacts | None, BuildResult]:

    result = run_command(
        configuration.configure_command
    )

    if not result.success:
        return None, BuildResult(
            success=False,
            message="Configure failed.",
            suggestion=result.stderr,
        )

    artifacts = BuildArtifacts(
        build_directory=configuration.request.build_directory,
        configure_success=True,
    )

    return artifacts, BuildResult(
        success=True,
        message="Configure completed.",
    )