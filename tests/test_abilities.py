"""Unit tests cho hệ thống nội tại bị động Ability (models/abilities.py)."""

from __future__ import annotations

import random

import pytest

from rpg_game.enemies.ai import AggressiveAI
from rpg_game.enemies.models import Enemy
from rpg_game.engine.battle import BattleSystem, DamageEvent
from rpg_game.enums import Element
from rpg_game.models import (
    Ability,
    Assassin,
    AutoRegeneration,
    BetrayalGrowth,
    CounterAttack,
    DarkMage,
    DoomExecution,
    ExiledKnight,
    FrenzyAwakening,
    HyperAgility,
    LifeStealAttack,
    PlayerCharacter,
    Stats,
    StatusEffect,
)


@pytest.fixture
def hero() -> ExiledKnight:
    return ExiledKnight("Arthur")


@pytest.fixture
def goblin() -> Enemy:
    return Enemy(
        name="Goblin",
        base_stats=Stats(max_hp=120, max_mp=0, attack=18, defense=6, speed=10),
        ai=AggressiveAI(),
    )


def test_ability_cannot_be_instantiated_directly() -> None:
    with pytest.raises(TypeError):
        Ability("Raw")  # type: ignore[abstract]


@pytest.mark.parametrize(
    "factory",
    [
        lambda: LifeStealAttack(name="   "),
        lambda: LifeStealAttack(lifesteal_rate=0.0),
        lambda: LifeStealAttack(lifesteal_rate=1.2),
        lambda: AutoRegeneration(heal_rate=0.0),
        lambda: AutoRegeneration(heal_rate=1.5),
        lambda: FrenzyAwakening(threshold=0.0),
        lambda: FrenzyAwakening(atk_multiplier=0.8),
        lambda: HyperAgility(evasion_bonus=-0.1),
        lambda: HyperAgility(evasion_bonus=1.1),
        lambda: DoomExecution(turn_threshold=0),
        lambda: CounterAttack(atk_multiplier=0.0),
    ],
)
def test_ability_invalid_init_raises(factory: object) -> None:
    assert callable(factory)
    with pytest.raises(ValueError):
        factory()


def test_lifesteal_attack_heals_on_hit_and_ignores_evaded(
    hero: ExiledKnight,
    goblin: Enemy,
) -> None:
    ability = LifeStealAttack(lifesteal_rate=0.5)
    hero.add_ability(ability)
    hero.hp = 60

    event = DamageEvent(attacker=hero, defender=goblin, damage=20.0, damage_type=Element.PHYSICAL)
    ability.on_basic_attack(event)
    assert hero.hp == 70

    evaded_event = DamageEvent(
        attacker=hero,
        defender=goblin,
        damage=40.0,
        was_evaded=True,
    )
    ability.on_basic_attack(evaded_event)
    assert hero.hp == 70
    assert "Life Steal" in str(ability)


def test_auto_regeneration_heals_on_turn_start(hero: ExiledKnight) -> None:
    regen = AutoRegeneration(heal_rate=0.1)
    hero.add_ability(regen)
    hero.hp = 80

    hero.process_turn_start_abilities()
    assert hero.hp == 80 + round(hero.effective_stats.max_hp * 0.1)

    hero.hp = 0
    hero.process_turn_start_abilities()
    assert hero.hp == 0


def test_frenzy_awakening_boosts_attack_when_low_hp(hero: ExiledKnight) -> None:
    frenzy = FrenzyAwakening(threshold=0.5, atk_multiplier=1.5)
    base_attack = hero.effective_stats.attack
    hero.add_ability(frenzy)

    # Ở full HP chưa kích hoạt
    assert hero.effective_stats.attack == base_attack

    # Xuống <= 50% HP thì cộng thêm +50% attack gốc
    hero.hp = hero.effective_stats.max_hp // 2
    assert hero.effective_stats.attack == base_attack + round(base_attack * 0.5)

    # Khi gục không còn cộng
    hero.hp = 0
    assert hero.effective_stats.attack == base_attack


