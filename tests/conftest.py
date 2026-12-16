"""Fixtures dùng chung cho bộ kiểm thử pytest."""

from __future__ import annotations

import pytest

from rpg_game.models.stats import Stats


@pytest.fixture
def sample_stats() -> Stats:
    """Bộ chỉ số mẫu dùng chung cho các test case."""
    return Stats(max_hp=100, max_mp=50, attack=20, defense=10, speed=15)
