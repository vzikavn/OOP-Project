"""Enemy class using injected AI strategy (TV2).

TODO (TV2 - Req #3, Checklist 08, 12):
- Align base class (Entity vs Character) and AI contract
  (AIStrategy.choose_target in enemies/ai.py vs AIController.choose_action in ClassDiagram.puml).
- Implement Enemy with private _ai, set_ai(ai), and choose_action(allies, targets).
- Support to_dict() / @classmethod from_dict() for JSON save/load.
"""

from __future__ import annotations
