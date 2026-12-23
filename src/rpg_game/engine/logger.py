from __future__ import annotations

from types import TracebackType
from typing import TextIO


class BattleLogger:
    """Manage the logger and output to .txt file"""

    def __init__(self, filepath: str = "battle_log.txt") -> None:
        self._filepath = filepath
        self._file: TextIO | None = None
        self._entries: list[str] = []

    @property
    def entries(self) -> list[str]:
        """Return all battle logs."""
        return list(self._entries)

    def __enter__(self) -> BattleLogger:
        self._file = open(self._filepath, "w", encoding="utf-8")
        self.log("=== Battle started ===")
        return self

    def log(self, message: str) -> None:
        """Write a log mesage."""
        self._entries.append(message)
        if self._file is not None:
            self._file.write(f"{message}\n")

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.log("=== Battle ended ===")
        if self._file is not None:
            self._file.close()
            self._file = None

    def __repr__(self) -> str:
        return f"BattleLogger(filepath={self._filepath!r}, entries={len(self._entries)})"