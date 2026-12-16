"""Định nghĩa chỉ số bất biến cho nhân vật, quái vật và trang bị (TV1 phụ trách)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Stats:
    """Bộ chỉ số cơ bản bất biến (Checklist 05 - frozen dataclass).

    TODO (TV1 & TV2):
    - Kiểm tra bất biến trong __post_init__ nếu cần.
    - Mở rộng toán tử số học __add__ (Checklist 06) khi trang bị hoặc áp dụng buff.
    """

    max_hp: int
    max_mp: int
    attack: int
    defense: int
    speed: int

    def __add__(self, other: Stats) -> Stats:
        """Cộng hai bộ chỉ số (dùng khi trang bị vũ khí/giáp hoặc buff)."""
        if not isinstance(other, Stats):
            return NotImplemented
        return Stats(
            max_hp=self.max_hp + other.max_hp,
            max_mp=self.max_mp + other.max_mp,
            attack=self.attack + other.attack,
            defense=self.defense + other.defense,
            speed=self.speed + other.speed,
        )
