"""Hệ thống nội tại bị động (Ability) cho nhân vật và quái vật (TV1)."""

from __future__ import annotations

import inspect
import random
from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, ClassVar, Protocol

from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.models.entity import Character


class DamageEventLike(Protocol):
    """Giao diện cấu trúc tối thiểu cho sự kiện sát thương dùng trong Ability."""

    attacker: Character | None
    defender: Character
    damage: float
    was_evaded: bool
    is_reflected: bool


def _non_ability_stats(character: Character) -> Stats:
    """Tính tổng chỉ số từ gốc + trang bị + hiệu ứng (tránh đệ quy effective_stats)."""
    total = character.base_stats
    for item in character.equipped_items.values():
        if item is not None:
            total = total + item.bonus_stats
    for effect in character.effects:
        total = total + effect.stat_modifier()
    return Stats(
        max_hp=max(1, total.max_hp),
        max_mp=max(0, total.max_mp),
        attack=max(0, total.attack),
        defense=max(0, total.defense),
        speed=max(0, total.speed),
    )


class Ability(ABC):
    """Lớp cơ sở trừu tượng cho mọi nội tại bị động (Checklist 02, 04, 08)."""

    _REGISTRY: ClassVar[dict[str, type[Ability]]] = {}

    def __init_subclass__(cls, **kwargs: object) -> None:
        super().__init_subclass__(**kwargs)
        if not inspect.isabstract(cls):
            Ability._REGISTRY[cls.__name__] = cls

    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Tên nội tại không được để trống.")
        self._name = name

    @property
    def name(self) -> str:
        """Tên nội tại."""
        return self._name

    @abstractmethod
    def describe(self) -> str:
        """Mô tả tác dụng của nội tại (bắt buộc lớp con cài đặt)."""

    def stat_modifier(self, character: Character) -> Stats:
        """Phần chỉ số cộng thêm động dựa trên trạng thái thực thể."""
        _ = character
        return Stats(0, 0, 0, 0, 0)

    def on_battle_start(self, battle: object | None = None) -> None:
        """Hook kích hoạt khi bắt đầu trận đấu."""
        _ = battle

    def on_turn_start(self, character: Character, battle: object | None = None) -> None:
        """Hook kích hoạt ở đầu lượt của thực thể."""
        _ = (character, battle)

    def on_basic_attack(self, event: DamageEventLike) -> None:
        """Hook kích hoạt khi thực thể thực hiện đòn đánh thường."""
        _ = event

    def on_take_damage(self, event: DamageEventLike) -> None:
        """Hook kích hoạt khi thực thể nhận sát thương."""
        _ = event

    def modify_evasion(self, event: DamageEventLike) -> bool:
        """Kiểm tra nội tại có giúp né tránh đòn đánh hay không."""
        _ = event
        return False

    def on_turn_end(self, character: Character, battle: object | None = None) -> None:
        """Hook kích hoạt ở cuối lượt của thực thể."""
        _ = (character, battle)

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa nội tại sang dictionary JSON."""
        return {
            "type": type(self).__name__,
            "name": self._name,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Ability:
        """Khôi phục đúng lớp nội tại từ dictionary JSON."""
        if cls is Ability:
            ability_type = str(data["type"])
            target_cls = cls._REGISTRY.get(ability_type)
            if target_cls is None:
                raise ValueError(f"Loại Ability không hợp lệ: {ability_type!r}.")
            return target_cls.from_dict(data)
        raise NotImplementedError(f"{cls.__name__} chưa cài đặt from_dict().")

    def __str__(self) -> str:
        return f"{self._name}: {self.describe()}"

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self._name!r})"


class LifeStealAttack(Ability):
    """Hồi HP theo tỷ lệ sát thương gây ra từ đòn đánh thường."""

    def __init__(
        self,
        lifesteal_rate: float = 0.3,
        name: str = "Life Steal",
    ) -> None:
        if not 0.0 < lifesteal_rate <= 1.0:
            raise ValueError("lifesteal_rate phải nằm trong khoảng (0.0, 1.0].")
        super().__init__(name)
        self._lifesteal_rate = float(lifesteal_rate)

    @property
    def lifesteal_rate(self) -> float:
        return self._lifesteal_rate

    def describe(self) -> str:
        return f"Hồi {self._lifesteal_rate * 100:.0f}% sát thương đòn đánh thường thành HP."

    def on_basic_attack(self, event: DamageEventLike) -> None:
        attacker = event.attacker
        if (
            attacker is not None
            and attacker.is_alive
            and not event.was_evaded
            and event.damage > 0
        ):
            heal_amount = max(1, round(event.damage * self._lifesteal_rate))
            attacker.heal(heal_amount)

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["lifesteal_rate"] = self._lifesteal_rate
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LifeStealAttack:
        return cls(
            lifesteal_rate=float(data.get("lifesteal_rate", 0.3)),
            name=str(data.get("name", "Life Steal")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, LifeStealAttack):
            return NotImplemented
        return (self._name, self._lifesteal_rate) == (other._name, other._lifesteal_rate)

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._lifesteal_rate))

    def __repr__(self) -> str:
        return (
            f"LifeStealAttack(lifesteal_rate={self._lifesteal_rate}, name={self._name!r})"
        )


class AutoRegeneration(Ability):
    """Tự động hồi một phần HP tối đa ở đầu mỗi lượt."""

    def __init__(
        self,
        heal_rate: float = 0.1,
        name: str = "Auto Regeneration",
    ) -> None:
        if not 0.0 < heal_rate <= 1.0:
            raise ValueError("heal_rate phải nằm trong khoảng (0.0, 1.0].")
        super().__init__(name)
        self._heal_rate = float(heal_rate)

    @property
    def heal_rate(self) -> float:
        return self._heal_rate

    def describe(self) -> str:
        return f"Hồi {self._heal_rate * 100:.0f}% HP tối đa vào đầu mỗi lượt."

    def on_turn_start(self, character: Character, battle: object | None = None) -> None:
        _ = battle
        if character.is_alive:
            heal_amount = max(1, round(character.effective_stats.max_hp * self._heal_rate))
            character.heal(heal_amount)

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["heal_rate"] = self._heal_rate
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> AutoRegeneration:
        return cls(
            heal_rate=float(data.get("heal_rate", 0.1)),
            name=str(data.get("name", "Auto Regeneration")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, AutoRegeneration):
            return NotImplemented
        return (self._name, self._heal_rate) == (other._name, other._heal_rate)

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._heal_rate))

    def __repr__(self) -> str:
        return f"AutoRegeneration(heal_rate={self._heal_rate}, name={self._name!r})"


class FrenzyAwakening(Ability):
    """Tăng mạnh tấn công khi tỷ lệ HP xuống dưới hoặc bằng ngưỡng kích hoạt."""

    def __init__(
        self,
        threshold: float = 0.5,
        atk_multiplier: float = 1.5,
        name: str = "Frenzy Awakening",
    ) -> None:
        if not 0.0 < threshold <= 1.0:
            raise ValueError("threshold phải nằm trong khoảng (0.0, 1.0].")
        if atk_multiplier < 1.0:
            raise ValueError("atk_multiplier phải lớn hơn hoặc bằng 1.0.")
        super().__init__(name)
        self._threshold = float(threshold)
        self._atk_multiplier = float(atk_multiplier)

    @property
    def threshold(self) -> float:
        return self._threshold

    @property
    def atk_multiplier(self) -> float:
        return self._atk_multiplier

    def describe(self) -> str:
        return (
            f"Khi HP <= {self._threshold * 100:.0f}%, "
            f"tăng sát thương tấn công lên x{self._atk_multiplier:.2f}."
        )

    def stat_modifier(self, character: Character) -> Stats:
        if not character.is_alive:
            return Stats(0, 0, 0, 0, 0)
        base = _non_ability_stats(character)
        if character.hp <= base.max_hp * self._threshold:
            bonus_atk = round(base.attack * (self._atk_multiplier - 1.0))
            return Stats(0, 0, max(0, bonus_atk), 0, 0)
        return Stats(0, 0, 0, 0, 0)

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["threshold"] = self._threshold
        data["atk_multiplier"] = self._atk_multiplier
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> FrenzyAwakening:
        return cls(
            threshold=float(data.get("threshold", 0.5)),
            atk_multiplier=float(data.get("atk_multiplier", 1.5)),
            name=str(data.get("name", "Frenzy Awakening")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, FrenzyAwakening):
            return NotImplemented
        return (self._name, self._threshold, self._atk_multiplier) == (
            other._name,
            other._threshold,
            other._atk_multiplier,
        )

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._threshold, self._atk_multiplier))

    def __repr__(self) -> str:
        return (
            f"FrenzyAwakening(threshold={self._threshold}, "
            f"atk_multiplier={self._atk_multiplier}, name={self._name!r})"
        )


class HyperAgility(Ability):
    """Tăng xác suất né tránh đòn tấn công."""

    def __init__(
        self,
        evasion_bonus: float = 0.25,
        name: str = "Hyper Agility",
        rng: random.Random | None = None,
    ) -> None:
        if not 0.0 <= evasion_bonus <= 1.0:
            raise ValueError("evasion_bonus phải nằm trong khoảng [0.0, 1.0].")
        super().__init__(name)
        self._evasion_bonus = float(evasion_bonus)
        self._rng = rng if rng is not None else random.Random()

    @property
    def evasion_bonus(self) -> float:
        return self._evasion_bonus

    def describe(self) -> str:
        return f"Tăng {self._evasion_bonus * 100:.0f}% tỷ lệ né tránh đòn đánh."

    def modify_evasion(self, event: DamageEventLike) -> bool:
        if event.was_evaded:
            return True
        if self._rng.random() < self._evasion_bonus:
            event.was_evaded = True
            return True
        return False

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["evasion_bonus"] = self._evasion_bonus
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> HyperAgility:
        return cls(
            evasion_bonus=float(data.get("evasion_bonus", 0.25)),
            name=str(data.get("name", "Hyper Agility")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, HyperAgility):
            return NotImplemented
        return (self._name, self._evasion_bonus) == (other._name, other._evasion_bonus)

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._evasion_bonus))

    def __repr__(self) -> str:
        return f"HyperAgility(evasion_bonus={self._evasion_bonus}, name={self._name!r})"


class DoomExecution(Ability):
    """Kết liễu phe đối địch khi trận đấu đạt tới ngưỡng lượt quy định."""

    def __init__(
        self,
        turn_threshold: int = 30,
        has_triggered: bool = False,
        name: str = "Doom Execution",
    ) -> None:
        if turn_threshold < 1:
            raise ValueError("turn_threshold phải lớn hơn hoặc bằng 1.")
        super().__init__(name)
        self._turn_threshold = turn_threshold
        self._has_triggered = has_triggered

    @property
    def turn_threshold(self) -> int:
        return self._turn_threshold

    @property
    def has_triggered(self) -> bool:
        return self._has_triggered

    def describe(self) -> str:
        return f"Kết liễu đối thủ khi trận đấu đạt lượt thứ {self._turn_threshold}."

    def on_battle_start(self, battle: object | None = None) -> None:
        _ = battle
        self._has_triggered = False

    def on_turn_start(self, character: Character, battle: object | None = None) -> None:
        if self._has_triggered or not character.is_alive or battle is None:
            return

        current_turn = getattr(battle, "current_turn", None)
        if not isinstance(current_turn, int) or isinstance(current_turn, bool):
            current_turn = getattr(battle, "round_count", 0)
        if (
            not isinstance(current_turn, int)
            or isinstance(current_turn, bool)
            or current_turn < self._turn_threshold
        ):
            return

        targets = _resolve_opposing_targets(character, battle)
        if not targets:
            return

        self._has_triggered = True
        for target in targets:
            if target.is_alive:
                target.take_damage(target.hp)

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["turn_threshold"] = self._turn_threshold
        data["has_triggered"] = self._has_triggered
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> DoomExecution:
        return cls(
            turn_threshold=int(data.get("turn_threshold", 30)),
            has_triggered=bool(data.get("has_triggered", False)),
            name=str(data.get("name", "Doom Execution")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DoomExecution):
            return NotImplemented
        return (self._name, self._turn_threshold, self._has_triggered) == (
            other._name,
            other._turn_threshold,
            other._has_triggered,
        )

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._turn_threshold, self._has_triggered))

    def __repr__(self) -> str:
        return (
            f"DoomExecution(turn_threshold={self._turn_threshold}, "
            f"has_triggered={self._has_triggered}, name={self._name!r})"
        )


class CounterAttack(Ability):
    """Ghi nhận kẻ đã tấn công để phản đòn vào đầu lượt tiếp theo."""

    def __init__(
        self,
        atk_multiplier: float = 2.0,
        name: str = "Counter Attack",
    ) -> None:
        if atk_multiplier <= 0.0:
            raise ValueError("atk_multiplier phải lớn hơn 0.")
        super().__init__(name)
        self._atk_multiplier = float(atk_multiplier)
        self._attackers: set[Character] = set()

    @property
    def atk_multiplier(self) -> float:
        return self._atk_multiplier

    @property
    def attackers(self) -> set[Character]:
        """Bản sao phòng thủ tập kẻ tấn công đang chờ bị phản đòn."""
        return set(self._attackers)

    def describe(self) -> str:
        return f"Phản đòn x{self._atk_multiplier:.2f} tấn công vào những kẻ đã đánh trúng."

    def on_battle_start(self, battle: object | None = None) -> None:
        _ = battle
        self._attackers.clear()

    def on_take_damage(self, event: DamageEventLike) -> None:
        attacker = event.attacker
        if (
            not event.was_evaded
            and not event.is_reflected
            and attacker is not None
            and attacker is not event.defender
            and attacker.is_alive
        ):
            self._attackers.add(attacker)

    def on_turn_start(self, character: Character, battle: object | None = None) -> None:
        _ = battle
        if not character.is_alive:
            self._attackers.clear()
            return

        for attacker in list(self._attackers):
            if attacker.is_alive:
                raw_damage = round(character.effective_stats.attack * self._atk_multiplier)
                mitigated = max(1, raw_damage - attacker.effective_stats.defense // 2)
                attacker.take_damage(mitigated)
        self._attackers.clear()

    def to_dict(self) -> dict[str, Any]:
        data = super().to_dict()
        data["atk_multiplier"] = self._atk_multiplier
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CounterAttack:
        return cls(
            atk_multiplier=float(data.get("atk_multiplier", 2.0)),
            name=str(data.get("name", "Counter Attack")),
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, CounterAttack):
            return NotImplemented
        return (self._name, self._atk_multiplier) == (other._name, other._atk_multiplier)

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name, self._atk_multiplier))

    def __repr__(self) -> str:
        return f"CounterAttack(atk_multiplier={self._atk_multiplier}, name={self._name!r})"


def _resolve_opposing_targets(character: Character, battle: object) -> Sequence[Character]:
    """Xác định danh sách đối thủ của ``character`` từ đối tượng trận đấu."""
    party_raw = getattr(battle, "party", None)
    if party_raw is None:
        team = getattr(battle, "team", None)
        party_raw = getattr(team, "characters", ()) if team is not None else ()
    enemies_raw = getattr(battle, "enemies", ())

    party: list[Character] = list(party_raw)
    enemies: list[Character] = list(enemies_raw)

    if any(unit is character for unit in party):
        return enemies
    if any(unit is character for unit in enemies):
        return party
    return ()
