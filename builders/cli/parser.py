from __future__ import annotations

import argparse
from pathlib import Path

from builders.request import BuildRequest


def create_parser() -> argparse.ArgumentParser:
    """
    Create the command line argument parser.
    """

    parser = argparse.ArgumentParser(
        prog="llama-builder",
        description="Build llama.cpp for the current platform.",
    )

    parser.add_argument(
        "--source",
        required=True,
        type=Path,
        help="Path to the llama.cpp source directory.",
    )

    parser.add_argument(
        "--build-dir",
        type=Path,
        default=Path("output/build"),
        help="Build directory.",
    )

    parser.add_argument(
        "--compiler",
        choices=[
            "gcc",
            "clang",
            "msvc",
        ],
        help="Compiler to use.",
    )

    parser.add_argument(
        "--generator",
        choices=[
            "ninja",
            "unix makefiles",
            "visual studio",
        ],
        help="CMake generator.",
    )

    parser.add_argument(
        "--backend",
        choices=[
            "cpu",
            "cuda",
            "hip",
            "sycl",
            "vulkan",
            "opencl",
            "metal",
        ],
        help="Build backend.",
    )

    parser.add_argument(
        "--build-type",
        default="Release",
        choices=[
            "Debug",
            "Release",
            "RelWithDebInfo",
            "MinSizeRel",
        ],
        help="CMake build type.",
    )

    parser.add_argument(
        "-j",
        "--jobs",
        type=int,
        help="Parallel build jobs.",
    )

    parser.add_argument(
        "--clean",
        action="store_true",
        help="Remove build directory before configure.",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Enable verbose build output.",
    )

    return parser


def parse_args() -> BuildRequest:
    """
    Parse command line arguments and create a BuildRequest.
    """

    args = create_parser().parse_args()

    return BuildRequest(
        source_directory=args.source,
        build_directory=args.build_dir,
        backend=args.backend.upper() if args.backend else None,
        compiler=args.compiler.upper() if args.compiler else None,
        generator=args.generator.title() if args.generator else None,
        build_type=args.build_type,
        jobs=args.jobs,
        clean=args.clean,
        verbose=args.verbose,
    )