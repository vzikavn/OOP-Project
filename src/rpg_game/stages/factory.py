"""Stage model and StageGen Factory Method hierarchy (TV2).

TODO (TV2 - Req #8, Checklist 04, 06, 12):
- Implement StageGen(ABC) with protected _rng (Random) and abstract methods:
  create_enemy(stage_number) and create_reward(stage_number).
- Implement EasyStageGen, NormalStageGen, HardStageGen.
- Implement Stage with stage_difficulty, stage_number, enemies, reward_items,
  generate_stage(stage_number, stage_generator), and is_cleared().
- Include at least 1 generator function using yield (Checklist 06).
"""

from __future__ import annotations
