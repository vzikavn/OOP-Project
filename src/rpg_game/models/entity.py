"""Lớp cơ sở trừu tượng Entity cho mọi thực thể tham chiến (TV1 phụ trách)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import ClassVar

from rpg_game.models.stats import Stats


class Character(ABC):
    """Lớp trừu tượng gốc cho Character và Enemy (Checklist 07, 08).

    TODO (TV1):
    - Bổ sung quản lý _mp, danh sách hiệu ứng trạng thái (_effects) kèm defensive copy.
    - Bổ sung @classmethod from_dict() (Checklist 04).
    - Định nghĩa thêm các @abstractmethod cần thiết cho đa hình trong BattleEngine.
    """

    total_entities: ClassVar[int] = 0  # Checklist 04: thuộc tính lớp

    def __init__(self, name: str, base_stats: Stats) -> None:
        if not name.strip():
            raise ValueError("Tên thực thể không được để trống.")
        self._name = name
        self._base_stats = base_stats
        self._hp = base_stats.max_hp
        Character.total_entities += 1

    @property
    def name(self) -> str:
        return self._name

    @property
    def hp(self) -> int:
        return self._hp

    @hp.setter
    def hp(self, value: int) -> None:
        """Đảm bảo bất biến 0 <= hp <= max_hp (Checklist 05)."""
        self._hp = max(0, min(value, self.effective_stats.max_hp))

    @property
    def is_alive(self) -> bool:
        return self._hp > 0

    @property
    def effective_stats(self) -> Stats:
        """Trả về chỉ số hiện tại (lớp con có thể ghi đè để cộng thêm trang bị/hiệu ứng)."""
        return self._base_stats

    @abstractmethod
    def describe_role(self) -> str:
        """Mô tả vai trò thực thể (ví dụ abstractmethod để lớp con bắt buộc cài đặt)."""

    def __repr__(self) -> str:
        max_hp = self.effective_stats.max_hp
        return f"{type(self).__name__}(name={self._name!r}, hp={self._hp}/{max_hp})"
