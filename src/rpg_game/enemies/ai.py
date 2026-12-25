"""Giao diện AIController (Protocol) và các chiến lược AI (TV2 phụ trách).

TODO (TV2 - Chức năng 3, Checklist 08 & 12):
- Áp dụng Strategy Pattern cho AI quái vật.
- Cài đặt ít nhất 3 chiến lược: AggressiveAI (hung hăng), DefensiveAI (phòng thủ),
  RandomAI (ngẫu nhiên).
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol

if TYPE_CHECKING:
    from rpg_game.enemies.models import Enemy
    from rpg_game.engine.battle import BattleAction
    from rpg_game.models.characters import PlayerCharacter


class AIController(Protocol):
    """Giao diện hành vi AI cho quái vật (Checklist 08 - typing.Protocol)."""

    def choose_action(
        self,
        enemy: Enemy,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Chọn hành động cho lượt hiện tại của quái vật."""
        ...
