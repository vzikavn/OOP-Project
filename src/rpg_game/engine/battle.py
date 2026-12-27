from __future__ import annotations

from collections.abc import Callable, Sequence
from dataclasses import dataclass

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import ActionType, BattleResult, Element
from rpg_game.models.entity import Character


@dataclass(frozen=True)
class BattleAction:
    """Hành động bất biến trong một lượt đấu (khớp ClassDiagram.puml)."""

    actor: Character
    action_type: ActionType
    targets: tuple[Character, ...] = ()
    # TODO: Thu hẹp kiểu về Skill | None và Item | None sau khi TV1/TV2 cài đặt Skill và Item.
    skill: object | None = None
    item: object | None = None

@dataclass
class DamageEvent:

    attacker: Character | None
    defender: Character
    damage: float
    damage_type: Element = Element.PHYSICAL
    was_evaded: bool = False
    is_reflected: bool = False
    source_action: BattleAction | None = None

class BattleSystem:
    """Manage turn loop between characters."""

    def __init__(
        self,
        party: Sequence[Character],
        enemies: Sequence[Character],
        on_event: Callable[[str], None] | None = None,
        turn_key: Callable[[Character], int] | None = None,
    ) -> None:
        self._party = list(party)
        self._enemies = list(enemies)
        if not self._party or not self._enemies:
            raise InvalidActionError("Party and enemies cannot be empty.")
        self._on_event = on_event
        self._turn_key = turn_key
        self._current_turn = 0

    @property
    def party(self) -> Sequence[Character]:
        return self._party.copy()

    @property
    def enemies(self) -> Sequence[Character]:
        return self._enemies.copy()

    @property
    def current_turn(self) -> int:
        return self._current_turn

    @property
    def is_over(self) -> bool:
        return self.check_battle_result() is not BattleResult.ONGOING

    def check_battle_result(self) -> BattleResult:
        party_alive = any(e.is_alive for e in self._party)
        enemies_alive = any(e.is_alive for e in self._enemies)
        if party_alive and enemies_alive:
            return BattleResult.ONGOING
        if not party_alive:
            return BattleResult.DEFEAT
        return BattleResult.VICTORY

    def _emit(self, message: str) -> None:
        if self._on_event is not None:
            self._on_event(message)

    def __repr__(self) -> str:
        party_rem = sum(e.is_alive for e in self._party)
        enemies_rem = sum(e.is_alive for e in self._enemies)
        return (
            f"{self.__class__.__name__}(round={self._current_turn}, "
            f"party_remain={party_rem}, enemies_remain={enemies_rem})"
        )

    def start_battle(self) -> None:
        """Start a battle."""
        self._current_turn = 0
        for actor in [*self.party, *self.enemies]:
            for ability in actor.abilities:
                ability.on_battle_start(self)
        self._emit("|===Battle Started===|")

    def process_turn(self, action_fn: Callable[[Character], None]) -> None:
        """Process a turn in a match."""
        if self.is_over:
            raise InvalidActionError("Battle ended, no more action")

        turn_order = compute_turn_order([*self._party, *self._enemies], self._turn_key)
        for actor in turn_order:
            if not actor.is_alive:
                continue

            action_fn(actor)

            if self.is_over:
                break

        self.end_turn()

    def end_turn(self) -> None:
        """End a turn."""
        self._current_turn += 1
        self._emit(f"|===Ended round {self.current_turn}===|")
        if self.is_over:
            self._emit("|===Battle Ended===|")


def compute_turn_order(
    combatants: Sequence[Character],
    key_fn: Callable[[Character], int] | None = None,
) -> list[Character]:
    """Sort attack turn based on speed of the character."""
    speed_key = key_fn or (lambda entity: entity.effective_stats.speed)
    alive = [entity for entity in combatants if entity.is_alive]
    return sorted(alive, key=speed_key, reverse=True)
