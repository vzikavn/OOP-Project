"""Lớp container Inventory có giới hạn sức chứa (TV2 phụ trách).

TODO (TV2 - Chức năng 4, Checklist 06):
- Cài đặt Inventory với max_capacity.
- Cài đặt __len__, __iter__, __contains__ và các phương thức add_item / remove_item.
- Ném InventoryFullError (từ engine/exceptions.py) khi vượt quá sức chứa.
"""

from __future__ import annotations
