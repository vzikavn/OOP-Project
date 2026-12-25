"""Smoke test kiểm tra cấu trúc khởi đầu hoạt động đúng."""

from __future__ import annotations

import pytest

from rpg_game.engine.battle import compute_turn_order
from rpg_game.engine.exceptions import GameError, InventoryFullError
from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats


class DummyEntity(Character):
    """Thực thể giả phục vụ smoke test ban đầu."""

    def describe_role(self) -> str:
        return "Dummy"


def test_stats_addition(sample_stats: Stats) -> None:
    bonus = Stats(max_hp=10, max_mp=5, attack=4, defense=2, speed=3)
    combined = sample_stats + bonus
    assert combined == Stats(max_hp=110, max_mp=55, attack=24, defense=12, speed=18)


def test_entity_hp_clamping(sample_stats: Stats) -> None:
    hero = DummyEntity("Tester", sample_stats)
    hero.hp = -50
    assert hero.hp == 0
    assert not hero.is_alive
    hero.hp = 999
    assert hero.hp == sample_stats.max_hp


def test_compute_turn_order_by_speed() -> None:
    slow = DummyEntity("Slow", Stats(50, 10, 10, 5, speed=5))
    fast = DummyEntity("Fast", Stats(50, 10, 10, 5, speed=25))
    order = compute_turn_order([slow, fast])
    assert [e.name for e in order] == ["Fast", "Slow"]


def test_custom_exception_hierarchy() -> None:
    with pytest.raises(GameError):
        raise InventoryFullError("Túi đồ đã đầy.")
