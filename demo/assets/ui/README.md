# UI pixel icon sheets

Icon tiles are square crops from the supplied class reference sheets; the large
board and captions are excluded from each crop. The ornate tile artwork is
kept intact so icons remain legible in the skill tree and touch controls.

- `icons.png`: 16×11 atlas for common items and UI symbols.
- `gear.png`: 9×15 atlas of 45 equipment base types in three visual tiers. This set already covers weapons, armor, jewelry, offhands, relics, and class-specific gear; keep it when regenerating the other sheets.
- `stones.png`: 8×5 gem and rune atlas.
- `skill_icons.png`: 10×26 atlas keyed by `skill_icons.json`. The 173 class skill, passive, and mastery tiles shown in the user supplied v151 sheets are cropped into the existing atlas, so tree nodes, equipped skills, and loot references use the same art. Nine cards that did not line up with the fixed grid (`BAD_CROPS` in the crop script) keep a framed pixel icon, and the Lv30/Lv38 branch nodes (`y_*`) and skills missing from the sheets keep the generated pixel art. The atlas is saved as a 256-colour palette PNG (~0.4 MB).
- `basic_icons.png`: seven class-specific basic attack icons in healer, knight, necromancer, ranger, sorcerer, barbarian, gunner order.
- `potion_icons.png`: health potion followed by mana potion, used by the in-game quick buttons.

The ordered skill key list is stored in `skill_icons.json` and mirrored by `SKILL_ICON_NAMES` in `demo/app.js`. Re-crop the supplied sheets from the desktop with `python demo/tools/crop_user_icon_sheets.py`.
