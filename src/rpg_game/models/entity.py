"""Lớp cơ sở trừu tượng Character cho mọi thực thể tham chiến (TV1 phụ trách)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Sequence
from typing import TYPE_CHECKING, Any, ClassVar

from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import EquipmentType
from rpg_game.models.stats import Stats

if TYPE_CHECKING:
    from rpg_game.items.models import Equipment
    from rpg_game.models.abilities import Ability
    from rpg_game.models.effects import StatusEffect
    from rpg_game.models.skills import Skill


class Character(ABC):
    """Lớp trừu tượng gốc cho PlayerCharacter và Enemy (Checklist 04, 05, 07, 08)."""

    total_entities: ClassVar[int] = 0  # Checklist 04: thuộc tính lớp

    def __init__(
        self,
        name: str,
        base_stats: Stats,
        skills: Sequence[Skill] | None = None,
        abilities: Sequence[Ability] | None = None,
        effects: Sequence[StatusEffect] | None = None,
    ) -> None:
        if not name.strip():
            raise ValueError("Tên thực thể không được để trống.")
        if base_stats.max_hp <= 0:
            raise ValueError("max_hp phải lớn hơn 0.")
        if base_stats.max_mp < 0:
            raise ValueError("max_mp không được âm.")

        self._name = name
        self._base_stats = base_stats
        self._hp = base_stats.max_hp
        self._mp = base_stats.max_mp
        # Checklist 04: sao chép phòng thủ các danh sách đầu vào
        self._skills: list[Skill] = list(skills) if skills is not None else []
        self._abilities: list[Ability] = list(abilities) if abilities is not None else []
        self._effects: list[StatusEffect] = (
            [eff.clone() for eff in effects] if effects is not None else []
        )
        self._equipment: dict[EquipmentType, Equipment | None] = {
            EquipmentType.WEAPON: None,
            EquipmentType.ARMOR: None,
            EquipmentType.ACCESSORY: None,
        }
        Character.total_entities += 1

    @property
    def name(self) -> str:
        return self._name

    @property
    def base_stats(self) -> Stats:
        """Trả về bộ chỉ số gốc bất biến của thực thể."""
        return self._base_stats

    @property
    def hp(self) -> int:
        return self._hp

    @hp.setter
    def hp(self, value: int) -> None:
        """Đảm bảo bất biến 0 <= hp <= max_hp (Checklist 05)."""
        self._hp = max(0, min(value, self.effective_stats.max_hp))

    @property
    def mp(self) -> int:
        return self._mp

    @mp.setter
    def mp(self, value: int) -> None:
        """Đảm bảo bất biến 0 <= mp <= max_mp (Checklist 05)."""
        self._mp = max(0, min(value, self.effective_stats.max_mp))

    @property
    def is_alive(self) -> bool:
        return self._hp > 0

    @property
    def is_stunned(self) -> bool:
        """Cho biết thực thể có đang bị hiệu ứng làm mất lượt hay không."""
        return any(effect.prevents_action for effect in self._effects)

    @property
    def effective_stats(self) -> Stats:
        """Tổng hợp chỉ số gốc + trang bị + hiệu ứng + nội tại."""
        total = self._base_stats
        for item in self._equipment.values():
            if item is not None:
                total = total + item.bonus_stats
        for effect in self._effects:
            total = total + effect.stat_modifier()
        for ability in self._abilities:
            total = total + ability.stat_modifier(self)
        return Stats(
            max_hp=max(1, total.max_hp),
            max_mp=max(0, total.max_mp),
            attack=max(0, total.attack),
            defense=max(0, total.defense),
            speed=max(0, total.speed),
        )

    @property
    def skills(self) -> list[Skill]:
        """Trả về bản sao phòng thủ danh sách kỹ năng (Checklist 04)."""
        return self._skills.copy()

    @property
    def abilities(self) -> list[Ability]:
        """Trả về bản sao phòng thủ danh sách nội tại."""
        return self._abilities.copy()

    @property
    def effects(self) -> list[StatusEffect]:
        """Trả về bản sao phòng thủ danh sách hiệu ứng đang kích hoạt."""
        return self._effects.copy()

    @property
    def equipped_items(self) -> dict[EquipmentType, Equipment | None]:
        """Trả về bản sao phòng thủ các ô trang bị hiện tại."""
        return self._equipment.copy()

    @property
    def weapon(self) -> Equipment | None:
        return self._equipment[EquipmentType.WEAPON]

    @property
    def armor(self) -> Equipment | None:
        return self._equipment[EquipmentType.ARMOR]

    @property
    def accessory(self) -> Equipment | None:
        return self._equipment[EquipmentType.ACCESSORY]

    def add_skill(self, skill: Skill) -> None:
        """Thêm kỹ năng mới nếu chưa tồn tại trong danh sách."""
        if skill not in self._skills:
            self._skills.append(skill)

    def add_ability(self, ability: Ability) -> None:
        """Gắn thêm nội tại bị động nếu chưa có."""
        if ability not in self._abilities:
            self._abilities.append(ability)

    def equip_item(self, equipment: Equipment) -> None:
        """Mặc trang bị vào đúng ô tương ứng và hiệu chỉnh HP/MP theo giới hạn mới."""
        slot = equipment.equipment_type
        if slot not in self._equipment:
            raise InvalidActionError(f"Ô trang bị không hợp lệ: {slot!r}.")
        self._equipment[slot] = equipment
        self.hp = self._hp
        self.mp = self._mp

    def unequip_item(self, slot: EquipmentType) -> Equipment | None:
        """Tháo trang bị ở ô chỉ định và trả về trang bị vừa tháo (nếu có)."""
        removed = self._equipment.get(slot)
        if removed is not None:
            self._equipment[slot] = None
            self.hp = self._hp
            self.mp = self._mp
        return removed

    def apply_status(self, effect: StatusEffect) -> None:
        """Gắn bản sao hiệu ứng trạng thái lên thực thể."""
        self._effects.append(effect.clone())

    def process_turn_start_effects(self, battle: object | None = None) -> None:
        """Kích hoạt tất cả hiệu ứng đang hoạt động ở đầu lượt."""
        for effect in list(self._effects):
            if not effect.is_expired:
                effect.on_turn_start(self, battle)

    def process_turn_end_effects(self, battle: object | None = None) -> None:
        """Cập nhật thời lượng hiệu ứng ở cuối lượt và loại bỏ hiệu ứng đã hết hạn."""
        for effect in list(self._effects):
            effect.on_turn_end(self, battle)
        self._effects = [effect for effect in self._effects if not effect.is_expired]

    def tick_effects(self, battle: object | None = None) -> None:
        """Thực thi một chu kỳ đầy đủ (đầu lượt + cuối lượt) cho mọi hiệu ứng."""
        self.process_turn_start_effects(battle)
        self.process_turn_end_effects(battle)

    def process_turn_start_abilities(self, battle: object | None = None) -> None:
        """Kích hoạt tất cả nội tại bị động ở đầu lượt."""
        for ability in list(self._abilities):
            ability.on_turn_start(self, battle)

    def process_turn_end_abilities(self, battle: object | None = None) -> None:
        """Kích hoạt tất cả nội tại bị động ở cuối lượt."""
        for ability in list(self._abilities):
            ability.on_turn_end(self, battle)

    def spend_mp(self, amount: int) -> None:
        """Tiêu hao MP và kiểm tra đủ năng lượng."""
        if amount < 0:
            raise ValueError("Lượng MP tiêu hao không được âm.")
        if amount > self._mp:
            raise InvalidActionError(f"{self._name} không đủ MP.")
        self._mp -= amount

    def take_damage(self, amount: int) -> int:
        """Nhận sát thương và trả về lượng HP thực tế bị mất."""
        if amount < 0:
            raise ValueError("Sát thương nhận vào không được âm.")
        old_hp = self._hp
        self.hp = self._hp - amount
        return old_hp - self._hp

    def heal(self, amount: int) -> int:
        """Hồi phục HP và trả về lượng HP thực tế được hồi."""
        if amount < 0:
            raise ValueError("Lượng hồi phục không được âm.")
        if not self.is_alive:
            return 0
        old_hp = self._hp
        self.hp = self._hp + amount
        return self._hp - old_hp

    def use_skill(self, skill: Skill, target: Character) -> int:
        """Sử dụng kỹ năng có sẵn lên mục tiêu."""
        if skill not in self._skills:
            raise InvalidActionError(f"{self._name} không sở hữu kỹ năng {skill.name}.")
        return skill.use(self, target)

    def to_dict(self) -> dict[str, Any]:
        """Tuần tự hóa thông tin thực thể sang dictionary JSON."""
        return {
            "type": type(self).__name__,
            "name": self._name,
            "base_stats": self._base_stats.to_dict(),
            "hp": self._hp,
            "mp": self._mp,
            "skills": [skill.to_dict() for skill in self._skills],
            "abilities": [ability.to_dict() for ability in self._abilities],
            "effects": [effect.to_dict() for effect in self._effects],
        }

    @abstractmethod
    def describe_role(self) -> str:
        """Mô tả vai trò thực thể (abstractmethod để lớp con bắt buộc cài đặt)."""

    def __str__(self) -> str:
        stats = self.effective_stats
        return (
            f"{self._name} ({self.describe_role()}) - "
            f"HP: {self._hp}/{stats.max_hp}, MP: {self._mp}/{stats.max_mp}"
        )

    def __repr__(self) -> str:
        stats = self.effective_stats
        return (
            f"{type(self).__name__}(name={self._name!r}, "
            f"hp={self._hp}/{stats.max_hp}, mp={self._mp}/{stats.max_mp})"
        )
