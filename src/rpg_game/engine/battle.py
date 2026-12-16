"""Động cơ chiến đấu theo lượt (TV3 phụ trách - Chức năng 2, Checklist 01 & 08).

TODO (TV3):
- Sắp xếp thứ tự hành động theo tốc độ bằng sorted(..., key=...) (Checklist 01).
- Hỗ trợ truyền callback thông báo diễn biến trận đấu (Checklist 01).
- Xử lý danh sách Entity đa hình, TUYỆT ĐỐI KHÔNG dùng chuỗi if/elif isinstance (Checklist 08).
"""

from __future__ import annotations

from collections.abc import Callable, Sequence

from rpg_game.models.entity import Entity


def compute_turn_order(
    combatants: Sequence[Entity],
    key_fn: Callable[[Entity], int] | None = None,
) -> list[Entity]:
    """Sắp xếp thứ tự lượt đánh giảm dần theo tốc độ (mẫu truyền hàm key=)."""
    speed_key = key_fn or (lambda entity: entity.effective_stats.speed)
    alive = [entity for entity in combatants if entity.is_alive]
    return sorted(alive, key=speed_key, reverse=True)
