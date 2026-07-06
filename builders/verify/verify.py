from __future__ import annotations

from builders.build.common import BuildArtifacts
from builders.verify.common import BuildReport


REQUIRED_BINARIES = (
    "llama-cli",
    "llama-server",
)


def verify(
    artifacts: BuildArtifacts,
) -> BuildReport:
    """
    Verify build artifacts.

    Responsibilities
    ----------------
    * Verify configure succeeded.
    * Verify compile succeeded.
    * Verify required binaries exist.

    This function never rebuilds anything.
    """

    if not artifacts.configure_success:
        return BuildReport(
            success=False,
            message="Configure step failed.",
            suggestion="Run configure before verify.",
        )

    if not artifacts.compile_success:
        return BuildReport(
            success=False,
            message="Compile step failed.",
            suggestion="Run compile before verify.",
        )

    build_directory = artifacts.build_directory

    if not build_directory.exists():
        return BuildReport(
            success=False,
            message="Build directory does not exist.",
        )

    bin_directory = build_directory / "bin"

    if not bin_directory.exists():
        return BuildReport(
            success=False,
            message="Binary directory does not exist.",
        )

    missing = []

    for binary in REQUIRED_BINARIES:
        if not (bin_directory / binary).exists():
            missing.append(binary)

    if missing:
        return BuildReport(
            success=False,
            message="Required binaries are missing.",
            suggestion=", ".join(missing),
        )

    return BuildReport(
        success=True,
        message="Build verified successfully.",
    )