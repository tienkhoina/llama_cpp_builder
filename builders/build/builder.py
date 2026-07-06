from __future__ import annotations

from builders.build.clean import clean
from builders.build.common import BuildArtifacts
from builders.build.compile import compile
from builders.build.configure import configure
from builders.build.result import BuildResult
from builders.planner.configuration import BuildConfiguration


def build(
    configuration: BuildConfiguration,
) -> tuple[BuildArtifacts | None, BuildResult]:
    """
    Execute the complete build pipeline.

    Pipeline
    --------
    Optional clean
        ↓
    Configure
        ↓
    Compile
    """

    if configuration.request.clean:

        result = clean(configuration)

        if not result.success:
            return None, result

    artifacts, result = configure(configuration)

    if not result.success or artifacts is None:
        return None, result

    artifacts, result = compile(
        configuration,
        artifacts,
    )

    if not result.success or artifacts is None:
        return None, result

    return artifacts, BuildResult(
        success=True,
        message="Build completed successfully.",
    )