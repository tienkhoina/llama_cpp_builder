from __future__ import annotations

from dataclasses import dataclass

from builders.request import BuildRequest

from builders.detect.compiler import (
    CompilerResult,
    detect_compilers,
)
from builders.detect.generator import (
    GeneratorResult,
    detect_generators,
)
from builders.detect.gpu import (
    GPUResult,
    detect_gpu,
)
from builders.detect.system import (
    SystemResult,
    detect_system,
)
from builders.detect.tool import (
    ToolResult,
    detect_tools,
)


@dataclass(slots=True)
class BuildEnvironment:
    request: BuildRequest

    system: SystemResult

    compilers: CompilerResult

    tools: ToolResult

    generators: GeneratorResult

    gpu: GPUResult


def detect_environment(
    request: BuildRequest,
) -> BuildEnvironment:

    return BuildEnvironment(
        request=request,
        system=detect_system(),
        compilers=detect_compilers(),
        tools=detect_tools(),
        generators=detect_generators(),
        gpu=detect_gpu(),
    )