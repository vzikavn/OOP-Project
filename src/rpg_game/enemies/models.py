"""Enemy class using injected AI strategy (TV2).

TODO (TV2 - Req #3, Checklist 08, 12):
- Align base class (Entity vs Character) and AI contract
  (AIStrategy.choose_target in enemies/ai.py vs AIController.choose_action in ClassDiagram.puml).
- Implement Enemy with private _ai, set_ai(ai), and choose_action(allies, targets).
- Support to_dict() / @classmethod from_dict() for JSON save/load.
"""


from __future__ import annotations

from collections.abc import Sequence
from typing import TYPE_CHECKING

from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.enemies.ai import AIController
    from rpg_game.engine.battle import BattleAction
    from rpg_game.models.characters import PlayerCharacter


class Enemy(Character):
    """Thực thể quái vật áp dụng Strategy Pattern cho hành vi AI (Checklist 07, 12)."""

    def __init__(self, name: str, base_stats: Stats, ai: AIController) -> None:
        super().__init__(name=name, base_stats=base_stats)
        self._ai = ai

    @property
    def ai(self) -> AIController:
        """Trả về chiến lược AI hiện tại của quái vật."""
        return self._ai

    def set_ai(self, ai: AIController) -> None:
        """Hoán đổi chiến lược AI lúc đang chạy (Strategy Pattern)."""
        self._ai = ai

    def choose_action(
        self,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Ủy quyền chọn hành động cho AIController đang gắn."""
        return self._ai.choose_action(self, allies, targets)

    def describe_role(self) -> str:
        """Mô tả vai trò quái vật kèm chiến lược AI."""
        return f"Enemy ({type(self._ai).__name__})"