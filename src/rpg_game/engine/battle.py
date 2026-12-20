from __future__ import annotations

from collections.abc import Callable, Sequence

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.models.entity import Entity


class BattleEngine:
    """Manage turn loop between characters"""
    def __init__(
        self,
        party: Sequence[Entity],
        enemies: Sequence[Entity],
        on_event: Callable[[str], None] | None = None,
        turn_key: Callable[[Entity], int] | None = None,
    ) -> None:
        
        self._party = list(party)
        self._enemies = list(enemies)
        if not self._party or not self._enemies:
            raise InvalidActionError("Party and enemies cannot be empty.")
        self._on_event = on_event
        self._turn_key = turn_key
        self._round_count = 0

    @property
    def is_over(self) -> bool:
        return (
            not any(e.is_alive for e in self._party)
            or not any(e.is_alive for e in self._enemies)
        )
    
    @property
    def winner(self) -> str | None:
        party_status = any(e.is_alive for e in self._party)
        enemies_status = any(e.is_alive for e in self._enemies)
        if party_status and enemies_status:
            return None
        elif not party_status:
            return 'enemies'
        else:
            return 'party'

    def _emit(self, message: str) -> None:
        if self._on_event is not None:
            self._on_event(message)

    def __repr__(self) -> str:
        party_rem = sum(e.is_alive for e in self._party)
        enemies_rem = sum(e.is_alive for e in self._enemies)
        return (
            f"{self.__class__.__name__}(round={self._round_count}, "
            f"party_remain={party_rem}, enemies_remain={enemies_rem})"
                )

    def caculate_damage(self, attacker: Entity, defender: Entity) -> int:
        pass
        

def compute_turn_order(
    combatants: Sequence[Entity],
    key_fn: Callable[[Entity], int] | None = None,
) -> list[Entity]:
    """Sắp xếp thứ tự lượt đánh giảm dần theo tốc độ (mẫu truyền hàm key=)."""
    speed_key = key_fn or (lambda entity: entity.effective_stats.speed)
    alive = [entity for entity in combatants if entity.is_alive]
    return sorted(alive, key=speed_key, reverse=True)
