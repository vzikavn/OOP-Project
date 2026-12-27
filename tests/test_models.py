"""Unit tests cho phân hệ TV1 (models) ở Mốc 1."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import FrozenInstanceError

import pytest

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import Element
from rpg_game.models import (
    Assassin,
    Character,
    DarkMage,
    ExiledKnight,
    PlayerCharacter,
    Skill,
    Stats,
)


@pytest.fixture
def knight() -> ExiledKnight:
    return ExiledKnight("Arthur")


@pytest.fixture
def mage() -> DarkMage:
    return DarkMage("Morgana")


@pytest.fixture
def assassin() -> Assassin:
    return Assassin("Vex")


@pytest.fixture
def strike_skill() -> Skill:
    return Skill("Heavy Strike", mana_cost=10, multiplier=1.5, damage_type=Element.PHYSICAL)


# ---------- Stats ----------


def test_stats_is_frozen_and_supports_addition(sample_stats: Stats) -> None:
    bonus = Stats(max_hp=20, max_mp=10, attack=5, defense=3, speed=2)
    combined = sample_stats + bonus
    assert combined == Stats(max_hp=120, max_mp=60, attack=25, defense=13, speed=17)

    with pytest.raises(FrozenInstanceError):
        sample_stats.attack = 999  # type: ignore[misc]


def test_stats_addition_with_invalid_type_raises(sample_stats: Stats) -> None:
    with pytest.raises(TypeError):
        _ = sample_stats + 5  # type: ignore[operator]


# ---------- Character (ABC) ----------


def test_abstract_classes_cannot_be_instantiated(sample_stats: Stats) -> None:
    with pytest.raises(TypeError):
        Character("Raw", sample_stats)  # type: ignore[abstract]

    with pytest.raises(TypeError):
        PlayerCharacter("RawPlayer", sample_stats)  # type: ignore[abstract]


@pytest.mark.parametrize(
    ("name", "stats"),
    [
        ("   ", Stats(100, 20, 10, 5, 10)),
        ("Hero", Stats(0, 20, 10, 5, 10)),
        ("Hero", Stats(-10, 20, 10, 5, 10)),
        ("Hero", Stats(100, -1, 10, 5, 10)),
    ],
)
def test_character_invalid_init_raises(name: str, stats: Stats) -> None:
    with pytest.raises(ValueError):
        ExiledKnight(name, base_stats=stats)


def test_character_hp_mp_clamping_and_total_entities(knight: ExiledKnight) -> None:
    before = Character.total_entities
    extra = DarkMage("Extra")
    assert Character.total_entities == before + 1
    assert extra.is_alive

    knight.mp = -20
    assert knight.mp == 0
    knight.mp = 999
    assert knight.mp == knight.effective_stats.max_mp

    lost = knight.take_damage(50)
    assert lost == 50
    assert knight.hp == knight.effective_stats.max_hp - 50

    healed = knight.heal(999)
    assert healed == 50
    assert knight.hp == knight.effective_stats.max_hp

    knight.take_damage(9999)
    assert knight.hp == 0
    assert not knight.is_alive
    assert knight.heal(20) == 0


@pytest.mark.parametrize("bad_value", [-1, -50])
def test_character_negative_damage_heal_spend_mp_raises(
    knight: ExiledKnight,
    bad_value: int,
) -> None:
    with pytest.raises(ValueError):
        knight.take_damage(bad_value)
    with pytest.raises(ValueError):
        knight.heal(bad_value)
    with pytest.raises(ValueError):
        knight.spend_mp(bad_value)


def test_character_skills_defensive_copy(strike_skill: Skill) -> None:
    input_skills = [strike_skill]
    hero = ExiledKnight("Guard", skills=input_skills)
    input_skills.clear()
    assert hero.skills == [strike_skill]

    exported = hero.skills
    exported.clear()
    assert hero.skills == [strike_skill]


# ---------- PlayerCharacter & 3 subclasses ----------


@pytest.mark.parametrize("bad_sanity", [-0.1, 100.1])
def test_player_invalid_base_sanity_raises(bad_sanity: float) -> None:
    with pytest.raises(ValueError):
        ExiledKnight("Arthur", base_sanity=bad_sanity)


def test_player_sanity_clamping_and_reset(knight: ExiledKnight) -> None:
    knight.sanity = -15.0
    assert knight.sanity == 0.0
    knight.sanity = 150.0
    assert knight.sanity == 100.0
    knight.reset_sanity()
    assert knight.sanity == knight.base_sanity


@pytest.mark.parametrize(
    ("cls", "expected_role_prefix"),
    [
        (ExiledKnight, "ExiledKnight"),
        (DarkMage, "DarkMage"),
        (Assassin, "Assassin"),
    ],
)
def test_three_character_classes_polymorphism(
    cls: Callable[[str], PlayerCharacter],
    expected_role_prefix: str,
) -> None:
    hero = cls("Tester")
    assert isinstance(hero, PlayerCharacter)
    assert isinstance(hero, Character)
    assert hero.describe_role().startswith(expected_role_prefix)
    assert len(hero.skills) >= 2
    assert hero.calculate_damage() > 0
    assert hero.calculate_received_damage() > 0

    before_sanity = hero.sanity
    hero.update_sanity()
    assert 0.0 <= hero.sanity <= 100.0
    assert hero.sanity != before_sanity or before_sanity in (0.0, 100.0)
    assert expected_role_prefix in repr(hero)
    assert "HP:" in str(hero)


def test_exiled_knight_low_hp_sanity_and_damage_boost(knight: ExiledKnight) -> None:
    base_dmg = knight.calculate_damage()
    knight.hp = 30
    knight.update_sanity()
    assert knight.sanity < knight.base_sanity

    knight.sanity = 30.0
    assert knight.calculate_damage() > base_dmg


def test_dark_mage_madness_increases_damage(mage: DarkMage) -> None:
    dmg_at_base = mage.calculate_damage()
    mage.sanity = 10.0
    assert mage.calculate_damage() > dmg_at_base


# ---------- Skill ----------


@pytest.mark.parametrize(
    ("name", "mana_cost", "multiplier"),
    [
        (" ", 10, 1.5),
        ("Slash", -5, 1.5),
        ("Slash", 10, 0.0),
        ("Slash", 10, -1.0),
    ],
)
def test_skill_invalid_init_raises(name: str, mana_cost: int, multiplier: float) -> None:
    with pytest.raises(ValueError):
        Skill(name=name, mana_cost=mana_cost, multiplier=multiplier)


def test_skill_use_and_equality(
    knight: ExiledKnight,
    assassin: Assassin,
    strike_skill: Skill,
) -> None:
    knight.add_skill(strike_skill)
    assert strike_skill.can_use(knight)

    mp_before = knight.mp
    hp_before = assassin.hp
    dmg = knight.use_skill(strike_skill, assassin)

    assert dmg > 0
    assert knight.mp == mp_before - strike_skill.mana_cost
    assert assassin.hp == hp_before - dmg

    clone = Skill("Heavy Strike", mana_cost=10, multiplier=1.5, damage_type=Element.PHYSICAL)
    assert strike_skill == clone
    assert hash(strike_skill) == hash(clone)
    assert "Heavy Strike" in str(strike_skill)
    assert "Skill(" in repr(strike_skill)


def test_skill_use_errors(
    knight: ExiledKnight,
    mage: DarkMage,
    strike_skill: Skill,
) -> None:
    with pytest.raises(InvalidActionError):
        knight.use_skill(strike_skill, mage)

    knight.add_skill(strike_skill)
    knight.mp = 0
    assert not strike_skill.can_use(knight)
    with pytest.raises(InvalidActionError):
        knight.use_skill(strike_skill, mage)

    knight.mp = knight.effective_stats.max_mp
    mage.hp = 0
    with pytest.raises(InvalidActionError):
        knight.use_skill(strike_skill, mage)