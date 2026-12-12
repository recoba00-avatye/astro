# 용병 스프라이트 합성 (v136)

`specs.json`에 용병별 LPC 레이어(정의 이름·색)를 적고 실행하면 `assets/<용병>/{대기,걷기,점프,공격,스킬,죽음,피격}.png`(192px 셀, 8열×4행)를 만듭니다. `portrait.py`는 정면 대기 프레임을 확대해 `assets/portraits/merc_*.jpg` 도트 초상화를 만듭니다.

```bash
git clone --depth 1 https://github.com/LiberatedPixelCup/Universal-LPC-Spritesheet-Character-Generator.git /tmp/lpc
python3 merc.py specs.json OUT    # 결과를 assets/ 로 복사
python3 portrait.py
```

플레이어 직업(기사·힐러·강령술사·레인저·원소술사·야만용사)과 겹치지 않게: 창병=청동 군단 투구·붉은 깃, 수녀=붉은 로브·흰 두건, 궁수=붉은 깃털 모자·망토, 서리 마법사=흰 수염·청록 왕관. 레이어를 바꾸면 `assets/CREDITS_ART.md`도 고치세요.