def test_hyper_agility_evasion_is_reproducible(
    hero: ExiledKnight,
    goblin: Enemy,
) -> None:
    always_dodge = HyperAgility(evasion_bonus=1.0, rng=random.Random(1))
    never_dodge = HyperAgility(evasion_bonus=0.0, rng=random.Random(1))

    ev1 = DamageEvent(attacker=goblin, defender=hero, damage=20.0)
    assert never_dodge.modify_evasion(ev1) is False
    assert ev1.was_evaded is False

    ev2 = DamageEvent(attacker=goblin, defender=hero, damage=20.0)
    assert always_dodge.modify_evasion(ev2) is True
    assert ev2.was_evaded is True


def test_doom_execution_triggers_at_threshold_and_resets_on_battle_start(
    hero: ExiledKnight,
    goblin: Enemy,
) -> None:
    doom = DoomExecution(turn_threshold=2)
    hero.add_ability(doom)
    battle = BattleSystem([hero], [goblin])
    battle.start_battle()

    # Round 0 (< 2): chưa kích hoạt
    hero.process_turn_start_abilities(battle)
    assert goblin.is_alive
    assert not doom.has_triggered

    # Tiến 2 lượt -> round_count == 2
    battle.process_turn(lambda _: None)
    battle.process_turn(lambda _: None)
    assert battle.current_turn == 2

    hero.process_turn_start_abilities(battle)
    assert doom.has_triggered
    assert not goblin.is_alive

    # Trận mới reset cờ has_triggered
    goblin.hp = 120
    battle.start_battle()
    assert not doom.has_triggered


def test_counter_attack_records_attackers_and_retaliates(
    hero: ExiledKnight,
    goblin: Enemy,
) -> None:
    counter = CounterAttack(atk_multiplier=2.0)
    hero.add_ability(counter)

    # Đòn né tránh hoặc phản đòn không kích hoạt ghi nhận
    counter.on_take_damage(
        DamageEvent(attacker=goblin, defender=hero, damage=10.0, was_evaded=True)
    )
    assert counter.attackers == set()

    counter.on_take_damage(DamageEvent(attacker=goblin, defender=hero, damage=15.0))
    assert goblin in counter.attackers
    # Defensive copy cho property attackers
    exported = counter.attackers
    exported.clear()
    assert goblin in counter.attackers

    hp_before = goblin.hp
    hero.process_turn_start_abilities()
    expected_raw = round(hero.effective_stats.attack * 2.0)
    expected_dmg = max(1, expected_raw - goblin.effective_stats.defense // 2)
    assert goblin.hp == hp_before - expected_dmg
    assert counter.attackers == set()


def test_character_abilities_defensive_copy_and_serialization(mage: DarkMage | None = None) -> None:
    char = mage if mage is not None else Assassin("Vex")
    lifesteal = LifeStealAttack(lifesteal_rate=0.25)
    regen = AutoRegeneration(heal_rate=0.15)
    frenzy = FrenzyAwakening(threshold=0.4, atk_multiplier=1.6)
    agility = HyperAgility(evasion_bonus=0.2)
    doom = DoomExecution(turn_threshold=10, has_triggered=True)
    counter = CounterAttack(atk_multiplier=1.8)

    for ability in (lifesteal, regen, frenzy, agility, doom, counter):
        char.add_ability(ability)
    # Thêm trùng không nhân đôi
    char.add_ability(LifeStealAttack(lifesteal_rate=0.25))

    exported = char.abilities
    assert len(exported) == 6
    exported.clear()
    assert len(char.abilities) == 6

    restored = PlayerCharacter.from_dict(char.to_dict())
    assert restored.abilities == char.abilities

    with pytest.raises(ValueError):
        Ability.from_dict({"type": "NonExistentAbility", "name": "X"})


def test_betrayal_growth_preserves_stacks_on_clone_and_roundtrip() -> None:
    knight = ExiledKnight("Guard")
    growth = BetrayalGrowth(duration=4, effect_value=5.0)
    knight.apply_status(growth)
    knight.process_turn_start_effects()
    knight.process_turn_start_effects()

    cloned = knight.effects[0].clone()
    restored = StatusEffect.from_dict(knight.effects[0].to_dict())
    assert cloned.stat_modifier().attack == 10
    assert restored.stat_modifier().attack == 10
