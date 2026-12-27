"""Hệ thống hiệu ứng trạng thái nhiều lượt (TV1 - Chức năng 6, Checklist 04, 08)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING, Any, ClassVar

from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.models.entity import Character


class StatusEffect(ABC):
    """Lớp cơ sở trừu tượng cho mọi hiệu ứng trạng thái kéo dài nhiều lượt."""

    _REGISTRY: ClassVar[dict[str, type[StatusEffect]]] = {}

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        StatusEffect._REGISTRY[cls.__name__] = cls

    def __init__(self, name: str, duration: int, effect_value: float = 0.0) -> None:
        if not name.strip():
            raise ValueError("Tên hiệu ứng không được để trống.")
        if duration < 1:
            raise ValueError("duration phải lớn hơn hoặc bằng 1.")

        self._name = name
        self._duration = duration
        self._remaining_turns = duration
        self._effect_value = float(effect_value)

    @property
    def name(self) -> str:
        """Tên hiệu ứng."""
        return self._name

    @property
    def duration(self) -> int:
        """Thời lượng ban đầu (số lượt)."""
        return self._duration

    @property
    def remaining_turns(self) -> int:
        """Số lượt hiệu lực còn lại."""
        return self._remaining_turns

    @property
    def effect_value(self) -> float:
        """Giá trị cường độ hiệu ứng."""
        return self._effect_value

    @property
    def prevents_action(self) -> bool:
        """Cho biết hiệu ứng có làm mục tiêu mất lượt hay không."""
        return False

    @property
    def is_expired(self) -> bool:
        """Cho biết hiệu ứng đã hết hạn hay chưa."""
        return self._remaining_turns <= 0

    def stat_modifier(self) -> Stats:
        """Chỉ số cộng/trừ tạm thời trong khi hiệu ứng còn hoạt động."""
        return Stats(0, 0, 0, 0, 0)

    def clone(self) -> StatusEffect:
        """Tạo bản sao độc lập (defensive copy) khi áp dụng từ template vật phẩm."""
        copied = type(self)(
            name=self._name,
            duration=self._duration,
            effect_value=self._effect_value,
        )
        copied._remaining_turns = self._remaining_turns
        return copied

    def apply_effect(self, target: Character) -> None:
        """Áp dụng bản sao hiệu ứng lên mục tiêu (tương thích StatusEffectLike)."""
        target.apply_status(self.clone())

    @abstractmethod
    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        """Xử lý hiệu ứng ở đầu lượt của mục tiêu."""

    def on_turn_end(self, target: Character, battle: object | None = None) -> None:
        """Giảm thời lượng ở cuối lượt và kích hoạt on_expire nếu hết hạn."""
        if self._remaining_turns > 0:
            self._remaining_turns -= 1
        if self.is_expired:
            self.on_expire(target, battle)

    def on_expire(self, target: Character, battle: object | None = None) -> None:
        """Hook dọn dẹp hoặc kích hoạt khi hiệu ứng hết hạn."""
        _ = (target, battle)

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa hiệu ứng sang dictionary để lưu JSON."""
        return {
            "type": type(self).__name__,
            "name": self._name,
            "duration": self._duration,
            "remaining_turns": self._remaining_turns,
            "effect_value": self._effect_value,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> StatusEffect:
        """Khôi phục đúng lớp hiệu ứng từ dictionary JSON."""
        if cls is StatusEffect:
            effect_type = str(data["type"])
            target_cls = cls._REGISTRY.get(effect_type)
            if target_cls is None:
                raise ValueError(f"Loại StatusEffect không hợp lệ: {effect_type!r}.")
            return target_cls._from_dict_fields(data)
        return cls._from_dict_fields(data)

    @classmethod
    def _from_dict_fields(cls, data: dict[str, Any]) -> StatusEffect:
        instance = cls(
            name=str(data["name"]),
            duration=int(data["duration"]),
            effect_value=float(data.get("effect_value", 0.0)),
        )
        remaining = int(data.get("remaining_turns", instance._duration))
        instance._remaining_turns = max(0, min(remaining, instance._duration))
        return instance

    def __str__(self) -> str:
        return f"{self._name} ({self._remaining_turns}/{self._duration} lượt)"

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"duration={self._duration}, remaining={self._remaining_turns}, "
            f"effect_value={self._effect_value})"
        )


class PoisonEffect(StatusEffect):
    """Hiệu ứng trúng độc: gây sát thương cố định mỗi đầu lượt."""

    def __init__(
        self,
        name: str = "Poison",
        duration: int = 3,
        effect_value: float = 10.0,
    ) -> None:
        if effect_value < 0:
            raise ValueError("Sát thương độc không được âm.")
        super().__init__(name=name, duration=duration, effect_value=effect_value)

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = battle
        if not self.is_expired and target.is_alive:
            target.take_damage(max(1, round(self._effect_value)))


