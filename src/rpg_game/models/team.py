"""Quản lý đội hình nhân vật và túi đồ dùng chung (TV1 / TV2)."""

from __future__ import annotations

from collections.abc import Iterator, Sequence
from typing import Any

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.items.inventory import Inventory
from rpg_game.models.characters import PlayerCharacter


class Team:
    """Đội hình người chơi gồm danh sách nhân vật và túi đồ chung."""

    def __init__(
        self,
        characters: Sequence[PlayerCharacter] | None = None,
        inventory: Inventory | None = None,
        max_party_size: int = 4,
    ) -> None:
        if max_party_size < 1:
            raise ValueError("max_party_size phải lớn hơn hoặc bằng 1.")
        self._max_party_size = max_party_size
        self._characters: list[PlayerCharacter] = []
        if characters is not None:
            for character in characters:
                self.add_character(character)
        self._inventory = inventory if inventory is not None else Inventory()

    @property
    def characters(self) -> list[PlayerCharacter]:
        """Trả về bản sao phòng thủ danh sách nhân vật trong đội."""
        return self._characters.copy()

    @property
    def inventory(self) -> Inventory:
        """Túi đồ dùng chung của đội."""
        return self._inventory

    @property
    def max_party_size(self) -> int:
        """Số lượng thành viên tối đa của đội."""
        return self._max_party_size

    def add_character(self, character: PlayerCharacter) -> None:
        """Thêm nhân vật vào đội, ném InvalidActionError nếu đầy hoặc trùng."""
        if len(self._characters) >= self._max_party_size:
            raise InvalidActionError(
                f"Đội hình đã đạt giới hạn tối đa {self._max_party_size} thành viên."
            )
        if character in self._characters:
            raise InvalidActionError(f"{character.name} đã có mặt trong đội hình.")
        self._characters.append(character)

    def remove_character(self, character: PlayerCharacter) -> None:
        """Xóa nhân vật khỏi đội, ném InvalidActionError nếu không tồn tại."""
        if character not in self._characters:
            raise InvalidActionError(f"Không tìm thấy {character.name} trong đội hình.")
        self._characters.remove(character)

    def is_defeated(self) -> bool:
        """Trả về True khi toàn bộ thành viên trong đội đều đã gục."""
        return all(not character.is_alive for character in self._characters)

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa đội hình sang dictionary JSON."""
        return {
            "max_party_size": self._max_party_size,
            "inventory_max_capacity": self._inventory.max_capacity,
            "characters": [character.to_dict() for character in self._characters],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Team:
        """Khôi phục đội hình từ dictionary JSON."""
        characters = [
            PlayerCharacter.from_dict(char_data)
            for char_data in data.get("characters", [])
        ]
        inventory = Inventory(max_capacity=int(data.get("inventory_max_capacity", 20)))
        return cls(
            characters=characters,
            inventory=inventory,
            max_party_size=int(data.get("max_party_size", 4)),
        )

    def __len__(self) -> int:
        return len(self._characters)

    def __iter__(self) -> Iterator[PlayerCharacter]:
        return iter(self._characters.copy())

    def __contains__(self, character: object) -> bool:
        return character in self._characters

    def __repr__(self) -> str:
        return f"Team(size={len(self._characters)}/{self._max_party_size})"
