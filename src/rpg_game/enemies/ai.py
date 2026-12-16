"""Giao diện AIStrategy (Protocol) và các chiến lược AI (TV2 phụ trách).

TODO (TV2 - Chức năng 3, Checklist 08 & 12):
- Áp dụng Strategy Pattern cho AI quái vật.
- Cài đặt ít nhất 3 chiến lược: AggressiveAI (hung hăng), DefensiveAI (phòng thủ),
  RandomAI (ngẫu nhiên).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Protocol

from rpg_game.models.entity import Entity


class AIStrategy(Protocol):
    """Giao diện hành vi AI cho quái vật (Checklist 08 - typing.Protocol)."""

    def choose_target(self, actor: Entity, targets: Sequence[Entity]) -> Entity:
        """Chọn mục tiêu cho lượt hành động hiện tại."""
        ...
