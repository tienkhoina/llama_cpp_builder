from __future__ import annotations

import logging
from pathlib import Path

_LOGGER_NAME = "llama_cpp_builder"


def get_logger(
    name: str | None = None,
    *,
    log_dir: str | Path = "output/logs",
    level: int = logging.INFO,
) -> logging.Logger:
    """
    Return a configured logger.

    All modules in the project should obtain loggers
    through this function.
    """

    Path(log_dir).mkdir(parents=True, exist_ok=True)

    logger_name = _LOGGER_NAME if name is None else f"{_LOGGER_NAME}.{name}"
    logger = logging.getLogger(logger_name)

    if logger.handlers:
        return logger

    logger.setLevel(level)
    logger.propagate = False

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)-8s %(name)s %(message)s",
        "%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(
        Path(log_dir) / "build.log",
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)

    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    return logger