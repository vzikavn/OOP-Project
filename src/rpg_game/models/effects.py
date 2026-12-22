"""Multi-turn status effect system (TV1).

TODO (TV1 - Req #6, Checklist 04):
- Implement StatusEffect with name, duration, effect_value, apply_effect(target),
  and on_turn_start(target).
- Consider adding on_turn_end(target) for DoT/duration ticks and clone() for defensive copy
  when applying from Consumable templates.
- Support poison, stun, and any additional status effects your team defines.
"""

from __future__ import annotations
