from __future__ import annotations

import shutil

from builders.build.result import BuildResult
from builders.planner.configuration import BuildConfiguration


def clean(
    configuration: BuildConfiguration,
) -> BuildResult:

    build_directory = configuration.request.build_directory

    if build_directory.exists():
        shutil.rmtree(build_directory)

    return BuildResult(
        success=True,
        message="Build directory cleaned.",
    )