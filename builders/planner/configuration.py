from __future__ import annotations

from dataclasses import dataclass

from builders.detect.compiler import Compiler
from builders.detect.generator import Generator
from builders.detect.gpu import GPU
from builders.request import BuildRequest


@dataclass(slots=True)
class BuildConfiguration:
    """
    Complete build plan produced by the Planner.

    Builder must execute this plan without making additional
    build decisions.
    """

    request: BuildRequest

    compiler: Compiler

    generator: Generator

    backend: GPU

    configure_command: list[str]

    build_command: list[str]