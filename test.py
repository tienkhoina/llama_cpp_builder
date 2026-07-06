from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

from builders.build.common import BuildArtifacts
from builders.build.result import BuildResult
from builders.cli.cli import main
from builders.detect.environment import detect_environment
from builders.planner.command import (
    create_build_command,
    create_configure_command,
)
from builders.planner.planner import plan_build
from builders.request import BuildRequest
from builders.utils.printer import (
    print_error,
    print_header,
    print_info,
    print_success,
)
from builders.verify.common import BuildReport


def create_configuration():

    request = BuildRequest(
        source_directory=Path("llama.cpp"),
        build_directory=Path("output/build"),
    )

    environment = detect_environment(request)

    configuration, result = plan_build(environment)

    assert configuration is not None

    configuration.configure_command = create_configure_command(
        configuration
    )

    configuration.build_command = create_build_command(
        configuration
    )

    return configuration


def test_cli_success():

    print_header("CLI Success")

    configuration = create_configuration()

    with (
        patch(
            "builders.cli.cli.parse_args",
            return_value=configuration.request,
        ),
        patch(
            "builders.cli.cli.build",
            return_value=(
                BuildArtifacts(
                    build_directory=Path("output/build"),
                    configure_success=True,
                    compile_success=True,
                ),
                BuildResult(
                    success=True,
                    message="Build completed.",
                ),
            ),
        ),
        patch(
            "builders.cli.cli.verify",
            return_value=BuildReport(
                success=True,
                message="Verify succeeded.",
            ),
        ),
    ):

        code = main()

    print_info(f"Exit code : {code}")

    if code == 0:
        print_success("CLI succeeded.")
    else:
        print_error("Unexpected failure.")


def test_cli_planner_failure():

    print_header("CLI Planner Failure")

    request = BuildRequest(
        source_directory=Path("llama.cpp"),
        build_directory=Path("output/build"),
        compiler="Dummy",
    )

    with patch(
        "builders.cli.cli.parse_args",
        return_value=request,
    ):

        code = main()

    print_info(f"Exit code : {code}")

    if code == 1:
        print_success("Planner failure handled.")
    else:
        print_error("Unexpected exit code.")


def test_cli_build_failure():

    print_header("CLI Build Failure")

    configuration = create_configuration()

    with (
        patch(
            "builders.cli.cli.parse_args",
            return_value=configuration.request,
        ),
        patch(
            "builders.cli.cli.build",
            return_value=(
                None,
                BuildResult(
                    success=False,
                    message="Build failed.",
                ),
            ),
        ),
    ):

        code = main()

    print_info(f"Exit code : {code}")

    if code == 2:
        print_success("Build failure handled.")
    else:
        print_error("Unexpected exit code.")


def test_cli_verify_failure():

    print_header("CLI Verify Failure")

    configuration = create_configuration()

    with (
        patch(
            "builders.cli.cli.parse_args",
            return_value=configuration.request,
        ),
        patch(
            "builders.cli.cli.build",
            return_value=(
                BuildArtifacts(
                    build_directory=Path("output/build"),
                    configure_success=True,
                    compile_success=True,
                ),
                BuildResult(
                    success=True,
                    message="Build completed.",
                ),
            ),
        ),
        patch(
            "builders.cli.cli.verify",
            return_value=BuildReport(
                success=False,
                message="Verify failed.",
            ),
        ),
    ):

        code = main()

    print_info(f"Exit code : {code}")

    if code == 3:
        print_success("Verify failure handled.")
    else:
        print_error("Unexpected exit code.")


def main_test():

    test_cli_success()
    test_cli_planner_failure()
    test_cli_build_failure()
    test_cli_verify_failure()

    print()
    print_success("CLI tests completed.")


if __name__ == "__main__":
    main_test()