"""Inventory container with capacity limit (TV2).

TODO (TV2 - Req #4, Checklist 06, 10):
- Either extract Inventory out of Team (recommended for SRP) or delegate from Team.
- Implement max_capacity, add_item(), remove_item(), is_full(), and raise
  InventoryFullError (from rpg_game.engine.exceptions) when full.
- Implement container dunders: __len__, __iter__, __contains__.
"""

from __future__ import annotations
