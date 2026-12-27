"""Unit test cho vật phẩm và túi đồ (TV2 - Checklist 11)."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from rpg_game.engine.exceptions import InvalidActionError, InventoryFullError
from rpg_game.enums import ItemTargetType
from rpg_game.items.inventory import Inventory
from rpg_game.items.models import Armor, Consumable, Equipment, Item, Weapon
from rpg_game.models.entity import Character
from rpg_game.models.stats import Stats


class DummyCharacter(Character):
    """Nhân vật giả có thể nhận trang bị."""

    def __init__(self, name: str = "Hero") -> None:
        super().__init__(name, Stats(max_hp=100, max_mp=0, attack=1, defense=1, speed=1))
        self.equipped: list[Equipment] = []

    def describe_role(self) -> str:
        return "Dummy"

    def equip_item(self, item: Equipment) -> None:
        self.equipped.append(item)


class DummyItem(Item):
    def use(self, targets: Sequence[Character]) -> None:
        pass


class FakeEffect:
    """Hiệu ứng giả ghi lại các mục tiêu đã được áp dụng."""

    def __init__(self) -> None:
        self.targets: list[Character] = []

    def apply_effect(self, target: Character) -> None:
        self.targets.append(target)


def test_item_equality_hash_and_ordering() -> None:
    sword = Weapon("Sword")

    assert sword == Weapon("Sword")
    assert hash(sword) == hash(Weapon("Sword"))
    assert sword != Armor("Sword")
    assert sorted([sword, Armor("Mail")]) == [Armor("Mail"), sword]


def test_consumable_splash_affects_team_and_uses_one() -> None:
    effect = FakeEffect()
    potion = Consumable("Potion", ItemTargetType.ALL_ALLIES, effect, count=2)
    team = [DummyCharacter("A"), DummyCharacter("B")]

    potion.use(potion.select_targets(team, []))

    assert effect.targets == team
    assert potion.count == 1


def test_consumable_single_rejects_many_targets() -> None:
    potion = Consumable("Potion", ItemTargetType.SINGLE_ALLY, FakeEffect())

    with pytest.raises(InvalidActionError):
        potion.use([DummyCharacter("A"), DummyCharacter("B")])

    assert potion.count == 1


def test_consumable_cannot_be_used_when_empty() -> None:
    potion = Consumable("Potion", ItemTargetType.SINGLE_ALLY, FakeEffect())
    hero = DummyCharacter()
    potion.use([hero])

    with pytest.raises(InvalidActionError):
        potion.use([hero])


def test_equipment_bonus_stats_and_equip() -> None:
    sword = Weapon("Sword", delta_atk=5)
    mail = Armor("Mail", delta_def=3)
    hero = DummyCharacter()

    sword.use([hero])

    assert hero.equipped == [sword]
    assert sword.bonus_stats + mail.bonus_stats == Stats(
        max_hp=0, max_mp=0, attack=5, defense=3, speed=0
    )


def test_inventory_add_len_iter_contains() -> None:
    inventory = Inventory(max_capacity=3)
    potion = DummyItem("Potion")

    inventory.add_item(potion)

    assert len(inventory) == 1
    assert potion in inventory
    assert list(inventory) == [potion]


def test_inventory_full_raises() -> None:
    inventory = Inventory(max_capacity=1)
    inventory.add_item(DummyItem("Potion"))

    assert inventory.is_full()
    with pytest.raises(InventoryFullError):
        inventory.add_item(DummyItem("Bread"))
    assert len(inventory) == 1


def test_inventory_remove_item() -> None:
    inventory = Inventory()
    potion = DummyItem("Potion")
    inventory.add_item(potion)

    inventory.remove_item(potion)

    assert potion not in inventory
    with pytest.raises(InvalidActionError):
        inventory.remove_item(potion)


@pytest.mark.parametrize("capacity", [0, -1])
def test_inventory_rejects_invalid_capacity(capacity: int) -> None:
    with pytest.raises(ValueError):
        Inventory(max_capacity=capacity)


def test_inventory_repr() -> None:
    assert repr(Inventory(max_capacity=5)) == "Inventory(size=0/5)"