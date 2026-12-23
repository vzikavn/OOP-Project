"""JSON persistence for GameState via SaveManager (TV3).

TODO (TV3 - Req #5, Checklist 04, 10):
- Implement GameState holding team and current_stage (with to_dict() / @classmethod from_dict()).
- Implement SaveManager with save(state, path) and load(path) using UTF-8 JSON
  (indent=2, ensure_ascii=False).
- Catch (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError) and raise
  SaveLoadError (from rpg_game.engine.exceptions) with exception chaining (`from exc`).
"""

from __future__ import annotations
