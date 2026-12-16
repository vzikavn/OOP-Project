"""Cây Exception riêng của bài toán RPG (TV3 phụ trách - Checklist 10)."""

from __future__ import annotations


class GameError(Exception):
    """Lớp ngoại lệ gốc cho toàn bộ ứng dụng RPG."""


class InventoryFullError(GameError):
    """Ném ra khi thêm vật phẩm vào túi đồ đã đạt sức chứa tối đa."""


class InvalidActionError(GameError):
    """Ném ra khi người chơi hoặc thực thể chọn hành động không hợp lệ."""


class SaveLoadError(GameError):
    """Ném ra khi lưu hoặc tải file JSON thất bại."""
