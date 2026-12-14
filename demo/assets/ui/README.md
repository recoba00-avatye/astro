# UI pixel icon sheets

All sheets use transparent backgrounds and nearest-neighbor pixel scaling.

- `icons.png`: 16×11 atlas for common items and UI symbols.
- `gear.png`: 9×15 atlas of 45 equipment base types in three visual tiers. This set already covers weapons, armor, jewelry, offhands, relics, and class-specific gear; keep it when regenerating the other sheets.
- `stones.png`: 8×5 gem and rune atlas.
- `skill_icons.png`: original 8×9 atlas for 67 active skills, class skills, and skill-tree abilities. Each 64×64 cell contains hand-authored 32×32 pixel art. Skill buttons, skill loadout rows, and canvas loot render from the same sheet.

Regenerate skill art from the repository root with `python demo/tools/generate_skill_icons.py`. The ordered key list is stored in `skill_icons.json` and mirrored by `SKILL_ICON_NAMES` in `demo/app.js`.
