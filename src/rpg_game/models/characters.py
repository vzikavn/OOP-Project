"""PlayerCharacter (ABC) và các lớp nhân vật cụ thể (TV1 phụ trách).

TODO (TV1 - Chức năng 1, Checklist 04, 05, 07, 08):
- Cài đặt các lớp con kế thừa cấp 2: ExiledKnight, DarkMage, Assassin (gọi super().__init__
  và ghi đè các phương thức trừu tượng).
- Bổ sung to_dict() / @classmethod from_dict() đồng bộ với Character khi hoàn thiện lưu/tải JSON.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats


class PlayerCharacter(Character, ABC):
    """Lớp cơ sở trừu tượng cho các nhân vật do người chơi điều khiển (Checklist 07, 08).

    Bổ sung cơ chế dark fantasy ``sanity`` (tinh thần) trong khoảng [0.0, 100.0]
    cùng các phương thức trừu tượng để từng lớp nhân vật cụ thể tùy biến.
    """

    MIN_SANITY: ClassVar[float] = 0.0
    MAX_SANITY: ClassVar[float] = 100.0

    def __init__(
        self,
        name: str,
        base_stats: Stats,
        base_sanity: float = 100.0,
    ) -> None:
        super().__init__(name=name, base_stats=base_stats)
        if not (self.MIN_SANITY <= base_sanity <= self.MAX_SANITY):
            raise ValueError(
                f"base_sanity phải nằm trong khoảng "
                f"[{self.MIN_SANITY}, {self.MAX_SANITY}]."
            )
        self._base_sanity: float = float(base_sanity)
        self._sanity: float = float(base_sanity)

    @property
    def base_sanity(self) -> float:
        """Trả về mức sanity nền của nhân vật."""
        return self._base_sanity

    @property
    def sanity(self) -> float:
        """Trả về mức sanity hiện tại."""
        return self._sanity

    @sanity.setter
    def sanity(self, value: float) -> None:
        """Đảm bảo bất biến 0.0 <= sanity <= 100.0 (Checklist 05)."""
        self._sanity = max(self.MIN_SANITY, min(float(value), self.MAX_SANITY))

    def reset_sanity(self) -> None:
        """Đưa sanity hiện tại về lại mức nền."""
        self._sanity = self._base_sanity

    @abstractmethod
    def update_sanity(self) -> None:
        """Cập nhật mức độ tinh thần theo diễn biến lượt/trận đấu."""

    @abstractmethod
    def calculate_damage(self) -> int:
        """Tính sát thương đầu ra dựa trên chỉ số và trạng thái sanity."""

    @abstractmethod
    def calculate_received_damage(self) -> int:
        """Tính sát thương nhận vào sau khi áp dụng phòng thủ và sanity."""

    def __repr__(self) -> str:
        max_hp = self.effective_stats.max_hp
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"hp={self._hp}/{max_hp}, sanity={self._sanity:.1f})"
        )
