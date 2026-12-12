"""v114: 룬 아이콘(stones.png 24~33칸)을 Dungeon Crawl Stone Soup 룬 타일(CC0)로 교체.
원본: crawl-ref/source/rltiles/item/misc/runes/*.png (32px) → 2배 최근접 확대해 64px 칸에 붙임.
실행: demo 폴더에서 python tools/apply_dcss_runes.py
"""
from PIL import Image
import os
HERE = os.path.dirname(os.path.abspath(__file__))
# 게임 룬 순서(재 잉걸 서약 새벽 무덤 서리 핏빛 심연 성소 잔광) → DCSS 룬
ORDER = ['dis', 'gehenna', 'spider', 'tomb', 'tartarus', 'cocytus', 'abyss', 'gloorx_vloq', 'vaults', 'cerebov']
path = os.path.join(HERE, '..', 'assets', 'ui', 'stones.png')
sheet = Image.open(path).convert('RGBA')
for t, n in enumerate(ORDER):
    i = 24 + t
    x, y = (i % 8) * 64, (i // 8) * 64
    sheet.paste((0, 0, 0, 0), (x, y, x + 64, y + 64))
    src = Image.open(os.path.join(HERE, 'dcss_runes', f'rune_{n}.png')).convert('RGBA')
    big = src.resize((64, 64), Image.NEAREST)
    sheet.alpha_composite(big, (x, y))
sheet.save(path, optimize=True)
print('ok')
