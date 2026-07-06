from __future__ import annotations

from dataclasses import dataclass
from enum import Enum, auto


class LineEventType(Enum):
    LINE = auto()
    CARRIAGE_RETURN = auto()


@dataclass(slots=True)
class LineEvent:
    type: LineEventType
    text: str


class LineBuffer:

    def __init__(
        self,
        *,
        encoding: str = "utf-8",
        errors: str = "replace",
    ) -> None:

        self._encoding = encoding
        self._errors = errors

        self._buffer = bytearray()

    def feed(
        self,
        chunk: bytes,
    ) -> list[LineEvent]:

        self._buffer.extend(chunk)

        events: list[LineEvent] = []

        start = 0
        i = 0

        while i < len(self._buffer):

            ch = self._buffer[i]

            #
            # LF
            #

            if ch == 0x0A:

                raw = bytes(self._buffer[start:i])

                events.append(
                    LineEvent(
                        type=LineEventType.LINE,
                        text=raw.decode(
                            self._encoding,
                            errors=self._errors,
                        ),
                    )
                )

                start = i + 1

            #
            # CR
            #

            elif ch == 0x0D:

                raw = bytes(self._buffer[start:i])

                events.append(
                    LineEvent(
                        type=LineEventType.CARRIAGE_RETURN,
                        text=raw.decode(
                            self._encoding,
                            errors=self._errors,
                        ),
                    )
                )

                #
                # CRLF
                #

                if (
                    i + 1 < len(self._buffer)
                    and self._buffer[i + 1] == 0x0A
                ):
                    i += 1

                start = i + 1

            i += 1

        if start:

            del self._buffer[:start]

        return events

    def flush(
        self,
    ) -> list[LineEvent]:

        if not self._buffer:
            return []

        event = LineEvent(
            type=LineEventType.LINE,
            text=self._buffer.decode(
                self._encoding,
                errors=self._errors,
            ),
        )

        self._buffer.clear()

        return [event]

    def clear(self) -> None:

        self._buffer.clear()