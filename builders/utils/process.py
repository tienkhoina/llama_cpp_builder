from __future__ import annotations

import os

try:
    import pty
except ImportError:
    pty = None
import re
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping

from tqdm import tqdm

from builders.utils.logger import get_logger

import errno

logger = get_logger("process")

_PROGRESS_PATTERN = re.compile(
    r"\[(\d+)/(\d+)\]\s*(.*)"
)


@dataclass(slots=True)
class ProcessResult:
    success: bool
    exit_code: int
    stdout: str
    stderr: str
    elapsed_time: float


# ----------------------------------------------------------------------
# Process creation
# ----------------------------------------------------------------------


def _create_process_pipe(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
) -> subprocess.Popen[str]:

    return subprocess.Popen(
        command,
        cwd=str(cwd) if cwd else None,
        env=dict(env) if env else None,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )


def _create_process_pty(
    command: list[str],
    *,
    cwd: str | Path |None = None,
    env: Mapping[str, str] | None = None,
) -> tuple[subprocess.Popen[bytes], int]:

    master_fd, slave_fd = pty.openpty()

    process = subprocess.Popen(
        command,
        cwd=str(cwd) if cwd else None,
        env=dict(env) if env else None,
        stdout=slave_fd,
        stderr=slave_fd,
        text=False,
    )

    os.close(slave_fd)

    return process, master_fd


# ----------------------------------------------------------------------
# Progress bar
# ----------------------------------------------------------------------


def _create_progress_bar() -> tqdm:

    return tqdm(
        total=1,
        desc="Building",
        unit="step",
        dynamic_ncols=True,
        leave=True,
    )


def _update_progress(
    bar: tqdm,
    line: str,
) -> bool:

    match = _PROGRESS_PATTERN.search(line)

    if match is None:
        return False

    current = int(match.group(1))
    total = int(match.group(2))
    message = match.group(3)

    if bar.total != total:
        bar.total = total

    if current > bar.n:
        bar.update(current - bar.n)

    bar.set_postfix_str(message)
    bar.refresh()

    return True


# ----------------------------------------------------------------------
# Finish
# ----------------------------------------------------------------------


def _finish_process(
    *,
    exit_code: int,
    stdout: str,
    stderr: str,
    start_time: float,
    bar: tqdm | None = None,
) -> ProcessResult:

    if bar is not None:
        bar.close()

    elapsed = time.perf_counter() - start_time

    logger.info("Exit    : %d", exit_code)
    logger.info("Elapsed : %.3fs", elapsed)

    return ProcessResult(
        success=exit_code == 0,
        exit_code=exit_code,
        stdout=stdout,
        stderr=stderr,
        elapsed_time=elapsed,
    )


def _timeout_result(
    *,
    start_time: float,
    process: subprocess.Popen | None = None,
    bar: tqdm | None = None,
) -> ProcessResult:

    if process is not None:

        process.kill()

        try:
            process.wait(timeout=1)
        except Exception:
            pass

    if bar is not None:
        bar.close()

    elapsed = time.perf_counter() - start_time

    logger.error("Timeout after %.3fs", elapsed)

    return ProcessResult(
        success=False,
        exit_code=-1,
        stdout="",
        stderr="Process timeout.",
        elapsed_time=elapsed,
    )


# ----------------------------------------------------------------------
# Stream
# ----------------------------------------------------------------------





from builders.utils.line_buffer import (
    LineBuffer,
    LineEventType,
)

_ANSI_PATTERN = re.compile(
    r"\x1B\[[0-?]*[ -/]*[@-~]"
)


def _stream_pty(
    master_fd: int,
    *,
    bar: tqdm,
) -> tuple[str, str]:

    stdout: list[str] = []

    buffer = LineBuffer()

    while True:

        try:
            chunk = os.read(master_fd, 4096)

        except OSError as exc:

            if exc.errno == errno.EIO:
                break

            raise

        if not chunk:
            break

        for event in buffer.feed(chunk):

            line = _ANSI_PATTERN.sub(
                "",
                event.text,
            ).strip()

            if not line:
                continue

            #
            # Progress line (Ninja/CMake terminal output)
            #

            if event.type is LineEventType.CARRIAGE_RETURN:

                if _update_progress(
                    bar,
                    line,
                ):
                    continue

            #
            # Normal output
            #

            stdout.append(line)

            logger.info("%s", line)

    #
    # Flush remaining bytes
    #

    for event in buffer.flush():

        line = _ANSI_PATTERN.sub(
            "",
            event.text,
        ).strip()

        if not line:
            continue

        stdout.append(line)

        logger.info("%s", line)

    os.close(master_fd)

    return (
        "\n".join(stdout),
        "",
    )

