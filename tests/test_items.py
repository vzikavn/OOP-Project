"""Unit test cho Inventory (TV2 - Checklist 11)."""

from __future__ import annotations

from collections.abc import Sequence

import pytest

from rpg_game.engine.exceptions import InvalidActionError, InventoryFullError
from rpg_game.items.inventory import Inventory
from rpg_game.items.models import Item
from rpg_game.models.entity import Character


class DummyItem(Item):
    def use(self, targets: Sequence[Character]) -> None:
        pass


def test_add_len_iter_contains() -> None:
    inventory = Inventory(max_capacity=3)
    potion = DummyItem("Potion")

    inventory.add_item(potion)

    assert len(inventory) == 1
    assert potion in inventory
    assert list(inventory) == [potion]


def test_add_to_full_inventory_raises() -> None:
    inventory = Inventory(max_capacity=1)
    inventory.add_item(DummyItem("Potion"))

    assert inventory.is_full()
    with pytest.raises(InventoryFullError):
        inventory.add_item(DummyItem("Bread"))
    assert len(inventory) == 1


def test_remove_item() -> None:
    inventory = Inventory()
    potion = DummyItem("Potion")
    inventory.add_item(potion)

    inventory.remove_item(potion)

    assert potion not in inventory
    with pytest.raises(InvalidActionError):
        inventory.remove_item(potion)


@pytest.mark.parametrize("capacity", [0, -1])
def test_invalid_capacity_raises(capacity: int) -> None:
    with pytest.raises(ValueError):
        Inventory(max_capacity=capacity)


def test_repr() -> None:
    assert repr(Inventory(max_capacity=5)) == "Inventory(size=0/5)"