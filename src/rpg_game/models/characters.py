"""PlayerCharacter (ABC) và các lớp nhân vật cụ thể (TV1 phụ trách).

TODO (TV1 - Chức năng 1, Checklist 04, 05, 07, 08):
- Cài đặt các lớp con kế thừa cấp 2: Warrior, Mage, Archer (gọi super().__init__
  và ghi đè các phương thức trừu tượng).
- Bổ sung to_dict() / @classmethod from_dict() đồng bộ với Character khi hoàn thiện lưu/tải JSON.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats


class PlayerCharacter(Character, ABC):
    MIN_INSANITY: ClassVar[float] = 0.0
    MAX_INSANITY: ClassVar[float] = 100.0

    def __init__(
        self,
        name: str,
        base_stats: Stats,
        base_insanity: float = 0.0,
    ) -> None:
        super().__init__(name=name, base_stats=base_stats)
        if not (self.MIN_INSANITY <= base_insanity <= self.MAX_INSANITY):
            raise ValueError(
                f"base_insanity phải nằm trong khoảng "
                f"[{self.MIN_INSANITY}, {self.MAX_INSANITY}]."
            )
        self._base_insanity: float = float(base_insanity)
        self._insanity: float = float(base_insanity)

    @property
    def base_insanity(self) -> float:
        """Trả về mức insanity nền của nhân vật."""
        return self._base_insanity

    @property
    def insanity(self) -> float:
        """Trả về mức insanity hiện tại."""
        return self._insanity

    @insanity.setter
    def insanity(self, value: float) -> None:
        """Đảm bảo bất biến 0.0 <= insanity <= 100.0 (Checklist 05)."""
        self._insanity = max(self.MIN_INSANITY, min(float(value), self.MAX_INSANITY))

    def reset_insanity(self) -> None:
        """Đưa insanity hiện tại về lại mức nền."""
        self._insanity = self._base_insanity

    @abstractmethod
    def update_insanity(self) -> None:
        """Cập nhật mức độ điên loạn theo diễn biến lượt/trận đấu."""

    @abstractmethod
    def calculate_damage(self) -> int:
        """Tính sát thương đầu ra dựa trên chỉ số và trạng thái insanity."""

    @abstractmethod
    def calculate_received_damage(self) -> int:
        """Tính sát thương nhận vào sau khi áp dụng phòng thủ và insanity."""

    def __repr__(self) -> str:
        max_hp = self.effective_stats.max_hp
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"hp={self._hp}/{max_hp}, insanity={self._insanity:.1f})"
        )
