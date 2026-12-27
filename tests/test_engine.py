from __future__ import annotations

from pathlib import Path
from unittest.mock import Mock, call

import pytest

from rpg_game.engine.battle import BattleSystem, compute_turn_order
from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.engine.logger import BattleLog
from rpg_game.enums import BattleResult
from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats


class FakeCharacter(Character):
    def describe_role(self) -> str:
        return "Fake"


@pytest.fixture
def hero() -> FakeCharacter:
    return FakeCharacter("Hero", Stats(100, 20, 15, 5, speed=10))

@pytest.mark.parametrize(("party_hp", "enemy_hp", "expected"), [
    (100, 100, BattleResult.ONGOING),
    (100, 0, BattleResult.VICTORY),
    (0, 100, BattleResult.DEFEAT),
])
def test_check_battle_result(party_hp: int, enemy_hp: int, expected: BattleResult) -> None:
    hero = FakeCharacter("anh74", Stats(100, 15, 5, 2, speed = 5))
    zombie = FakeCharacter("anh74", Stats(100, 10, 5, 2, speed = 3))
    hero.hp = party_hp
    zombie.hp = enemy_hp

    battle = BattleSystem([hero], [zombie])

    assert battle.check_battle_result() is expected
    assert battle.is_over is (expected is not BattleResult.ONGOING)

def test_empty_sides_raise() -> None:
    hero = FakeCharacter("anh36", Stats(100, 10, 5, 10, speed=10))
    zombie = FakeCharacter("anh74", Stats(100, 10, 5, 2, speed=3))

    with pytest.raises(InvalidActionError):
        BattleSystem([], [zombie])

    with pytest.raises(InvalidActionError):
        BattleSystem([hero], [])

def test_defensive_copy() -> None:
    hero = FakeCharacter("anh36", Stats(100, 10, 5, 10, speed=10))
    zombie = FakeCharacter("anh74", Stats(100, 10, 5, 2, speed=3))

    party = [hero]
    enemies = [zombie]

    battle = BattleSystem(party = party, enemies = enemies)
    party.clear()
    enemies.clear()

    assert len(battle.party) == 1
    assert len(battle.enemies) == 1
    assert battle.party is not battle.party
    assert battle.enemies is not battle.enemies

def test_compute_turn_order() -> None:
    hero_1 = FakeCharacter("Hero1", Stats(100, 10, 5, 10, speed=10))
    hero_2 = FakeCharacter("Hero2", Stats(100, 10, 5, 10, speed=500))
    hero_3 = FakeCharacter("Hero3", Stats(100, 10, 5, 10, speed=50))
    hero_4 = FakeCharacter("Hero4", Stats(100, 10, 5, 10, speed=0))

    hero_2.hp = 0

    dummy_1 = FakeCharacter("Dummy1", Stats(100, 10, 5, 10, speed=25))
    dummy_2 = FakeCharacter("Dummy2", Stats(100, 10, 5, 10, speed=5))
    dummy_3 = FakeCharacter("Dummy3", Stats(100, 10, 5, 10, speed=500))
    dummy_4 = FakeCharacter("Dummy4", Stats(100, 10, 5, 10, speed=50))

    dummy_1.hp = 0

    party = [hero_1, hero_2, hero_3, hero_4]
    enemies = [dummy_1, dummy_2, dummy_3, dummy_4]

    order = compute_turn_order([*party, *enemies])
    assert order == [dummy_3, hero_3, dummy_4, hero_1, dummy_2, hero_4]

    reversed_order = compute_turn_order(
        [*party, *enemies],
        key_fn=lambda c: -c.effective_stats.speed,
    )
    assert reversed_order == [hero_4, dummy_2, hero_1, hero_3, dummy_4, dummy_3]

def test_process_turn_order_and_events() -> None:
    hero = FakeCharacter("anh36", Stats(100, 10, 5, 10, speed=10))
    dummy = FakeCharacter("anh74", Stats(50, 10, 5, 2, speed=5))
    on_event = Mock()

    battle = BattleSystem([hero], [dummy], on_event=on_event)
    acted: list[str] = []

    def fake_action(actor: Character) -> None:
        acted.append(actor.name)

    battle.start_battle()
    battle.process_turn(fake_action)

    assert acted == [hero.name, dummy.name]
    assert battle.round_count == 1
    assert on_event.call_args_list == [
        call("|===Battle Started===|"),
        call("|===Ended round 1===|"),
    ]

def test_process_turn_edge_cases() -> None:
    hero1 = FakeCharacter("anh36", Stats(100, 10, 5, 10, speed=10))
    dummy1 = FakeCharacter("anh63", Stats(5, 10, 5, 5, speed=7))
    dummy2 = FakeCharacter("anh74", Stats(5, 10, 5, 2, speed=5))
    on_event = Mock()

    battle = BattleSystem([hero1], [dummy1, dummy2], on_event=on_event)
    acted: list[str] = []

    def fake_action(actor: Character) -> None:
        acted.append(actor.name)
        if actor is hero1:
            if dummy1.is_alive:
                dummy1.hp = 0
            else:
                dummy2.hp = 0

    battle.start_battle()
    battle.process_turn(fake_action)

    assert acted == [hero1.name, dummy2.name]
    assert not battle.is_over

    acted.clear()
    battle.process_turn(fake_action)

    assert acted == [hero1.name]
    assert battle.is_over
    assert on_event.call_args_list.count(call("|===Battle Ended===|")) == 1
    assert "round=2" in repr(battle)

    with pytest.raises(InvalidActionError):
        battle.process_turn(fake_action)

def test_battle_log_context_manager(tmp_path: Path) -> None:
    log_file = tmp_path / 'error_battle.txt'

    with pytest.raises(RuntimeError), BattleLog(str(log_file)) as log:
        log.log("Boom!!! Headshot")
        raise RuntimeError("crash")

    content = log_file.read_text(encoding="utf-8")
    assert "|=== Log Opened ===|" in content
    assert "Boom!!! Headshot" in content
    assert "|=== Log Closed ===|" in content
    assert "BattleLog" in repr(log)

    entries_copy = log.entries
    entries_copy.clear()
    assert len(log.entries) == 3

    #Check for in-memory mode
    with BattleLog() as mem_log:
        mem_log.log("Ping")
    assert mem_log.entries == ["|=== Log Opened ===|", "Ping", "|=== Log Closed ===|"]