# UI pixel icon sheets

All sheets use transparent backgrounds and nearest-neighbor pixel scaling.

- `icons.png`: 16×11 atlas for common items and UI symbols.
- `gear.png`: 9×15 atlas of 45 equipment base types in three visual tiers. This set already covers weapons, armor, jewelry, offhands, relics, and class-specific gear; keep it when regenerating the other sheets.
- `stones.png`: 8×5 gem and rune atlas.
- `skill_icons.png`: original 10×13 atlas for every detected active class skill and talent-tree node across healer, knight, sorcerer, barbarian, necromancer, ranger, and gunner (125 icons in the current build). Each 64×64 cell contains original 32×32 pixel art enlarged with nearest-neighbor sampling. Skill buttons use the image across the full icon area; talent-tree nodes, skill loadout rows, and canvas loot use the same keyed art.

Regenerate skill art from the repository root with `python demo/tools/generate_skill_icons.py`. The ordered key list is stored in `skill_icons.json` and mirrored by `SKILL_ICON_NAMES` in `demo/app.js`.
