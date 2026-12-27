"""PlayerCharacter (ABC), 3 lớp nhân vật lõi và 2 lớp kết hợp Mixin (TV1)."""

from __future__ import annotations

import inspect
from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import Any, ClassVar

from rpg_game.enums import Element
from rpg_game.models.abilities import Ability
from rpg_game.models.effects import StatusEffect
from rpg_game.models.entity import Character
from rpg_game.models.mixins import FlyableMixin, HealableMixin
from rpg_game.models.skills import Skill
from rpg_game.models.stats import Stats


class PlayerCharacter(Character, ABC):
    """Lớp cơ sở trừu tượng cho các nhân vật do người chơi điều khiển (Checklist 07, 08).

    Bổ sung cơ chế dark fantasy ``sanity`` (tinh thần) trong khoảng [0.0, 100.0]
    cùng các phương thức trừu tượng để từng lớp nhân vật cụ thể tùy biến.
    """

    MIN_SANITY: ClassVar[float] = 0.0
    MAX_SANITY: ClassVar[float] = 100.0
    _REGISTRY: ClassVar[dict[str, type[PlayerCharacter]]] = {}

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if not inspect.isabstract(cls):
            PlayerCharacter._REGISTRY[cls.__name__] = cls

    def __init__(
        self,
        name: str,
        base_stats: Stats,
        base_sanity: float = 100.0,
        skills: Sequence[Skill] | None = None,
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
    ) -> None:
        super().__init__(
            name=name,
            base_stats=base_stats,
            skills=skills,
            abilities=abilities,
            effects=effects,
        )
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

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa nhân vật người chơi sang dictionary JSON."""
        data = super().to_dict()
        data["base_sanity"] = self._base_sanity
        data["sanity"] = self._sanity
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> PlayerCharacter:
        """Khôi phục đúng lớp PlayerCharacter từ dictionary JSON."""
        char_type = str(data.get("type", ""))
        target_cls = cls._REGISTRY.get(char_type)
        if target_cls is None:
            raise ValueError(f"Loại PlayerCharacter không hợp lệ: {char_type!r}.")

        base_stats = Stats.from_dict(data["base_stats"])
        skills = [Skill.from_dict(item) for item in data.get("skills", [])]
        abilities = [Ability.from_dict(item) for item in data.get("abilities", [])]
        effects = [StatusEffect.from_dict(item) for item in data.get("effects", [])]
        base_sanity = float(data.get("base_sanity", 100.0))

        instance = target_cls(
            name=str(data["name"]),
            base_stats=base_stats,
            base_sanity=base_sanity,
            skills=skills,
            abilities=abilities,
            effects=effects,
        )
        instance.hp = int(data.get("hp", instance.effective_stats.max_hp))
        instance.mp = int(data.get("mp", instance.effective_stats.max_mp))
        instance.sanity = float(data.get("sanity", base_sanity))
        return instance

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
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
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
            abilities=abilities,
            effects=effects,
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
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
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
            abilities=abilities,
            effects=effects,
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
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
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
            abilities=abilities,
            effects=effects,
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


class Valkyrie(FlyableMixin, HealableMixin, PlayerCharacter):
    """Nữ thần chiến tranh: kết hợp khả năng bay né đòn và hồi phục cho đồng đội."""

    DEFAULT_STATS: ClassVar[Stats] = Stats(
        max_hp=120,
        max_mp=70,
        attack=24,
        defense=13,
        speed=19,
    )
    DEFAULT_SANITY: ClassVar[float] = 85.0

    def __init__(
        self,
        name: str,
        base_stats: Stats | None = None,
        base_sanity: float = DEFAULT_SANITY,
        skills: Sequence[Skill] | None = None,
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
    ) -> None:
        default_skills = (
            Skill("Sky Dive", mana_cost=14, multiplier=1.7, damage_type=Element.PHYSICAL),
            Skill("Divine Lance", mana_cost=20, multiplier=2.0, damage_type=Element.HOLY),
        )
        super().__init__(
            name=name,
            base_stats=base_stats if base_stats is not None else self.DEFAULT_STATS,
            base_sanity=base_sanity,
            skills=skills if skills is not None else default_skills,
            abilities=abilities,
            effects=effects,
        )

    def describe_role(self) -> str:
        return "Valkyrie - Chiến binh thiên giới (Bay & Hồi phục)"

    def update_sanity(self) -> None:
        if self._hp >= self.effective_stats.max_hp * 0.5:
            self.sanity = self._sanity + 2.0
        else:
            self.sanity = self._sanity - 4.0

    def calculate_damage(self) -> int:
        aerial_bonus = 2 if self.can_fly else 0
        return max(1, self.effective_stats.attack + aerial_bonus)

    def calculate_received_damage(self) -> int:
        multiplier = 1.0 + self.aerial_evasion_bonus()
        evasion_mitigation = round(self.effective_stats.defense * multiplier)
        return max(1, evasion_mitigation)


class PaladinAngel(FlyableMixin, HealableMixin, PlayerCharacter):
    """Thiên sứ hộ vệ: kết hợp khả năng bay và hỗ trợ hồi máu mạnh mẽ."""

    DEFAULT_STATS: ClassVar[Stats] = Stats(
        max_hp=135,
        max_mp=85,
        attack=20,
        defense=17,
        speed=15,
    )
    DEFAULT_SANITY: ClassVar[float] = 95.0

    def __init__(
        self,
        name: str,
        base_stats: Stats | None = None,
        base_sanity: float = DEFAULT_SANITY,
        skills: Sequence[Skill] | None = None,
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
    ) -> None:
        default_skills = (
            Skill("Sacred Judgement", mana_cost=14, multiplier=1.6, damage_type=Element.HOLY),
            Skill("Radiant Smite", mana_cost=18, multiplier=1.9, damage_type=Element.HOLY),
        )
        super().__init__(
            name=name,
            base_stats=base_stats if base_stats is not None else self.DEFAULT_STATS,
            base_sanity=base_sanity,
            skills=skills if skills is not None else default_skills,
            abilities=abilities,
            effects=effects,
        )

    def describe_role(self) -> str:
        return "PaladinAngel - Thiên sứ hộ vệ (Bay & Hồi phục)"

    def update_sanity(self) -> None:
        self.sanity = self._sanity - 3.0

    def calculate_damage(self) -> int:
        faith_bonus = 1.15 if self._sanity >= 60.0 else 1.0
        return max(1, round(self.effective_stats.attack * faith_bonus))

    def calculate_received_damage(self) -> int:
        holy_guard = round(self.effective_stats.defense * (1.0 + self.aerial_evasion_bonus()))
        return max(1, holy_guard)
