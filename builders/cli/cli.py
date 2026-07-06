from __future__ import annotations

from builders.build import build
from builders.cli.parser import parse_args
from builders.detect.environment import detect_environment
from builders.planner.planner import plan_build
from builders.utils.printer import (
    print_error,
    print_header,
    print_info,
    print_success,
)
from builders.verify import verify


def main() -> int:
    """
    CLI entry point.

    Pipeline
    --------
    Parse
        ↓
    Detect
        ↓
    Planner
        ↓
    Builder
        ↓
    Verify
    """

    print_header("llama.cpp Builder")

    request = parse_args()

    print_info("Detecting build environment...")

    environment = detect_environment(request)

    print_success("Environment detected.")

    print()
    print_info("Planning build...")

    configuration, result = plan_build(environment)

    if configuration is None or not result.success:
        print_error(result.message)

        if result.suggestion:
            print_info(result.suggestion)

        return 1

    print_success(result.message)

    print()
    print_info("Compiler")
    print_info(f"  {configuration.compiler.name}")

    print_info("Generator")
    print_info(f"  {configuration.generator.name}")

    print_info("Backend")
    print_info(f"  {configuration.backend.backend}")

    print()

    print_info("Configure command")

    for arg in configuration.configure_command:
        print_info(f"  {arg}")

    print()

    print_info("Build command")

    for arg in configuration.build_command:
        print_info(f"  {arg}")

    print()

    print_info("Building...")

    artifacts, result = build(configuration)

    if artifacts is None or not result.success:
        print_error(result.message)

        if result.suggestion:
            print_info(result.suggestion)

        return 2

    print_success(result.message)

    print()

    print_info("Verifying build...")

    report = verify(artifacts)

    if not report.success:
        print_error(report.message)

        if report.suggestion:
            print_info(report.suggestion)

        return 3

    print_success(report.message)

    print()
    print_success("Build completed successfully.")

    return 0