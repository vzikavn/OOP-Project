"""PlayerCharacter (ABC) and concrete character classes (TV1).

TODO (TV1 - Req #1, Checklist 04, 05, 07, 08):
- Align base class name with models/entity.py (Entity vs Character in ClassDiagram.puml).
- Implement PlayerCharacter(ABC) with _base_insanity, _insanity and abstract methods:
  update_insanity(), calculate_damage(), calculate_received_damage().
- Implement 2-level inheritance subclasses: Warrior, Mage, Archer (calling super().__init__
  and overriding abstract methods).
- Add to_dict() / @classmethod from_dict() for JSON persistence.
"""

from __future__ import annotations
