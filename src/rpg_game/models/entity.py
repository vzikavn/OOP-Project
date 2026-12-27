"""Lớp cơ sở trừu tượng Character cho mọi thực thể tham chiến (TV1 phụ trách)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import TYPE_CHECKING, ClassVar

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.models.skills import Skill


class Character(ABC):
    """Lớp trừu tượng gốc cho PlayerCharacter và Enemy (Checklist 04, 05, 07, 08).

    TODO (TV1 - Mốc 2):
    - Bổ sung danh sách hiệu ứng trạng thái (_effects) kèm defensive copy và tick_effects().
    - Bổ sung to_dict() / @classmethod from_dict() đồng bộ lưu/tải JSON.
    """

    total_entities: ClassVar[int] = 0  # Checklist 04: thuộc tính lớp

    def __init__(
        self,
        name: str,
        base_stats: Stats,
        skills: Sequence[Skill] | None = None,
    ) -> None:
        if not name.strip():
            raise ValueError("Tên thực thể không được để trống.")
        if base_stats.max_hp <= 0:
            raise ValueError("max_hp phải lớn hơn 0.")
        if base_stats.max_mp < 0:
            raise ValueError("max_mp không được âm.")

        self._name = name
        self._base_stats = base_stats
        self._hp = base_stats.max_hp
        self._mp = base_stats.max_mp
        # Checklist 04: sao chép phòng thủ danh sách kỹ năng đầu vào
        self._skills: list[Skill] = list(skills) if skills is not None else []
        Character.total_entities += 1

    @property
    def name(self) -> str:
        return self._name

    @property
    def base_stats(self) -> Stats:
        """Trả về bộ chỉ số gốc bất biến của thực thể."""
        return self._base_stats

    @property
    def hp(self) -> int:
        return self._hp

    @hp.setter
    def hp(self, value: int) -> None:
        """Đảm bảo bất biến 0 <= hp <= max_hp (Checklist 05)."""
        self._hp = max(0, min(value, self.effective_stats.max_hp))

    @property
    def mp(self) -> int:
        return self._mp

    @mp.setter
    def mp(self, value: int) -> None:
        """Đảm bảo bất biến 0 <= mp <= max_mp (Checklist 05)."""
        self._mp = max(0, min(value, self.effective_stats.max_mp))

    @property
    def is_alive(self) -> bool:
        return self._hp > 0

    @property
    def effective_stats(self) -> Stats:
        """Trả về chỉ số hiện tại (lớp con có thể ghi đè để cộng thêm trang bị/hiệu ứng)."""
        return self._base_stats

    @property
    def skills(self) -> list[Skill]:
        """Trả về bản sao phòng thủ danh sách kỹ năng (Checklist 04)."""
        return self._skills.copy()

    def add_skill(self, skill: Skill) -> None:
        """Thêm kỹ năng mới nếu chưa tồn tại trong danh sách."""
        if skill not in self._skills:
            self._skills.append(skill)

    def spend_mp(self, amount: int) -> None:
        """Tiêu hao MP và kiểm tra đủ năng lượng."""
        if amount < 0:
            raise ValueError("Lượng MP tiêu hao không được âm.")
        if amount > self._mp:
            raise InvalidActionError(f"{self._name} không đủ MP.")
        self._mp -= amount

    def take_damage(self, amount: int) -> int:
        """Nhận sát thương và trả về lượng HP thực tế bị mất."""
        if amount < 0:
            raise ValueError("Sát thương nhận vào không được âm.")
        old_hp = self._hp
        self.hp = self._hp - amount
        return old_hp - self._hp

    def heal(self, amount: int) -> int:
        """Hồi phục HP và trả về lượng HP thực tế được hồi."""
        if amount < 0:
            raise ValueError("Lượng hồi phục không được âm.")
        if not self.is_alive:
            return 0
        old_hp = self._hp
        self.hp = self._hp + amount
        return self._hp - old_hp

    def use_skill(self, skill: Skill, target: Character) -> int:
        """Sử dụng kỹ năng có sẵn lên mục tiêu."""
        if skill not in self._skills:
            raise InvalidActionError(f"{self._name} không sở hữu kỹ năng {skill.name}.")
        return skill.use(self, target)

    @abstractmethod
    def describe_role(self) -> str:
        """Mô tả vai trò thực thể (abstractmethod để lớp con bắt buộc cài đặt)."""

    def __str__(self) -> str:
        stats = self.effective_stats
        return (
            f"{self._name} ({self.describe_role()}) - "
            f"HP: {self._hp}/{stats.max_hp}, MP: {self._mp}/{stats.max_mp}"
        )

    def __repr__(self) -> str:
        stats = self.effective_stats
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"hp={self._hp}/{stats.max_hp}, mp={self._mp}/{stats.max_mp})"
        )
