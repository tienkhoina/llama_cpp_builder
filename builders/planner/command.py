from __future__ import annotations

from builders.planner.configuration import BuildConfiguration


def create_configure_command(
    configuration: BuildConfiguration,
) -> list[str]:
    """
    Create the CMake configure command.
    """

    request = configuration.request

    command = [
        "cmake",
        "-S",
        str(request.source_directory),
        "-B",
        str(request.build_directory),
        "-G",
        configuration.generator.name,
        f"-DCMAKE_BUILD_TYPE={request.build_type}",
    ]

    match configuration.backend.backend:
        case "CUDA":
            command.append("-DGGML_CUDA=ON")

        case "HIP":
            command.append("-DGGML_HIP=ON")

        case "SYCL":
            command.append("-DGGML_SYCL=ON")

        case "Vulkan":
            command.append("-DGGML_VULKAN=ON")

        case "Metal":
            command.append("-DGGML_METAL=ON")

        case "OpenCL":
            command.append("-DGGML_OPENCL=ON")

        case "CPU":
            pass

        case _:
            raise ValueError(
                f"Unsupported backend: {configuration.backend.backend}"
            )

    return command


def create_build_command(
    configuration: BuildConfiguration,
) -> list[str]:
    """
    Create the CMake build command.
    """

    request = configuration.request

    command = [
        "cmake",
        "--build",
        str(request.build_directory),
    ]

    if request.jobs is not None:
        command.extend(
            [
                "-j",
                str(request.jobs),
            ]
        )

    if request.verbose:
        command.append("--verbose")

    return command