class StunEffect(StatusEffect):
    """Hiệu ứng choáng: làm mục tiêu mất lượt hành động khi còn hiệu lực."""

    def __init__(
        self,
        name: str = "Stun",
        duration: int = 1,
        effect_value: float = 0.0,
    ) -> None:
        super().__init__(name=name, duration=duration, effect_value=effect_value)

    @property
    def prevents_action(self) -> bool:
        return not self.is_expired

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = (target, battle)


class RegenerationEffect(StatusEffect):
    """Hiệu ứng hồi phục: hồi HP cho mục tiêu ở đầu mỗi lượt."""

    def __init__(
        self,
        name: str = "Regeneration",
        duration: int = 3,
        effect_value: float = 12.0,
    ) -> None:
        if effect_value < 0:
            raise ValueError("Lượng hồi phục không được âm.")
        super().__init__(name=name, duration=duration, effect_value=effect_value)

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = battle
        if not self.is_expired and target.is_alive:
            target.heal(max(1, round(self._effect_value)))


class DefenseBoostEffect(StatusEffect):
    """Hiệu ứng tăng phòng thủ tạm thời trong thời gian hiệu lực."""

    def __init__(
        self,
        name: str = "Defense Boost",
        duration: int = 3,
        effect_value: float = 5.0,
    ) -> None:
        if effect_value < 0:
            raise ValueError("Giá trị tăng phòng thủ không được âm.")
        super().__init__(name=name, duration=duration, effect_value=effect_value)

    def stat_modifier(self) -> Stats:
        if self.is_expired:
            return Stats(0, 0, 0, 0, 0)
        return Stats(0, 0, 0, round(self._effect_value), 0)

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = (target, battle)


class DelayedDeathCurse(StatusEffect):
    """Lời nguyền tử thần: kết liễu mục tiêu khi đếm ngược hết hạn."""

    def __init__(
        self,
        name: str = "Delayed Death Curse",
        duration: int = 3,
        effect_value: float = 0.0,
    ) -> None:
        super().__init__(name=name, duration=duration, effect_value=effect_value)

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = (target, battle)

    def on_expire(self, target: Character, battle: object | None = None) -> None:
        _ = battle
        if target.is_alive:
            target.take_damage(target.hp)


class BetrayalGrowth(StatusEffect):
    """Hiệu ứng cuồng hóa: tăng chỉ số tấn công tích lũy qua mỗi lượt."""

    def __init__(
        self,
        name: str = "Betrayal Growth",
        duration: int = 4,
        effect_value: float = 4.0,
    ) -> None:
        if effect_value < 0:
            raise ValueError("Giá trị tăng trưởng không được âm.")
        super().__init__(name=name, duration=duration, effect_value=effect_value)
        self._stacks: int = 0

    def stat_modifier(self) -> Stats:
        if self.is_expired or self._stacks == 0:
            return Stats(0, 0, 0, 0, 0)
        return Stats(0, 0, round(self._effect_value * self._stacks), 0, 0)

    def on_turn_start(self, target: Character, battle: object | None = None) -> None:
        _ = (target, battle)
        if not self.is_expired:
            self._stacks += 1

    def clone(self) -> BetrayalGrowth:
        copied = BetrayalGrowth(
            name=self._name,
            duration=self._duration,
            effect_value=self._effect_value,
        )
        copied._remaining_turns = self._remaining_turns
        copied._stacks = self._stacks
        return copied

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["stacks"] = self._stacks
        return data

    @classmethod
    def _from_dict_fields(cls, data: dict[str, Any]) -> BetrayalGrowth:
        instance = cls(
            name=str(data["name"]),
            duration=int(data["duration"]),
            effect_value=float(data.get("effect_value", 4.0)),
        )
        remaining = int(data.get("remaining_turns", instance._duration))
        instance._remaining_turns = max(0, min(remaining, instance._duration))
        instance._stacks = max(0, int(data.get("stacks", 0)))
        return instance


# Alias khớp tên trong docs/diagrams/ClassDiagram.puml
Poison = PoisonEffect
Stun = StunEffect
DefenseBoost = DefenseBoostEffect
StatusEffect._REGISTRY["Poison"] = PoisonEffect
StatusEffect._REGISTRY["Stun"] = StunEffect
StatusEffect._REGISTRY["DefenseBoost"] = DefenseBoostEffect
