"""Unit test cho Enemy và các chiến lược AI (TV2 - Checklist 11)."""

from __future__ import annotations

from random import Random

import pytest

from rpg_game.enemies.ai import AggressiveAI, AIController, DefensiveAI, RandomAI
from rpg_game.enemies.models import Enemy
from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import ActionType
from rpg_game.models.characters import PlayerCharacter
from rpg_game.models.stats import Stats


class DummyPlayer(PlayerCharacter):
    """Nhân vật giả để test, không phụ thuộc ExiledKnight/DarkMage/Assassin."""

    def describe_role(self) -> str:
        return "Dummy"

    def update_sanity(self) -> None:
        pass

    def calculate_damage(self) -> int:
        return 0

    def calculate_received_damage(self) -> int:
        return 0


def make_stats(max_hp: int = 100, attack: int = 10, defense: int = 10) -> Stats:
    return Stats(max_hp=max_hp, max_mp=0, attack=attack, defense=defense, speed=10)


def make_enemy(ai: AIController | None = None, name: str = "Goblin") -> Enemy:
    return Enemy(name, make_stats(), ai if ai is not None else AggressiveAI())


@pytest.fixture
def players() -> list[PlayerCharacter]:
    # tank: thủ thấp nhất | mage: công cao nhất | archer: ít HP nhất
    return [
        DummyPlayer("Tank", make_stats(max_hp=200, attack=15, defense=2)),
        DummyPlayer("Mage", make_stats(max_hp=120, attack=40, defense=8)),
        DummyPlayer("Archer", make_stats(max_hp=60, attack=25, defense=12)),
    ]


# ---------- AggressiveAI ----------


def test_aggressive_targets_lowest_hp(players: list[PlayerCharacter]) -> None:
    enemy = make_enemy(AggressiveAI())

    action = enemy.choose_action([enemy], players)

    assert action.actor is enemy
    assert action.action_type is ActionType.ATTACK
    assert action.targets == (players[2],)


def test_aggressive_can_target_lowest_defense(players: list[PlayerCharacter]) -> None:
    enemy = make_enemy(AggressiveAI(prefer_lowest_hp=False))

    action = enemy.choose_action([enemy], players)

    assert action.targets == (players[0],)


def test_aggressive_ignores_dead_targets(players: list[PlayerCharacter]) -> None:
    players[2].hp = 0
    enemy = make_enemy(AggressiveAI())

    action = enemy.choose_action([enemy], players)

    assert action.targets == (players[1],)


# ---------- DefensiveAI ----------


@pytest.mark.parametrize("threshold", [0.0, -0.1, 1.1])
def test_defensive_rejects_invalid_threshold(threshold: float) -> None:
    with pytest.raises(ValueError):
        DefensiveAI(heal_threshold=threshold)


def test_defensive_accepts_upper_bound() -> None:
    assert DefensiveAI(heal_threshold=1.0).heal_threshold == 1.0


def test_defensive_targets_lowest_hp_when_healthy(
    players: list[PlayerCharacter],
) -> None:
    enemy = make_enemy(DefensiveAI())

    action = enemy.choose_action([enemy], players)

    assert action.targets == (players[2],)


def test_defensive_targets_highest_attack_when_self_wounded(
    players: list[PlayerCharacter],
) -> None:
    enemy = make_enemy(DefensiveAI(heal_threshold=0.4))
    enemy.hp = 40  # đúng bằng ngưỡng 40%

    action = enemy.choose_action([enemy], players)

    assert action.targets == (players[1],)


def test_defensive_targets_highest_attack_when_ally_wounded(
    players: list[PlayerCharacter],
) -> None:
    enemy = make_enemy(DefensiveAI())
    ally = make_enemy(name="Orc")
    ally.hp = 10

    action = enemy.choose_action([enemy, ally], players)

    assert action.targets == (players[1],)


def test_defensive_ignores_dead_ally(players: list[PlayerCharacter]) -> None:
    enemy = make_enemy(DefensiveAI())
    ally = make_enemy(name="Orc")
    ally.hp = 0

    action = enemy.choose_action([enemy, ally], players)

    assert action.targets == (players[2],)


# ---------- RandomAI ----------


def test_random_is_reproducible_with_same_seed(
    players: list[PlayerCharacter],
) -> None:
    first = make_enemy(RandomAI(Random(42)))
    second = make_enemy(RandomAI(Random(42)))

    first_picks = [first.choose_action([first], players).targets[0] for _ in range(20)]
    second_picks = [
        second.choose_action([second], players).targets[0] for _ in range(20)
    ]

    assert first_picks == second_picks


def test_random_only_picks_alive_targets(players: list[PlayerCharacter]) -> None:
    players[0].hp = 0
    enemy = make_enemy(RandomAI(Random(1)))

    for _ in range(50):
        target = enemy.choose_action([enemy], players).targets[0]
        assert target.is_alive


# ---------- Chung cho cả 3 AI ----------


@pytest.mark.parametrize("ai", [AggressiveAI(), DefensiveAI(), RandomAI(Random(1))])
def test_empty_targets_raises(ai: AIController) -> None:
    enemy = make_enemy(ai)

    with pytest.raises(InvalidActionError):
        enemy.choose_action([enemy], [])


@pytest.mark.parametrize("ai", [AggressiveAI(), DefensiveAI(), RandomAI(Random(1))])
def test_all_dead_targets_raises(
    ai: AIController, players: list[PlayerCharacter]
) -> None:
    for player in players:
        player.hp = 0
    enemy = make_enemy(ai)

    with pytest.raises(InvalidActionError):
        enemy.choose_action([enemy], players)


@pytest.mark.parametrize(
    ("ai", "expected"),
    [
        (AggressiveAI(), "AggressiveAI(prefer_lowest_hp=True)"),
        (DefensiveAI(), "DefensiveAI(heal_threshold=0.4)"),
        (RandomAI(), "RandomAI()"),
    ],
)
def test_repr(ai: AIController, expected: str) -> None:
    assert repr(ai) == expected


# ---------- Strategy Pattern ----------


def test_enemy_can_swap_ai_at_runtime(players: list[PlayerCharacter]) -> None:
    enemy = make_enemy(AggressiveAI())
    assert enemy.describe_role() == "Enemy (AggressiveAI)"

    new_ai = RandomAI(Random(1))
    enemy.set_ai(new_ai)

    assert enemy.ai is new_ai
    assert enemy.describe_role() == "Enemy (RandomAI)"
    assert enemy.choose_action([enemy], players).targets[0] in players