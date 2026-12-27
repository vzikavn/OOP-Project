"""PlayerCharacter (ABC) và 3 lớp nhân vật cụ thể (TV1 - Mốc 1).

TODO (TV1 - Mốc 2):
- Bổ sung to_dict() / @classmethod from_dict() đồng bộ với Character khi lưu/tải JSON.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import ClassVar

from rpg_game.enums import Element
from rpg_game.models.entity import Character
from rpg_game.models.skills import Skill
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
        skills: Sequence[Skill] | None = None,
    ) -> None:
        super().__init__(name=name, base_stats=base_stats, skills=skills)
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
        """Tính mức giảm sát thương / phòng thủ hiệu quả dựa trên chỉ số và sanity."""

    def __repr__(self) -> str:
        stats = self.effective_stats
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"hp={self._hp}/{stats.max_hp}, mp={self._mp}/{stats.max_mp}, "
            f"sanity={self._sanity:.1f})"
        )


class ExiledKnight(PlayerCharacter):
    """Hiệp sĩ lưu đày: HP và phòng thủ cao, bứt phá sát thương khi sanity thấp."""

    DEFAULT_STATS: ClassVar[Stats] = Stats(
        max_hp=140,
        max_mp=40,
        attack=22,
        defense=16,
        speed=12,
    )
    DEFAULT_SANITY: ClassVar[float] = 80.0

    def __init__(
        self,
        name: str,
        base_stats: Stats | None = None,
        base_sanity: float = DEFAULT_SANITY,
        skills: Sequence[Skill] | None = None,
    ) -> None:
        default_skills = (
            Skill("Holy Slash", mana_cost=10, multiplier=1.5, damage_type=Element.HOLY),
            Skill("Charging Slash", mana_cost=15, multiplier=1.9, damage_type=Element.PHYSICAL),
        )
        super().__init__(
            name=name,
            base_stats=base_stats if base_stats is not None else self.DEFAULT_STATS,
            base_sanity=base_sanity,
            skills=skills if skills is not None else default_skills,
        )

    def describe_role(self) -> str:
        return "ExiledKnight - Đấu sĩ tiên phong bền bỉ"

    def update_sanity(self) -> None:
        if self._hp < self.effective_stats.max_hp * 0.5:
            self.sanity = self._sanity - 8.0
        else:
            self.sanity = self._sanity + 3.0

    def calculate_damage(self) -> int:
        multiplier = 1.25 if self._sanity < 50.0 else 1.0
        return max(1, round(self.effective_stats.attack * multiplier))

    def calculate_received_damage(self) -> int:
        return max(1, self.effective_stats.defense)


class DarkMage(PlayerCharacter):
    """Pháp sư hắc ám: MP dồi dào, sanity càng giảm sát thương phép càng tăng."""

    DEFAULT_STATS: ClassVar[Stats] = Stats(
        max_hp=90,
        max_mp=100,
        attack=28,
        defense=8,
        speed=14,
    )
    DEFAULT_SANITY: ClassVar[float] = 70.0

    def __init__(
        self,
        name: str,
        base_stats: Stats | None = None,
        base_sanity: float = DEFAULT_SANITY,
        skills: Sequence[Skill] | None = None,
    ) -> None:
        default_skills = (
            Skill("Dark Orb", mana_cost=15, multiplier=1.8, damage_type=Element.DARK),
            Skill("Curse Upon Thee", mana_cost=22, multiplier=2.2, damage_type=Element.CURSE),
        )
        super().__init__(
            name=name,
            base_stats=base_stats if base_stats is not None else self.DEFAULT_STATS,
            base_sanity=base_sanity,
            skills=skills if skills is not None else default_skills,
        )

    def describe_role(self) -> str:
        return "DarkMage - Pháp sư hắc ám sát thương phép cao"

    def update_sanity(self) -> None:
        self.sanity = self._sanity - 10.0

    def calculate_damage(self) -> int:
        madness_bonus = 1.0 + (self.MAX_SANITY - self._sanity) / 200.0
        return max(1, round(self.effective_stats.attack * madness_bonus))

    def calculate_received_damage(self) -> int:
        mana_shield = 2 if self._mp >= 20 else 0
        return max(1, self.effective_stats.defense + mana_shield)


class Assassin(PlayerCharacter):
    """Sát thủ: tốc độ vượt trội, chuyển hóa tốc độ thành sát thương và né tránh."""

    DEFAULT_STATS: ClassVar[Stats] = Stats(
        max_hp=100,
        max_mp=50,
        attack=26,
        defense=10,
        speed=22,
    )
    DEFAULT_SANITY: ClassVar[float] = 90.0

    def __init__(
        self,
        name: str,
        base_stats: Stats | None = None,
        base_sanity: float = DEFAULT_SANITY,
        skills: Sequence[Skill] | None = None,
    ) -> None:
        default_skills = (
            Skill("Poisonous Way", mana_cost=12, multiplier=1.6, damage_type=Element.CURSE),
            Skill("Shadow Strike", mana_cost=18, multiplier=2.1, damage_type=Element.DARK),
        )
        super().__init__(
            name=name,
            base_stats=base_stats if base_stats is not None else self.DEFAULT_STATS,
            base_sanity=base_sanity,
            skills=skills if skills is not None else default_skills,
        )

    def describe_role(self) -> str:
        return "Assassin - Sát thủ tốc độ cao, dồn sát thương"

    def update_sanity(self) -> None:
        self.sanity = self._sanity - 5.0

    def calculate_damage(self) -> int:
        speed_bonus = self.effective_stats.speed // 5
        return max(1, self.effective_stats.attack + speed_bonus)

    def calculate_received_damage(self) -> int:
        evasion_mitigation = self.effective_stats.speed // 10
        return max(1, self.effective_stats.defense + evasion_mitigation)
