"""Định nghĩa vật phẩm và Protocol trang bị (TV2 phụ trách)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from functools import total_ordering
from typing import TYPE_CHECKING, Protocol, runtime_checkable

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import TargetType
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
        target_type: TargetType,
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
    def target_type(self) -> TargetType:
        return self._target_type

    def use(self, targets: Sequence[Character]) -> None:
        if self._count == 0:
            raise InvalidActionError(f"{self._name} đã hết.")
        
        if not targets:
            raise InvalidActionError("Phải có ít nhất một mục tiêu.")
        
        single = (TargetType.SINGLE_ALLY, TargetType.SINGLE_ENEMY)
        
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

        ally_types = (TargetType.SINGLE_ALLY, TargetType.ALL_ALLIES)
        side = allies if self._target_type in ally_types else enemies
        alive = tuple(c for c in side if c.is_alive)

        if self._target_type in (TargetType.ALL_ALLIES, TargetType.ALL_ENEMIES):
            return alive
        
        if chosen is None or chosen not in alive:
            raise InvalidActionError(f"Mục tiêu của {self._name} không hợp lệ.")
        return (chosen,)

    def __repr__(self) -> str:
        return (
            f"{type(self).__name__}(name={self._name!r}, count={self._count}, "
            f"target_type={self._target_type.name})"
        )