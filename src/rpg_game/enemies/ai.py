"""Giao diện AIController (Protocol) và các chiến lược AI (TV2 phụ trách).

Áp dụng Strategy Pattern cho AI quái vật (Checklist 08 & 12):
- AggressiveAI: hung hăng, dồn sát thương vào mục tiêu yếu nhất.
- DefensiveAI: phòng thủ, khi phe mình yếu máu thì đánh kẻ nguy hiểm nhất.
- RandomAI: ngẫu nhiên, truyền được Random có seed để test tái lập.
"""

from __future__ import annotations

import random
from collections.abc import Sequence
from typing import TYPE_CHECKING, Protocol

from rpg_game.engine.battle import BattleAction
from rpg_game.engine.exceptions import InvalidActionError
from rpg_game.enums import ActionType

if TYPE_CHECKING:
    from rpg_game.enemies.models import Enemy
    from rpg_game.models.characters import PlayerCharacter


class AIController(Protocol):
    """Giao diện hành vi AI cho quái vật (Checklist 08 - typing.Protocol)."""

    def choose_action(
        self,
        enemy: Enemy,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Chọn hành động cho lượt hiện tại của quái vật."""
        ...


def _filter_alive_targets(
    targets: Sequence[PlayerCharacter],
) -> list[PlayerCharacter]:
    """Lọc các mục tiêu còn sống, ném InvalidActionError nếu không còn ai."""
    alive_targets = [target for target in targets if target.is_alive]
    if not alive_targets:
        raise InvalidActionError("Không còn mục tiêu nào còn sống để tấn công.")
    return alive_targets


def _attack(enemy: Enemy, target: PlayerCharacter) -> BattleAction:
    """Tạo hành động tấn công thường vào một mục tiêu."""
    return BattleAction(
        actor=enemy,
        action_type=ActionType.ATTACK,
        targets=(target,),
    )


class AggressiveAI:
    """Chiến lược AI hung hăng: ưu tiên tấn công mục tiêu yếu nhất (Checklist 01, 12)."""

    def __init__(self, prefer_lowest_hp: bool = True) -> None:
        self._prefer_lowest_hp = prefer_lowest_hp

    @property
    def prefer_lowest_hp(self) -> bool:
        """Cho biết AI có ưu tiên mục tiêu ít HP nhất hay không."""
        return self._prefer_lowest_hp

    def choose_action(
        self,
        enemy: Enemy,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Chọn mục tiêu còn sống có HP (hoặc phòng thủ) thấp nhất để tấn công."""
        alive_targets = _filter_alive_targets(targets)

        if self._prefer_lowest_hp:
            chosen = min(alive_targets, key=lambda target: target.hp)
        else:
            chosen = min(alive_targets, key=lambda target: target.effective_stats.defense)

        return _attack(enemy, chosen)

    def __repr__(self) -> str:
        return f"AggressiveAI(prefer_lowest_hp={self._prefer_lowest_hp!r})"


class DefensiveAI:
    """Chiến lược AI phòng thủ: ưu tiên bảo toàn sinh mạng phe quái (Checklist 05, 12)."""

    def __init__(self, heal_threshold: float = 0.4) -> None:
        if not 0.0 < heal_threshold <= 1.0:
            raise ValueError("heal_threshold phải nằm trong khoảng (0.0, 1.0].")
        self._heal_threshold = heal_threshold

    @property
    def heal_threshold(self) -> float:
        """Trả về ngưỡng tỷ lệ máu được coi là yếu."""
        return self._heal_threshold

    def choose_action(
        self,
        enemy: Enemy,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Chọn mục tiêu dựa trên tình trạng máu của phe quái."""
        alive_targets = _filter_alive_targets(targets)

        if self._has_wounded_unit([enemy, *allies]):
            # TODO (Mốc 2): khi Enemy có skill hồi máu/tạo giáp, trả về
            # BattleAction với ActionType.SKILL nhắm vào đồng minh yếu nhất.
            chosen = max(alive_targets, key=lambda target: target.effective_stats.attack)
        else:
            chosen = min(alive_targets, key=lambda target: target.hp)

        return _attack(enemy, chosen)

    def _has_wounded_unit(self, units: Sequence[Enemy]) -> bool:
        """Kiểm tra có quái còn sống nào có tỷ lệ máu không vượt ngưỡng."""
        return any(
            unit.is_alive
            and unit.hp / unit.effective_stats.max_hp <= self._heal_threshold
            for unit in units
        )

    def __repr__(self) -> str:
        return f"DefensiveAI(heal_threshold={self._heal_threshold!r})"


class RandomAI:
    """Chiến lược AI ngẫu nhiên: dùng bộ sinh số riêng để tái lập được khi test."""

    def __init__(self, rng: random.Random | None = None) -> None:
        self._rng = rng if rng is not None else random.Random()

    def choose_action(
        self,
        enemy: Enemy,
        allies: Sequence[Enemy],
        targets: Sequence[PlayerCharacter],
    ) -> BattleAction:
        """Chọn ngẫu nhiên một mục tiêu còn sống để tấn công."""
        alive_targets = _filter_alive_targets(targets)
        return _attack(enemy, self._rng.choice(alive_targets))

    def __repr__(self) -> str:
        return "RandomAI()"