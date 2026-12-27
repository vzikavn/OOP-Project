"""Định nghĩa vật phẩm và Protocol trang bị (TV2 phụ trách)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import total_ordering
from typing import TYPE_CHECKING, ClassVar, Protocol, runtime_checkable

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import ItemTargetType
from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.models.entity import Character


@runtime_checkable
class Equippable(Protocol):
    """Giao diện cấu trúc cho vật phẩm có thể trang bị để thay đổi chỉ số."""

    @property
    def name(self) -> str: ...

    @property
    def bonus_stats(self) -> Stats: ...


class StatusEffectLike(Protocol):
    """Phần giao diện của StatusEffect mà vật phẩm cần dùng."""

    def apply_effect(self, target: Character) -> None: ...


@runtime_checkable
class CanEquip(Protocol):
    """Đối tượng có thể nhận trang bị (Character.equip_item trong sơ đồ)."""

    def equip_item(self, equipment: Equipment) -> None: ...


@total_ordering
class Item(ABC):
    """Lớp trừu tượng gốc cho mọi vật phẩm."""

    def __init__(self, name: str) -> None:
        if not name.strip():
            raise ValueError("Tên vật phẩm không được để trống.")
        self._name = name

    @property
    def name(self) -> str:
        return self._name

    @abstractmethod
    def use(self, targets: Sequence[Character]) -> None:
        """Sử dụng vật phẩm lên các mục tiêu."""

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return (type(self).__name__, self._name) == (type(other).__name__, other._name)

    def __hash__(self) -> int:
        return hash((type(self).__name__, self._name))

    def __lt__(self, other: object) -> bool:
        if not isinstance(other, Item):
            return NotImplemented
        return (self._name, type(self).__name__) < (other._name, type(other).__name__)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self._name!r})"


class Consumable(Item):
    """Vật phẩm tiêu hao, mỗi lần dùng giảm số lượng đi 1."""

    def __init__(
        self,
        name: str,
        target_type: ItemTargetType,
        effect: StatusEffectLike,
        count: int = 1,
    ) -> None:
        super().__init__(name)

        if count < 1:
            raise ValueError("count phải lớn hơn hoặc bằng 1.")

        self._count = count
        self._target_type = target_type
        self._effect = effect

    @property
    def count(self) -> int:
        return self._count

    @property
    def target_type(self) -> ItemTargetType:
        return self._target_type

    def use(self, targets: Sequence[Character]) -> None:
        if self._count == 0:
            raise InvalidActionError(f"{self._name} đã hết.")

        if not targets:
            raise InvalidActionError("Phải có ít nhất một mục tiêu.")

        single = (ItemTargetType.SINGLE_ALLY, ItemTargetType.SINGLE_ENEMY)

        if self._target_type in single and len(targets) != 1:
            raise InvalidActionError(f"{self._name} chỉ dùng được cho một mục tiêu.")
        for target in targets:
            self._effect.apply_effect(target)

        self._count -= 1

    def select_targets(
        self,
        allies: Sequence[Character],
        enemies: Sequence[Character],
        chosen: Character | None = None,
    ) -> tuple[Character, ...]:
        """Xác định mục tiêu; allies/enemies tính theo phía người dùng."""

        ally_types = (ItemTargetType.SINGLE_ALLY, ItemTargetType.ALL_ALLIES)
        side = allies if self._target_type in ally_types else enemies
        alive = tuple(c for c in side if c.is_alive)

        if self._target_type in (ItemTargetType.ALL_ALLIES, ItemTargetType.ALL_ENEMIES):
            return alive

        if chosen is None or chosen not in alive:
            raise InvalidActionError(f"Mục tiêu của {self._name} không hợp lệ.")
        return (chosen,)

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(name={self._name!r}, count={self._count}, "
            f"target_type={self._target_type.name})"
        )


class Equipment(Item):
    """Trang bị làm thay đổi chỉ số của nhân vật khi được mặc."""

    WEAPON: ClassVar[str] = "weapon"
    ARMOR: ClassVar[str] = "armor"

    def __init__(
        self,
        name: str,
        equipment_type: str,
        *,
        delta_max_hp: int = 0,
        delta_max_mana: int = 0,
        delta_speed: int = 0,
        delta_atk: int = 0,
        delta_def: int = 0,
        delta_magic_atk: int = 0,
        delta_magic_def: int = 0,
        delta_immunity: int = 0,
    ) -> None:
        super().__init__(name)
        if equipment_type not in (self.WEAPON, self.ARMOR):
            raise ValueError(f"Loại trang bị không hợp lệ: {equipment_type!r}.")
        self._type = equipment_type
        self._delta_max_hp = delta_max_hp
        self._delta_max_mana = delta_max_mana
        self._delta_speed = delta_speed
        self._delta_atk = delta_atk
        self._delta_def = delta_def
        self._delta_magic_atk = delta_magic_atk
        self._delta_magic_def = delta_magic_def
        self._delta_immunity = delta_immunity

    @property
    def equipment_type(self) -> str:
        return self._type

    @property
    def bonus_stats(self) -> Stats:
        """Phần chỉ số cộng thêm mà Stats hiện hỗ trợ (thỏa Equippable)."""
        return Stats(
            max_hp=self._delta_max_hp,
            max_mp=self._delta_max_mana,
            attack=self._delta_atk,
            defense=self._delta_def,
            speed=self._delta_speed,
        )

    @property
    def delta_magic_atk(self) -> int:
        return self._delta_magic_atk

    @property
    def delta_magic_def(self) -> int:
        return self._delta_magic_def

    @property
    def delta_immunity(self) -> int:
        return self._delta_immunity

    def use(self, targets: Sequence[Character]) -> None:
        """Mặc trang bị cho đúng một nhân vật."""
        if len(targets) != 1:
            raise InvalidActionError(f"{self._name} chỉ trang bị cho một nhân vật.")
        target = targets[0]
        if not isinstance(target, CanEquip):
            raise InvalidActionError(f"{target.name} không thể mặc trang bị.")
        target.equip_item(self)


class Weapon(Equipment):
    """Vũ khí."""

    def __init__(
        self,
        name: str,
        *,
        delta_atk: int = 0,
        delta_magic_atk: int = 0,
        delta_speed: int = 0,
    ) -> None:
        super().__init__(
            name,
            Equipment.WEAPON,
            delta_atk=delta_atk,
            delta_magic_atk=delta_magic_atk,
            delta_speed=delta_speed,
        )


class Armor(Equipment):
    """Giáp."""

    def __init__(
        self,
        name: str,
        *,
        delta_max_hp: int = 0,
        delta_def: int = 0,
        delta_magic_def: int = 0,
        delta_immunity: int = 0,
    ) -> None:
        super().__init__(
            name,
            Equipment.ARMOR,
            delta_max_hp=delta_max_hp,
            delta_def=delta_def,
            delta_magic_def=delta_magic_def,
            delta_immunity=delta_immunity,
        )