def _stream_pipe(
    process: subprocess.Popen[str],
    *,
    bar: tqdm,
) -> tuple[str, str]:

    stdout: list[str] = []

    assert process.stdout is not None

    while True:

        line = process.stdout.readline()

        if not line:

            if process.poll() is not None:
                break

            continue

        line = line.rstrip()

        stdout.append(line)

        logger.info("LINE = %r", line)

        if not _update_progress(
            bar,
            line,
        ):
            logger.info("%s", line)

    return (
        "\n".join(stdout),
        "",
    )


# ----------------------------------------------------------------------
# Execute
# ----------------------------------------------------------------------


def _run_capture(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
) -> ProcessResult:

    start = time.perf_counter()

    try:

        completed = subprocess.run(
            command,
            cwd=str(cwd) if cwd else None,
            env=dict(env) if env else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
        )

        return _finish_process(
            exit_code=completed.returncode,
            stdout=completed.stdout,
            stderr=completed.stderr,
            start_time=start,
        )

    except subprocess.TimeoutExpired as exc:

        elapsed = time.perf_counter() - start

        logger.error("Timeout after %.3fs", elapsed)

        return ProcessResult(
            success=False,
            exit_code=-1,
            stdout=exc.stdout or "",
            stderr=exc.stderr or "Process timeout.",
            elapsed_time=elapsed,
        )


def _run_progress_pipe(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
) -> ProcessResult:

    start = time.perf_counter()

    process = _create_process_pipe(
        command,
        cwd=cwd,
        env=env,
    )

    bar = _create_progress_bar()

    try:

        stdout, stderr = _stream_pipe(
            process,
            bar=bar,
        )

        exit_code = process.wait(timeout=timeout)

        return _finish_process(
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            start_time=start,
            bar=bar,
        )

    except subprocess.TimeoutExpired:

        return _timeout_result(
            start_time=start,
            process=process,
            bar=bar,
        )

    except KeyboardInterrupt:

        process.kill()

        try:
            process.wait(timeout=1)
        except Exception:
            pass

        bar.close()

        raise

def _run_progress_pty(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
) -> ProcessResult:

    start = time.perf_counter()

    process, master_fd = _create_process_pty(
        command,
        cwd=cwd,
        env=env,
    )

    bar = _create_progress_bar()

    try:

        stdout, stderr = _stream_pty(
            master_fd,
            bar=bar,
        )

        exit_code = process.wait(timeout=timeout)

        return _finish_process(
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            start_time=start,
            bar=bar,
        )

    except subprocess.TimeoutExpired:

        return _timeout_result(
            start_time=start,
            process=process,
            bar=bar,
        )

    except KeyboardInterrupt:

        process.kill()

        try:
            process.wait(timeout=1)
        except Exception:
            pass

        try:
            os.close(master_fd)
        except OSError:
            pass

        bar.close()

        raise

def _run_progress(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
) -> ProcessResult:

    if os.name == "nt":

        return _run_progress_pipe(
            command,
            cwd=cwd,
            env=env,
            timeout=timeout,
        )

    return _run_progress_pty(
        command,
        cwd=cwd,
        env=env,
        timeout=timeout,
    )


def run_process(
    command: list[str],
    *,
    cwd: str | Path | None = None,
    env: Mapping[str, str] | None = None,
    timeout: float | None = None,
    progress: bool = False,
) -> ProcessResult:

    logger.info("Command : %s", " ".join(command))
    logger.info("Working : %s", cwd if cwd else Path.cwd())

    if progress:

        return _run_progress(
            command,
            cwd=cwd,
            env=env,
            timeout=timeout,
        )

    return _run_capture(
        command,
        cwd=cwd,
        env=env,
        timeout=timeout,
    )