"""Túi đồ có giới hạn sức chứa (TV2 phụ trách - Checklist 06, 10)."""

from __future__ import annotations

from collections.abc import Iterator
from typing import TYPE_CHECKING

from rpg_game.engine.exceptions import InvalidActionError, InventoryFullError

if TYPE_CHECKING:
    from rpg_game.items.models import Item


class Inventory:
    """Container chứa vật phẩm, mỗi đối tượng Item chiếm một ô."""

    def __init__(self, max_capacity: int = 20) -> None:
        if max_capacity < 1:
            raise ValueError("max_capacity phải lớn hơn hoặc bằng 1.")
        self._max_capacity = max_capacity
        self._items: list[Item] = []

    @property
    def max_capacity(self) -> int:
        """Số ô tối đa của túi đồ."""
        return self._max_capacity

    @property
    def items(self) -> tuple[Item, ...]:
        """Bản chỉ đọc của danh sách vật phẩm."""
        return tuple(self._items)

    def is_full(self) -> bool:
        """Cho biết túi đồ đã đầy hay chưa."""
        return len(self._items) >= self._max_capacity

    def add_item(self, item: Item) -> None:
        """Thêm vật phẩm, ném InventoryFullError nếu túi đã đầy."""
        if self.is_full():
            raise InventoryFullError(
                f"Túi đồ đã đầy ({self._max_capacity} ô), không thể thêm {item.name}."
            )
        self._items.append(item)

    def remove_item(self, item: Item) -> None:
        """Lấy một vật phẩm ra, ném InvalidActionError nếu không có."""
        if item not in self._items:
            raise InvalidActionError(f"Không có {item.name} trong túi đồ.")
        self._items.remove(item)

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Item]:
        # Duyệt trên bản sao để có thể xóa vật phẩm trong lúc lặp.
        return iter(self.items)

    def __contains__(self, item: object) -> bool:
        return item in self._items

    def __repr__(self) -> str:
        return f"Inventory(size={len(self._items)}/{self._max_capacity})"
