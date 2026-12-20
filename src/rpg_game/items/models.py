"""Định nghĩa vật phẩm và Protocol trang bị (TV2 phụ trách).

TODO (TV2):
- Định nghĩa Equippable(Protocol) (Checklist 08).
- Cài đặt Item, Potion, Weapon, Armor với __eq__, __hash__ nhất quán
  và __lt__/@total_ordering (Checklist 06).
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from rpg_game.models.stats import Stats


@runtime_checkable
class Equippable(Protocol):
    """Giao diện cấu trúc cho vật phẩm có thể trang bị để thay đổi chỉ số."""

    @property
    def name(self) -> str: ...

    @property
    def bonus_stats(self) -> Stats: ...
