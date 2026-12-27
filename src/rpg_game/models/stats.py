"""Định nghĩa chỉ số bất biến cho nhân vật, quái vật và trang bị (TV1 phụ trách)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class Stats:
    """Bộ chỉ số cơ bản bất biến (Checklist 05 - frozen dataclass)."""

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

    def to_dict(self) -> dict[str, int]:
        """Tuần tự hóa bộ chỉ số sang dictionary JSON."""
        return {
            "max_hp": self.max_hp,
            "max_mp": self.max_mp,
            "attack": self.attack,
            "defense": self.defense,
            "speed": self.speed,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Stats:
        """Khôi phục bộ chỉ số từ dictionary JSON."""
        return cls(
            max_hp=int(data["max_hp"]),
            max_mp=int(data["max_mp"]),
            attack=int(data["attack"]),
            defense=int(data["defense"]),
            speed=int(data["speed"]),
        )
