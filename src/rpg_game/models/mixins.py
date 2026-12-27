"""Các Mixin tái sử dụng cho đa kế thừa (TV1 - Chức năng 7, Checklist 09)."""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from rpg_game.models.entity import Character


class ReprMixin:
    """Mixin hỗ trợ định dạng chuỗi đại diện ngắn gọn cho đối tượng."""

    def format_summary(self, **fields: object) -> str:
        """Tạo chuỗi mô tả dạng ``ClassName(k=v, ...)`` từ các trường truyền vào."""
        rendered = ", ".join(f"{key}={value!r}" for key, value in fields.items())
        return f"{type(self).__name__}({rendered})"


class FlyableMixin:
    """Mixin cung cấp khả năng bay và thưởng né tránh trên không."""

    _AERIAL_EVASION_BONUS: float = 0.15

    @property
    def can_fly(self) -> bool:
        """Cho biết thực thể có khả năng bay hay không."""
        return True

    def aerial_evasion_bonus(self) -> float:
        """Trả về tỷ lệ né tránh cộng thêm nhờ khả năng bay."""
        return self._AERIAL_EVASION_BONUS


class HealableMixin:
    """Mixin cung cấp khả năng hồi phục HP cho đồng minh hoặc bản thân."""

    _DEFAULT_HEAL_AMOUNT: int = 20

    def heal_ally(self, target: Character, amount: int | None = None) -> int:
        """Hồi HP cho mục tiêu và trả về lượng HP thực tế được hồi."""
        heal_value = self._DEFAULT_HEAL_AMOUNT if amount is None else amount
        return target.heal(heal_value)
