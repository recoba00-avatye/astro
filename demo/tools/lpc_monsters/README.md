# LPC 몬스터 합성

`monsters.py`의 `M`에 몬스터별 레이어(경로·z순서·색 조정)를 적고 실행하면 `assets/monsters/<종>/{Idle,Walk,Attack,Hurt,Dead}.png`(192px 셀, 4행 위·왼·아래·오른)를 만듭니다.

```bash
git clone --depth 1 https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator.git
LPC_SPRITESHEETS=Universal-LPC-Spritesheet-Character-Generator/spritesheets python3 monsters.py ../../assets/monsters berserk necro
```

레이어를 바꾸면 `assets/CREDITS_ART.md`의 작가·라이선스 표기도 함께 고치세요.
