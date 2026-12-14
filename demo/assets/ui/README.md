# UI pixel icon sheets

All sheets use transparent backgrounds and nearest-neighbor pixel scaling.

- `icons.png`: 16×11 atlas for common items and UI symbols.
- `gear.png`: 9×15 atlas of 45 equipment base types in three visual tiers. This set already covers weapons, armor, jewelry, offhands, relics, and class-specific gear; keep it when regenerating the other sheets.
- `stones.png`: 8×5 gem and rune atlas.
- `skill_icons.png`: original 10×26 atlas for every detected active class skill and talent-tree node across healer, knight, sorcerer, barbarian, necromancer, ranger, and gunner (258 icons in the current build, including the v138 tree's mastery and Lv30/Lv38 branch nodes `m_<class>_<tab>` / `y_<class>_<tab>_a|b|k`, drawn as the tab element's emblem plus the node kind). Each 64×64 cell contains original 32×32 pixel art enlarged with nearest-neighbor sampling. Skill buttons show the icon as a centered square (no stretching); talent-tree nodes, skill loadout rows, and canvas loot use the same keyed art.

Regenerate skill art from the repository root with `python demo/tools/generate_skill_icons.py`. The ordered key list is stored in `skill_icons.json` and mirrored by `SKILL_ICON_NAMES` in `demo/app.js`.
