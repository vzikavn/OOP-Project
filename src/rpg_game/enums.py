"""Shared enums matching docs/diagrams/ClassDiagram.puml."""

from __future__ import annotations

from enum import Enum


class Element(Enum):
    """Damage and affinity elements."""

    PHYSICAL = "physical"
    CURSE = "curse"
    HOLY = "holy"
    DARK = "dark"


class ActionType(Enum):
    """Types of actions a unit can perform during battle."""

    ATTACK = "attack"
    SKILL = "skill"
    ITEM = "item"


class BattleResult(Enum):
    """Current outcome state of a battle."""

    ONGOING = "ongoing"
    VICTORY = "victory"
    DEFEAT = "defeat"

class ItemTargetType(Enum):
    """Types of target for consumable item usage."""

    SINGLE_ALLY = "single_ally"
    ALL_ALLIES = "all_allies"
    SINGLE_ENEMY = "single_enemy"
    ALL_ENEMIES = "all_enemies"

class EquipmentType(Enum):
    """Loại trang bị."""

    WEAPON = "weapon"
    ARMOR = "armor"
    ACCESSORY = "accessory"