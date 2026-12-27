"""Định nghĩa kỹ năng cơ bản cho nhân vật và quái vật (TV1 - Mốc 1)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import Element

if TYPE_CHECKING:
    from rpg_game.models.entity import Character


class Skill:
    """Kỹ năng chiến đấu tiêu hao MP và gây sát thương theo hệ số (Checklist 02, 05, 06)."""

    def __init__(
        self,
        name: str,
        mana_cost: int,
        multiplier: float,
        damage_type: Element = Element.PHYSICAL,
    ) -> None:
        if not name.strip():
            raise ValueError("Tên kỹ năng không được để trống.")
        if mana_cost < 0:
            raise ValueError("mana_cost không được âm.")
        if multiplier <= 0:
            raise ValueError("multiplier phải lớn hơn 0.")
        if not isinstance(damage_type, Element):
            raise TypeError("damage_type phải thuộc enum Element.")

        self._name = name
        self._mana_cost = mana_cost
        self._multiplier = float(multiplier)
        self._damage_type = damage_type

    @property
    def name(self) -> str:
        """Tên kỹ năng."""
        return self._name

    @property
    def mana_cost(self) -> int:
        """Lượng MP tiêu hao mỗi lần thi triển."""
        return self._mana_cost

    @property
    def multiplier(self) -> float:
        """Hệ số nhân sát thương theo chỉ số tấn công."""
        return self._multiplier

    @property
    def damage_type(self) -> Element:
        """Thuộc tính nguyên tố của sát thương."""
        return self._damage_type

    def can_use(self, user: Character) -> bool:
        """Kiểm tra người dùng còn sống và đủ MP để thi triển."""
        return user.is_alive and user.mp >= self._mana_cost

    def use(self, user: Character, target: Character) -> int:
        """Thi triển kỹ năng từ ``user`` lên ``target`` và trả về sát thương gây ra."""
        if not user.is_alive:
            raise InvalidActionError(f"{user.name} đã gục, không thể dùng kỹ năng.")
        if not target.is_alive:
            raise InvalidActionError(f"Mục tiêu {target.name} đã gục.")
        if user.mp < self._mana_cost:
            raise InvalidActionError(f"{user.name} không đủ MP để dùng {self._name}.")

        user.spend_mp(self._mana_cost)
        raw_damage = round(user.effective_stats.attack * self._multiplier)
        mitigated = max(1, raw_damage - target.effective_stats.defense // 2)
        return target.take_damage(mitigated)

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa kỹ năng sang dictionary JSON."""
        return {
            "name": self._name,
            "mana_cost": self._mana_cost,
            "multiplier": self._multiplier,
            "damage_type": self._damage_type.value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Skill:
        """Khôi phục kỹ năng từ dictionary JSON."""
        return cls(
            name=str(data["name"]),
            mana_cost=int(data["mana_cost"]),
            multiplier=float(data["multiplier"]),
            damage_type=Element(str(data.get("damage_type", Element.PHYSICAL.value))),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Skill):
            return NotImplemented
        return (
            self._name,
            self._mana_cost,
            self._multiplier,
            self._damage_type,
        ) == (
            other._name,
            other._mana_cost,
            other._multiplier,
            other._damage_type,
        )

    def __hash__(self) -> int:
        return hash((self._name, self._mana_cost, self._multiplier, self._damage_type))

    def __str__(self) -> str:
        return (
            f"{self._name} ({self._damage_type.value}, "
            f"MP: {self._mana_cost}, x{self._multiplier})"
        )

    def __repr__(self) -> str:
        return (
            f"Skill(name={self._name!r}, mana_cost={self._mana_cost}, "
            f"multiplier={self._multiplier}, damage_type={self._damage_type!r})"
        )
