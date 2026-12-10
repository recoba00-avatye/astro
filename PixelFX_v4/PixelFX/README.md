# PixelFX — 도트 이펙트 라이브러리 + 인게임 테스트 랩

여러 게임에서 같이 쓰는 **도트(픽셀아트) 이펙트 669종** (색 변형 2532개)과,
**내 캐릭터 스프라이트**에 맞춰 이펙트·스킬을 바로 시험하는 **테스트 랩**(웹 + 고도).
한 줄 스프라이트 시트(PNG) + manifest.json 이라 **고도(Godot 4)** 와 **웹 Canvas/JS** 게임에서 같은 그림을 씁니다.

- 웹 랩: `web/lab.html` 더블클릭 (인터넷 없이 열림) — 이펙트 / 캐릭터 / 무기 시리즈(9무기 82종) / 스킬 노드 탭
- 고도 랩: 이 폴더를 고도로 열고 실행 (메인 씬 `lab/lab.tscn`). 예전 세로 갤러리는 `demo/demo.tscn`

## 폴더

```
PixelFX/
├── addons/pixel_fx/          ← 고도 게임에는 이 폴더만 복사
│   ├── manifest.json         이펙트 정보 (크기·프레임·fps·기준점·hit·anchor·색·분류)
│   ├── sheets/               <이름>_<색>.png  한 줄 시트 2532장
│   ├── skill_nodes.json      스킬 노드 종류·기본값 (웹·고도 공용)
│   ├── pixel_fx.gd           오토로드 PixelFx: play / play_on / shoot / casing
│   ├── pixel_fx_sprite.gd    재생 중인 이펙트 (hit / finished / arrived / moved, 가속·그림자)
│   ├── pixel_fx_casing.gd    튀는 탄피
│   ├── pixel_char.gd         PixelChar: 행열 시트 캐릭터 (캐릭터 JSON 읽기)
│   └── pixel_skill.gd        PixelSkill: 스킬 노드 그래프 실행기
├── lab/
│   ├── characters/           캐릭터 JSON + PNG (기사·허수아비·슬라임, 내 캐릭터도 여기에)
│   ├── skills/               스킬 그래프 JSON 94개 (기본 12 + 활 20 + 총 20 + 근접·마법·투척 무기 42) (웹에서 만든 것도 여기에)
│   ├── lab.tscn / lab.gd     고도 테스트 랩
│   └── lab_stage.gd
├── web/
│   ├── lab.html              웹 랩 (모든 시트·캐릭터·스킬 내장)
│   ├── pixel_fx.js           웹 이펙트 플레이어
│   ├── pixel_char.js         웹 캐릭터 (행열 시트)
│   ├── pixel_skill.js        웹 스킬 실행기
│   └── lab_template.html
├── tools/                    생성기 (Python: numpy, Pillow)
│   ├── pxcore.py  recipes.py  icons.py  registry.py
│   ├── fx_attack.py  fx_elements.py  fx_elements2.py  fx_status.py  fx_misc.py  fx_ranged.py(활·총)
│   ├── fx_reward_ui.py(보상·UI·글자)  fx_elem_more.py(원소 채우기)  fx_more.py(나머지 채우기)  fx_weapons.py(무기 7종)
│   ├── kit.py                휘두르기·찌르기·내려찍기·채찍·돔·광선·분사·감옥·글자 폰트 등 공통 도구
│   ├── contact.py            빠른 확인용 미리보기 (python tools/contact.py out.png --cat spear)
│   ├── build.py              시트 + manifest  (python tools/build.py --review)
│   ├── build_lab.py          web/lab.html
│   ├── gen_chars.py          기본 캐릭터 (허수아비·슬라임)
│   └── gen_skills.py         예제 스킬 + 무기 시리즈 (RANGED 활·총, WEAPON 근접·마법·투척)
└── review/                   분류별 미리보기 PNG (첫 번째 색, 3배)
```

## 내 캐릭터 넣기 (행열 지정)

1. 웹 랩 → **캐릭터** 탭 → `+ PNG 시트 불러오기`
2. 열·행 수가 자동으로 추정됨 (칸 사이 빈 줄을 찾아서). 틀리면 고치기 — 칸이 117.3px 처럼 안 나누어 떨어져도 됨
3. 애니마다 **행 / 시작 열 / 개수 / fps / 반복 / 타격 프레임** 입력 (격자 칸 누르고 `선택 칸` 버튼이 편함)
   - 쓰는 이름: idle 대기, attack 공격, cast 시전, guard 방어, hit 피격, death 쓰러짐, walk 걷기
   - 애니마다 한 줄 PNG 가 따로 있으면 "따로 파일" 로 넣기
4. 격자에서 **Alt+클릭(또는 길게 누르기)** = 발 기준점. 키(px)·몸 폭으로 몸 가운데·머리 위 위치가 정해짐
5. **이펙트 배율**: 이펙트는 32px 캐릭터 기준. 고해상도 캐릭터(배율 1)는 3 정도 (비우면 키로 자동)
6. `시전자로` / `대상으로` → 200종 이펙트와 모든 스킬이 이 캐릭터 크기·위치에 맞춰 재생
7. 고도로: `고도용 JSON` 복사 → `lab/characters/이름.json` 저장 + PNG 를 같은 이름으로 같은 폴더에

예: `lab/characters/knight.json` — 사용자가 준 기사 시트(1408×704, 12×6)를 118px 정수 칸으로 다시 배치한 `knight.png`
(원본은 `knight_source.png`, 오른쪽 아래 생성기 워터마크 별은 지움).
행: 0 대기 / 1 공격(hit 5) / 2 방어(hit 6) / 3 피격 / 4 쓰러짐 / 5 시전(hit 8).

## 스킬 노드 그래프

노드를 선으로 이어 스킬을 만들고 시전자 → 대상에게 바로 실행. 웹·고도 같은 JSON.

| 노드 | 하는 일 | 출력 |
|---|---|---|
| 시작 | 스킬 시작 | 다음 |
| 캐릭터 애니 | 시전자/대상/대상 전체가 애니 재생 | 즉시 · 타격 프레임 · 끝 |
| 이펙트 | 시전자/대상/대상 전체/범위 중심/화면에 이펙트 (기준: 자동·발밑·몸·머리) | 즉시 · 타격 프레임 · 끝 |
| 투사체 | 시전자(또는 하늘) → 대상·대상 전체·범위·관통으로 발사. 가속도, 포물선, 바닥 그림자, 총구 섬광, 탄피, 반동, 여러 발·부채꼴 | 즉시 · 발사(한 발마다) · 도착(대상마다) · 모두 끝 |
| 대기 | 초 단위 지연 | 다음 |
| 피해·회복 | 수치 표시 + HP (일반·크리티컬·회복·도트·빗나감) | 다음 |
| 도트 (지속) | 상태 이펙트(반복) + 틱 이펙트 + 틱 피해/회복 N회 | 틱마다 · 끝 |
| 반복 | N번, 간격 | 매번 · 끝 |
| 돌진 | 대상 앞까지 갔다가 돌아옴 | 도착 · 복귀 |
| 화면 흔들기 | 세기·시간 | 다음 |

예제 12개: 화염구 · 3연 베기 · 메테오 · 연쇄 번개 · 독화살 · 치유 · 빙결 폭발 · 흡혈 · 각성 · 블랙홀 · 심판 · 방패 막기.
웹에서 만든 스킬은 `JSON 내보내기` → `lab/skills/이름.json` 으로 저장하면 고도 랩에서도 실행됩니다.
고도 랩에서도 그래프를 옮기고·잇고·속성 바꾸고 `저장` 가능 (에디터 실행 땐 lab/skills/, 내보낸 게임에선 user://pixelfx_skills/).

## 무기 시리즈 1 — 활 20 · 총 20

웹 랩 `무기 시리즈` 탭에서 카드를 누르면 바로 실행되고, 고도 랩 스킬 목록에도 그룹별로 나옵니다. 전부 스킬 노드 그래프라 열어서 고칠 수 있어요.

- **활 · 단일**: 기본 사격(bow_basic), 강사(bow_power), 3연사(bow_triple), 화염 화살(bow_fire), 빙결 화살(bow_ice), 맹독 화살(bow_poison), 뇌전 화살(bow_thunder), 저격 화살(bow_snipe), 석궁 볼트(bow_crossbow), 폭발 화살(bow_bomb)
- **활 · 광역**: 확산 사격(bow_spread), 화살비(bow_rain), 불화살비(bow_fire_rain), 관통 사격(bow_pierce), 정령 유도 화살(bow_spirit), 폭풍 연사(bow_storm), 빙결 화살비(bow_ice_rain), 뇌전 화살비(bow_thunder_rain), 발리스타(bow_ballista), 천공의 화살비(bow_heaven)
- **총 · 단일**: 권총 단발(gun_pistol), 더블 탭(gun_double), 3점사(gun_burst), 저격(gun_sniper), 샷건(gun_shotgun), 매그넘(gun_magnum), 레이저 블래스터(gun_laser), 플라즈마 캐논(gun_plasma), 소이탄(gun_incendiary), 전격탄(gun_taser)
- **총 · 광역**: 기관총 난사(gun_mg), 광역 산탄(gun_shotgun_wide), 유탄 발사(gun_grenade), 로켓 발사(gun_rocket), 다연장 로켓(gun_rocket_barrage), 화염 방사(gun_flamethrower), 공습(gun_airstrike), 레일건(gun_railgun), 섬광탄(gun_flashbang), 미니건(gun_minigun)

디테일 (투사체 노드 속성)

| 속성 | 뜻 | 예 |
|---|---|---|
| speed / accel | 처음 속도(px/초) / 가속도(px/초², 0이면 등속) | 화살 380/1400 · 총알 900/1800 · 로켓 60/2600 · 낙하 220/2600 |
| arc · arc_rand | 포물선 높이 · 발마다 랜덤 휨 (유도 화살, 다연장 로켓) | 화살 14 · 유탄 80 |
| from = sky | 하늘에서 떨어짐 (화살비, 공습). 낮아질수록 그림자가 진해지고 커짐 | |
| to | target · all_targets · area(범위 중심) · pierce(일직선 관통, 지나가는 대상마다 도착) | |
| count · interval · spread · jitter | 발 수 · 간격(초) · 부채꼴 각도(도) · 탄착 흩어짐(px) | 샷건 7발 16° |
| shadow | 바닥 그림자 (yes/no) | |
| muzzle · mx · my | 발사 순간 총구/시위 이펙트와 위치 | muzzle_small · bow_release |
| casing | 탄피: 튀어나와 2~3번 튀고, 누운 채 1.4초 뒤 사라짐 | casing_pistol / rifle / shell |
| recoil | 반동 (시전자가 뒤로 밀렸다 돌아옴, 도트 px) | 권총 2 · 샷건 7 · 로켓 8 |
| impact | 도착 순간 이펙트 | arrow_impact · bullet_spark · arrow_stuck |

코드로 직접 쏠 때

```gdscript
PixelFx.play("muzzle_small", gun_pos, {"rotation": ang, "scale": 3})
PixelFx.casing("casing_pistol", gun_pos, {"dir": -1, "scale": 3, "ground_y": hero.anchor("feet").y})
var b := PixelFx.shoot("bullet", gun_pos, enemy.anchor("center"), {"speed": 900, "accel": 1800, "shadow": true,
		"ground_from": hero.anchor("feet").y, "ground_to": enemy.anchor("feet").y, "impact": "bullet_spark"})
b.moved.connect(func(p, k): pass)   # 날아가는 동안 매 프레임
```
```js
fx.casing('casing_pistol', gx, gy, { dir: -1, scale: 3, groundY: hero.y });
fx.shoot('arrow_plain', from, to, { speed: 380, accel: 1400, arc: 14, shadow: true, groundFrom: hero.y, groundTo: enemy.y, impact: 'arrow_impact' });
```

## 무기 시리즈 2 — 창·도끼·단검·격투·지팡이·낫·투척 (42)

각 무기 이펙트 20종으로 만든 스킬 예제 (무기마다 단일 3 + 광역 3). 웹 랩 `무기 시리즈` 탭, 고도 랩 스킬 목록.

- **창 · 단일**: 창 찌르기(w_spear_thrust), 3연 찌르기(w_spear_triple), 도약 내려찍기(w_spear_dive)
- **창 · 광역**: 회전창(w_spear_spin), 관통 섬광(w_spear_pierce), 창비(w_spear_rain)
- **도끼·둔기 · 단일**: 도끼 내려찍기(w_axe_chop), 기절 강타(w_hammer_stun), 처형(w_axe_execute)
- **도끼·둔기 · 광역**: 회오리 도끼(w_axe_whirlwind), 대지 강타(w_hammer_quake), 투척 도끼(w_axe_throw)
- **단검 · 단일**: 쌍검 연격(w_dagger_combo), 기습(w_backstab), 독 찌르기(w_poison_stab)
- **단검 · 광역**: 부채 칼날(w_dagger_fan), 칼춤(w_dagger_dance), 그림자 난무(w_shadow_assault)
- **격투 · 단일**: 연타 + 정권(w_punch_combo), 어퍼컷(w_uppercut), 기공탄(w_ki_blast)
- **격투 · 광역**: 장풍(w_ki_wave), 지면 내려치기(w_ground_pound), 백열권(w_hundred_fists)
- **지팡이 · 단일**: 마력탄(w_wand_bolt), 매직 미사일(w_magic_missile), 지팡이 광선(w_staff_beam)
- **지팡이 · 광역**: 마력 연사(w_arcane_barrage), 별 낙하(w_star_drop), 마력 파동(w_staff_nova)
- **낫·채찍 · 단일**: 낫 베기(w_scythe_reap), 채찍질(w_whip_lash), 사신의 낫(w_death_scythe)
- **낫·채찍 · 광역**: 낫 회전(w_scythe_spin), 채찍 난타(w_whip_flurry), 영혼 수확(w_soul_harvest)
- **투척 · 단일**: 수리검 3연투(w_shuriken), 부메랑(w_boomerang), 폭탄 투척(w_bomb)
- **투척 · 광역**: 수리검 비(w_shuriken_rain), 화염병(w_molotov), 차크람 관통(w_chakram)

## 보상·UI·글자

- 보상 30종: 동전 수집(재화 표시줄로 날아감)·동전 비·보석·열쇠·물약·보물상자·선물·드랍 빛기둥(색 = 등급)·뽑기 섬광·카드 뒤집기·별점 3개·왕관·트로피·메달·불꽃놀이·에너지 충전·랭크 업 등
- UI·글자 34종: 버튼 눌림/강조/반짝 훑기, 알림 배지, 퀘스트 !/?, 완료 체크, 실패 X, 탭 유도 손가락, 로딩, 게이지, 시간 경고, 3·2·1, 팝업 열림, NEW, 잠김 + 글자 팝 PERFECT·GREAT·GOOD·MISS·COMBO·WIN·LOSE·CLEAR·LEVEL UP·READY·GO!·FIGHT!·K.O.·MAX·BONUS·FEVER·WARNING·VS
- 글자는 `tools/kit.py` 의 픽셀 폰트(FONT) — 다른 단어가 필요하면 `_txt("txt_이름", "단어", ...)` 한 줄 추가 후 build

## 고도 (Godot 4.x)

1. `addons/pixel_fx` 를 게임의 `addons/` 에 복사 → 프로젝트 설정 → 플러그인 → PixelFx 켜기
2. 내보내기(export) 할 땐 리소스 필터에 `*.json` 추가 (manifest·캐릭터·스킬 JSON)

```gdscript
# 이펙트
PixelFx.play("hit", pos, {"variant": "ice", "scale": 3})
PixelFx.play_on("burn_status", enemy, {"loop": true})      # 캐릭터의 발밑/몸/머리에 자동 배치 + 배율
var b := PixelFx.shoot("proj_fire", hero.anchor("center"), enemy.anchor("center"), {"speed": 420, "impact": "explosion_small"})
b.arrived.connect(func(p): enemy.take_damage(5))

# 캐릭터
var hero := PixelChar.new(); add_child(hero)
hero.load_def_file("res://lab/characters/knight.json")
hero.play_anim("attack", func(): print("타격 프레임"), func(): print("끝"))

# 스킬
var runner := PixelSkill.new(); add_child(runner)
runner.damaged.connect(func(t, amount, kind): t.hp -= amount)
runner.run(PixelSkill.load_skill("res://lab/skills/fireball.json"), hero, [slime1, slime2])
```

## 웹 (Canvas 2D)

```js
const fx = new PixelFX({ base: 'pixel_fx/' }); await fx.load();          // manifest.json + sheets/
const hero = await PixelChar.create(knightJson, f => 'chars/' + f);       // 캐릭터 JSON
const run = new SkillRunner(fx, { damage(t, n, kind) {...}, shake(p, t) {...} });
run.run(skillJson, hero, [enemy]);
// 루프: run.update(dt); fx.update(dt); hero.update(dt); hero.draw(ctx); fx.draw(ctx);
fx.play('slash', p.x, p.y, { variant: 'fire', scale: hero.fxScale });
```

## 이펙트 목록 (32분류 669종)

| 분류 | 개수 | 이펙트 |
|---|---|---|
| 공격·타격 | 24 | 베기(slash), X자 베기(slash_x), 할퀴기(claw), 찌르기(pierce), 타격(hit), 강타(hit_heavy), 크리티컬(crit), 막기·챙(clash), 폭발(explosion), 작은 폭발(explosion_small), 충격파(바닥)(shockwave), 충격 링(shock_ring), 2연 베기(slash_double), 회전 베기(slash_spin), 내려베기(slash_down), 일섬(slash_flash), 연타(combo_hits), 주먹 타격(punch), 내려찍기(smash), 물기(bite), 화살 꽂힘(arrow_hit), 총탄 착탄(bullet_hit), 완벽 패링(parry), 연속 찌르기(stab_multi) |
| 불 | 20 | 불기둥(fire_pillar), 화염 폭발(fire_burst), 화염 고리(flame_ring), 점화(ignite), 불의 벽(fire_wall), 불씨 오라(embers), 화염 방사(fire_breath), 운석(meteor), 불 회오리(fire_tornado), 불바닥(scorch), 화염 탄(fire_bolt), 화염 베기(fire_slash), 화염 대폭발(fire_boom), 화염 보호막 (반복)(fire_shield), 화염 무기 부여 (반복)(fire_enchant), 화염 광선(fire_beam), 화염 덫(fire_trap), 화염 구슬 회전 (반복)(fire_orbs), 화염 마법진(fire_circle), 화염 표식 (반복)(fire_mark) |
| 얼음 | 20 | 얼음 가시(ice_spike), 얼음 파편(ice_burst), 서리 폭발(frost_nova), 빙결(freeze), 고드름 낙하(icicle_drop), 냉기 오라(frost_aura), 눈보라(blizzard), 얼음 결정(ice_crystal), 냉기 탄(ice_bolt), 냉기 베기(ice_slash), 냉기 보호막 (반복)(ice_shield), 냉기 무기 부여 (반복)(ice_enchant), 냉기 광선(ice_beam), 냉기 분사(ice_breath), 냉기 장벽(ice_wall), 냉기 덫(ice_trap), 냉기 구슬 회전 (반복)(ice_orbs), 냉기 마법진(ice_circle), 냉기 장판 (반복)(ice_field), 냉기 대폭발(ice_boom) |
| 번개 | 20 | 낙뢰(lightning_strike), 감전 타격(zap), 전기 줄기(chain_arc), 뇌전구(thunder_ball), 정전기 오라(static_aura), 뇌격 폭발(thunder_burst), 전기장(electric_field), 뇌전 탄(thunder_bolt), 뇌전 베기(thunder_slash), 뇌전 보호막 (반복)(thunder_shield), 뇌전 무기 부여 (반복)(thunder_enchant), 뇌전 광선(thunder_beam), 뇌전 분사(thunder_breath), 뇌전 장벽(thunder_wall), 뇌전 덫(thunder_trap), 뇌전 구슬 회전 (반복)(thunder_orbs), 뇌전 마법진(thunder_circle), 뇌전 표식 (반복)(thunder_mark), 뇌전 감옥(thunder_prison), 뇌전 파동(thunder_wave) |
| 물 | 20 | 물보라(splash), 물 폭발(water_burst), 해일(tidal_wave), 물방울 감옥(water_prison), 소용돌이(whirlpool), 물기둥(geyser), 물 탄(water_bolt), 물 베기(water_slash), 물 보호막 (반복)(water_shield), 물 무기 부여 (반복)(water_enchant), 물 광선(water_beam), 물 분사(water_breath), 물 장벽(water_wall), 물 덫(water_trap), 물 구슬 회전 (반복)(water_orbs), 물 마법진(water_circle), 물 장판 (반복)(water_field), 물 오라 (반복)(water_aura), 물 비(water_rain), 물 구체 (반복)(water_orb) |
| 땅 | 20 | 바위 가시(rock_spike), 지진(earthquake), 낙석(rock_fall), 흙먼지(dust_cloud), 모래 폭풍(sand_storm), 돌벽(stone_wall), 대지 탄(earth_bolt), 대지 베기(earth_slash), 대지 보호막 (반복)(earth_shield), 대지 무기 부여 (반복)(earth_enchant), 대지 분사(earth_breath), 대지 덫(earth_trap), 대지 구슬 회전 (반복)(earth_orbs), 대지 마법진(earth_circle), 대지 표식 (반복)(earth_mark), 대지 감옥(earth_prison), 대지 대폭발(earth_boom), 대지 오라 (반복)(earth_aura), 대지 분출(earth_geyser), 대지 작렬(earth_blast) |
| 바람 | 20 | 바람 칼날(wind_slash), 회오리(tornado), 돌풍(gust), 바람 고리(wind_ring), 꽃잎 바람(leaf_storm), 바람 탄(wind_bolt), 바람 보호막 (반복)(wind_shield), 바람 무기 부여 (반복)(wind_enchant), 바람 광선(wind_beam), 바람 분사(wind_breath), 바람 장벽(wind_wall), 바람 덫(wind_trap), 바람 구슬 회전 (반복)(wind_orbs), 바람 마법진(wind_circle), 바람 표식 (반복)(wind_mark), 바람 감옥(wind_prison), 바람 대폭발(wind_boom), 바람 오라 (반복)(wind_aura), 바람 분출(wind_geyser), 바람 작렬(wind_blast) |
| 어둠 | 20 | 어둠 폭발(dark_burst), 그림자 가시(shadow_spikes), 저주 표식(curse_mark), 공허 균열(void_rift), 영혼 흡수(soul_drain), 암흑 기둥(dark_pillar), 그림자 속박(shadow_bind), 암흑 탄(dark_bolt), 암흑 베기(dark_slash), 암흑 보호막 (반복)(dark_shield), 암흑 무기 부여 (반복)(dark_enchant), 암흑 광선(dark_beam), 암흑 분사(dark_breath), 암흑 장벽(dark_wall), 암흑 덫(dark_trap), 암흑 구슬 회전 (반복)(dark_orbs), 암흑 마법진(dark_circle), 암흑 장판 (반복)(dark_field), 암흑 대폭발(dark_boom), 암흑 오라 (반복)(dark_aura) |
| 신성 | 20 | 빛기둥(holy_pillar), 성광(holy_star), 후광(halo), 천벌(smite), 빛 줄기(light_rays), 성역(sanctuary), 깃털(feathers), 신성 탄(holy_bolt), 신성 베기(holy_slash), 신성 보호막 (반복)(holy_shield), 신성 무기 부여 (반복)(holy_enchant), 신성 광선(holy_beam), 신성 장벽(holy_wall), 신성 덫(holy_trap), 신성 구슬 회전 (반복)(holy_orbs), 신성 마법진(holy_circle), 신성 표식 (반복)(holy_mark), 신성 감옥(holy_prison), 신성 대폭발(holy_boom), 신성 파동(holy_wave) |
| 독 | 20 | 독구름(poison_cloud), 산성 튀김(acid_splash), 독 폭발(poison_burst), 독 웅덩이(toxic_pool), 독침(poison_sting), 맹독 탄(poison_bolt), 맹독 베기(poison_slash), 맹독 보호막 (반복)(poison_shield), 맹독 무기 부여 (반복)(poison_enchant), 맹독 광선(poison_beam), 맹독 분사(poison_breath), 맹독 장벽(poison_wall), 맹독 덫(poison_trap), 맹독 구슬 회전 (반복)(poison_orbs), 맹독 마법진(poison_circle), 맹독 표식 (반복)(poison_mark), 맹독 대폭발(poison_boom), 맹독 오라 (반복)(poison_aura), 맹독 비(poison_rain), 맹독 분출(poison_geyser) |
| 자연 | 20 | 가시덩굴(thorn_vine), 나뭇잎 폭발(leaf_burst), 꽃 피움(flower_bloom), 뿌리 속박(root_bind), 포자(spores), 자연 탄(nature_bolt), 자연 베기(nature_slash), 자연 보호막 (반복)(nature_shield), 자연 무기 부여 (반복)(nature_enchant), 자연 광선(nature_beam), 자연 분사(nature_breath), 자연 장벽(nature_wall), 자연 덫(nature_trap), 자연 구슬 회전 (반복)(nature_orbs), 자연 마법진(nature_circle), 자연 표식 (반복)(nature_mark), 자연 대폭발(nature_boom), 자연 오라 (반복)(nature_aura), 자연 비(nature_rain), 자연 파동(nature_wave) |
| 비전 | 20 | 마법진(magic_circle), 마법진(반복)(magic_circle_loop), 비전 폭발(arcane_burst), 룬 폭발(rune_burst), 별똥별(star_fall), 차원문(portal), 봉인 문양(glyph_seal), 비전 탄(arcane_bolt), 비전 베기(arcane_slash), 비전 보호막 (반복)(arcane_shield), 비전 무기 부여 (반복)(arcane_enchant), 비전 광선(arcane_beam), 비전 분사(arcane_breath), 비전 장벽(arcane_wall), 비전 구슬 회전 (반복)(arcane_orbs), 비전 표식 (반복)(arcane_mark), 비전 감옥(arcane_prison), 비전 대폭발(arcane_boom), 비전 오라 (반복)(arcane_aura), 비전 파동(arcane_wave) |
| 도트 데미지 | 20 | 화상 (지속)(burn_status), 화상 피해(burn_tick), 중독 (지속)(poison_status), 중독 피해(poison_tick), 출혈 (지속)(bleed_status), 출혈 피해(bleed_tick), 저주 (지속)(curse_status), 저주 피해(curse_tick), 감전 (지속)(shock_status), 감전 피해(shock_tick), 동상 (지속)(frostbite_status), 동상 피해(frostbite_tick), 부식 (지속)(acid_status), 부식 피해(acid_tick), 부패 (지속)(rot_status), 부패 피해(rot_tick), 마나 연소 (지속)(manaburn_status), 마나 연소 피해(manaburn_tick), 파멸 표식 (지속)(doom_status), 파멸 폭발(doom_tick) |
| 상태이상 | 20 | 기절(stun), 수면(sleep), 침묵(silence), 혼란(confuse), 매혹(charm), 공포(fear), 둔화(slow), 실명(blind), 도발(taunt), 석화(petrify), 넉백(knockback), 에어본(knockup), 끌어당김(pull), 넘어짐(trip), 변이(polymorph), 마비 (지속)(paralyze), 시간 정지 (지속)(time_stop), 무장 해제(disarm), 사슬 속박 (지속)(chain_bind), 추방(banish) |
| 버프·디버프 | 20 | 공격력 증가(atk_up), 방어력 증가(def_up), 속도 증가(spd_up), 공격력 감소(atk_down), 방어력 감소(def_down), 속도 감소(spd_down), 기 모으기(power_up), 보호막(shield_bubble), 보호막 깨짐(barrier_break), 강화 빛(buff_glow), 무적(invincible), 정화(cleanse), 치명타 증가(crit_up), 회피 증가(evasion_up), 흡혈 (지속)(lifesteal_aura), 반사막 (지속)(reflect_shield), 분노 (지속)(rage), 은신(stealth), 취약 (지속)(vulnerable), 가속 (지속)(haste_aura) |
| 회복 | 20 | 회복(heal), 대회복(heal_big), 광역 회복(heal_aoe), 마나 회복(mana_restore), 부활(revive), 재생 (지속)(regen), 회복 틱(heal_tick), 치유의 비(heal_rain), 치유 파동(heal_wave), 치유 마법진(heal_circle), 치유 광선(heal_beam), 물약 마심(potion_drink), 자연 치유(nature_heal), 성스러운 빛(holy_light), 마나 재생 (지속)(mana_regen), 대회복 폭발(heal_burst), 치유 거품 (지속)(heal_bubble), 흡수 회복(drain_heal), 치유 토템 (지속)(heal_totem), 단체 회복(group_heal) |
| 광역 마법 | 20 | 메테오 샤워(meteor_shower), 지옥불(inferno), 뇌우(thunderstorm), 화살비(arrow_rain), 고드름비(icicle_rain), 심판(holy_judgment), 독 장판(poison_field), 블랙홀(black_hole), 대폭발(big_explosion), 연쇄 폭발(chain_explosion), 별비(star_rain), 대충격파(mega_nova), 경고 원(warning_circle), 조준 표시(target_mark), 거대 운석(giant_meteor), 균열(fissure), 산성비(acid_rain), 고리 폭발(ring_blast), 축성(consecrate), 중력장(gravity_well) |
| 투사체 | 20 | 불덩이 투사체(proj_fire), 마법탄 투사체(proj_orb), 화살(proj_arrow), 얼음 창(proj_ice), 돌덩이(proj_rock), 바람 칼날(proj_wind), 저주탄(proj_dark), 빛의 창(proj_holy), 뇌전탄(proj_thunder), 수리검(proj_shuriken), 폭탄(proj_bomb), 물방울탄(proj_water), 산성탄(proj_acid), 나뭇잎 날(proj_leaf), 음표탄(proj_note), 대형 화염구(proj_meteor_big), 별탄(proj_star), 거품탄(proj_bubble), 깃털탄(proj_feather), 검기(proj_crescent) |
| 활 | 20 | 화살(arrow_plain), 속성 화살(arrow_elem), 정령 화살(arrow_spirit), 석궁 볼트(arrow_bolt), 발리스타 볼트(arrow_ballista), 폭탄 화살(arrow_bomb), 활 시위 모으기(bow_charge), 시위 놓기(bow_release), 꽂힌 화살(arrow_stuck), 관통 궤적(pierce_line), 화살 명중(arrow_impact), 빛의 화살(arrow_light), 바람 화살(arrow_wind), 신호 화살(arrow_whistle), 분열 화살(arrow_split), 사냥꾼의 표식 (지속)(hunter_mark), 속박 화살(arrow_pin), 화살 일제 사격 착탄(arrow_volley), 폭발 화살 착탄(arrow_explode), 활 기 모으기 (지속)(bow_glow) |
| 총 | 21 | 총구 섬광(권총)(muzzle_small), 총구 섬광(소총·샷건)(muzzle_big), 총구 섬광(연사)(muzzle_mg), 총구 섬광(에너지)(muzzle_laser), 총구 연기(muzzle_smoke), 총알(bullet), 예광탄(bullet_tracer), 대구경탄(bullet_heavy), 산탄알(pellet), 로켓(rocket), 수류탄(grenade), 레이저탄(energy_bolt), 플라즈마탄(plasma_ball), 탄피(권총)(casing_pistol), 탄피(소총)(casing_rifle), 탄피(샷건)(casing_shell), 도탄 불꽃(bullet_spark), 착탄 흙먼지(bullet_dust), 저격 착탄(sniper_impact), 레이저 명중(laser_hit), 관통 빔(beam_shot) |
| 창 | 20 | 창 찌르기(spear_thrust), 3연 찌르기(spear_triple), 난무 찌르기(spear_flurry), 창 휩쓸기(spear_sweep), 회전창(spear_spin), 돌진 찌르기(spear_charge), 드릴 찌르기(spear_drill), 도약 내려찍기(spear_dive), 투창(spear_throw), 창 꽂힘(spear_stuck), 솟구치는 창(spear_rise), 창비(spear_rain), 창끝 충격파(spear_wave), 반격 찌르기(spear_counter), 용창(spear_dragon), 뇌창(spear_lightning), 관통 섬광(spear_pierce_line), 창 회전 방어 (지속)(spear_guard), 올려베기(spear_sweep_up), 창 착탄(spear_impact) |
| 도끼·둔기 | 20 | 도끼 내려찍기(axe_chop), 대회전 베기(axe_cleave), 회오리 도끼 (지속)(axe_whirlwind), 투척 도끼(axe_throw), 쪼개기(axe_split), 망치 내려치기(hammer_smash), 대지 강타(hammer_quake), 망치 돌리기(hammer_spin), 올려치기(hammer_uppercut), 기절 강타(hammer_stun), 철퇴 타격(mace_bash), 몽둥이 딱(club_bonk), 방패 치기(shield_bash), 지면 강타 파편(ground_slam), 직선 충격파(shockwave_line), 광폭 연속 베기(axe_rage), 뇌신의 망치(hammer_thunder), 처형(axe_execute), 둔기 착탄(heavy_impact), 무기 파괴(weapon_break) |
| 단검·암살 | 20 | 단검 찌르기(dagger_stab), 연속 찌르기(dagger_flurry), 단검 베기(dagger_slash), 교차 베기(dagger_x), 기습(backstab), 암살(assassinate), 그림자 습격(shadow_strike), 독 칼날(poison_blade), 출혈 베기(bleed_cut), 칼춤(dagger_dance), 쿠나이(kunai_throw), 단검 회전 투척(dagger_spin), 부채 칼날(fan_of_knives), 연막탄(smoke_bomb), 암살 표식 (지속)(assassin_mark), 치명 일격(crit_slash), 쌍아(twin_fang), 단검 착탄(dagger_impact), 분신술(shadow_clone), 맹독 표식 (지속)(venom_mark) |
| 격투 | 20 | 잽(jab), 정권(straight), 어퍼컷(uppercut), 훅(hook), 발차기(kick), 돌려차기(roundhouse), 연타(combo_punch), 백열권(hundred_fists), 기공탄(ki_blast), 장풍(ki_wave), 기 모으기 (지속)(ki_charge), 장타(palm_strike), 드롭킥(dropkick), 팔꿈치 치기(elbow), 지면 내려치기(ground_pound), 카운터(counter_punch), 회전 돌려차기(spin_kick), 잡아 던지기(grab_throw), 주먹 착탄(knuckle_impact), 투기 (지속)(fury_aura) |
| 지팡이·완드 | 20 | 지팡이 휘두르기(staff_swing), 지팡이 내려찍기(staff_slam), 마력탄(wand_bolt), 완드 휘두름(wand_flick), 매직 미사일(magic_missile), 지팡이 끝 구슬 (지속)(staff_orb), 지팡이 충전 (지속)(staff_charge), 지팡이 광선(staff_beam), 마력 파동(staff_nova), 유도 구슬 (지속)(homing_orbs), 마력 연사(arcane_barrage), 지팡이 회전 (지속)(staff_twirl), 룬 타격(rune_strike), 책장 탄(book_page), 홀의 빛(scepter_light), 지팡이 꽂기(staff_plant), 반짝 마법(wand_sparkle), 마력 착탄(staff_impact), 정령탄(spirit_bolt), 별 낙하(star_drop) |
| 낫·채찍 | 20 | 낫 베기(scythe_reap), 낫 회전(scythe_spin), 수확(scythe_harvest), 사신의 낫(death_scythe), 낫 투척(scythe_throw), 사슬낫(chain_sickle), 채찍(whip_lash), 채찍 딱(whip_crack), 채찍 회전(whip_spin), 채찍 휘감기 (지속)(whip_bind), 쌍채찍(whip_double), 화염 채찍(fire_whip), 가시 채찍(thorn_whip), 전기 채찍(electric_whip), 낫 참격파(scythe_wave), 낫 올려베기(scythe_uppercut), 사신 표식 (지속)(reaper_mark), 영혼 거두기(soul_reap), 낫 착탄(scythe_impact), 채찍 난타(whip_flurry) |
| 투척 | 20 | 수리검(shuriken), 6갈래 수리검(shuriken6), 쿠나이 투척(kunai), 부메랑(boomerang), 차크람(chakram), 폭탄 투척(bomb_throw), 화염병(molotov), 화염병 깨짐(molotov_burst), 폭탄 폭발(bomb_blast), 그물(net_throw), 마름쇠(caltrops), 수리검 비(shuriken_rain), 다트(dart), 돌 던지기(rock_throw), 눈덩이(snowball), 눈덩이 맞음(snowball_hit), 물약 투척(potion_throw), 물약 깨짐(potion_splash), 도탄(ricochet), 투척 착탄(throw_impact) |
| 시전·차징 | 20 | 기 모으기(흡수)(cast_charge), 시전 섬광(cast_flash), 채널링(channel), 차지 링(charge_ring), 룬 회전(rune_orbit), 소환(summon), 무기 반짝임(weapon_glint), 손끝 마력 (지속)(cast_hand), 마법서 (지속)(cast_book), 시전 발산(cast_release), 기 모으기 (바람)(cast_wind_up), 뇌전 충전 (지속)(cast_thunder), 암흑 응축(cast_dark), 기도(cast_prayer), 원소 구슬 (지속)(cast_elements), 인 맺기(cast_seal), 시전 취소(cast_cancel), 시전 완료(cast_complete), 발밑 문양 (지속)(cast_ground), 하늘로 빛줄기(cast_skyward) |
| 이동 | 20 | 대시 먼지(dash_dust), 점프 먼지(jump_dust), 착지 먼지(land_dust), 순간이동 (사라짐)(teleport_out), 순간이동 (나타남)(teleport_in), 연막 펑(smoke_puff), 발걸음 먼지(footstep), 질주 선(speed_lines), 점멸(blink_flash), 구르기(roll_dust), 슬라이딩(slide_dust), 벽 차기(wall_kick), 2단 점프(double_jump), 잔상 대시(afterimage), 물 발걸음(water_step), 풀숲 바스락(grass_step), 눈 발자국(snow_step), 급정거(skid_stop), 그림자 이동(shadow_step), 날갯짓(wing_flap) |
| 보상 | 30 | 동전 회전(coin_spin), 동전 폭발(coin_burst), 보석 반짝(gem_sparkle), 별 터짐(star_burst), 레벨업(level_up), 상자 빛(chest_glow), 경험치 구슬(xp_orbs), 하트 획득(heart_pickup), 반짝이(sparkle), 탭(tap_ring), 꽃가루(confetti), 아이템 후광(item_glow), 해금(unlock), 동전 수집(coin_fly), 동전 비(coin_rain), 보석 폭발(gem_burst), 열쇠 획득(key_get), 물약 획득(potion_get), 보물상자 열림(chest_open), 선물 열기(gift_open), 드랍 빛기둥(drop_beam), 뽑기 섬광(gacha_flash), 카드 뒤집기(card_flip), 별점 (3개)(star_rating), 왕관(crown_get), 트로피(trophy_win), 메달(medal_get), 불꽃놀이(fireworks), 에너지 충전(energy_refill), 랭크 업(rank_up) |
| UI·글자 | 34 | 버튼 눌림(ui_btn_press), 버튼 강조(ui_btn_glow), 반짝 훑기(ui_shine), 알림 배지(ui_badge), 퀘스트 !(ui_exclaim), 퀘스트 ?(ui_question), 완료 체크(ui_check), 실패 X(ui_fail_x), 탭 유도(ui_pointer), 로딩(ui_loading), 게이지 채움(ui_gauge), 시간 경고(ui_timer_warn), 카운트다운 3·2·1(ui_countdown), 팝업 열림(ui_popup), NEW 표시(ui_new_tag), 잠김 (거절)(ui_lock_deny), PERFECT(txt_perfect), GREAT(txt_great), GOOD(txt_good), MISS(txt_miss), COMBO(txt_combo), WIN(txt_win), LOSE(txt_lose), CLEAR(txt_clear), LEVEL UP(txt_levelup), READY(txt_ready), GO!(txt_go), FIGHT!(txt_fight), K.O.(txt_ko), MAX(txt_max), BONUS(txt_bonus), FEVER(txt_fever), WARNING (반복)(txt_warning), VS(txt_vs) |
| 소멸 | 20 | 퇴장 연기(death_poof), 영혼 상승(soul_rise), 분해(disintegrate), 묘비(grave), KO(ko_burst), 어둠 소멸(dark_dissolve), 산산조각(shatter_death), 타서 재가 됨(burn_death), 감전사(shock_death), 석화 붕괴(stone_crumble), 녹아내림(melt_death), 동전 쏟고 사라짐(coin_death), 반짝이며 사라짐(sparkle_fade), 픽셀 폭발(pixel_burst), 보스 격파(boss_death), 승천(ascend_death), 슬라임 터짐(slime_splat), 뼈 무더기(bone_pile), 꽃잎 흩날림(petal_death), 기계 고장 폭발(mech_death) |

- anchor(붙는 곳): feet 발밑 / center 몸 가운데 / head 머리 위 / area 범위 중심 / projectile 투사체 / screen 화면
- 반복(loop) 이펙트: 상태·장판·투사체·오라. 게임에서 끌 때 `stop_fx()` / `.stop()`
- 방향 있는 이펙트(베기·찌르기·투사체·화염 방사)는 오른쪽 기준. rotation·flip 으로 방향 바꾸기

## 새 이펙트·색 추가

- 색: `tools/pxcore.py` 의 `PALETTES` (M 6색 밝은→어두운, A 4색, S 연기 4색)
- 이펙트: `tools/fx_*.py` 에 `@effect(...)` 함수. 레시피는 `tools/recipes.py`
  (burst 타격 / pillar 기둥 / spikes 가시 / nova 충격파 / rain 쏟아짐 / aura_loop 오라 / tick_pop 틱 / cloud_loop 구름 / magic_circle 마법진 / vortex 소용돌이 / projectile 투사체 / puffs 연기)
- 다시 만들기: `python tools/build.py --review` → `python tools/build_lab.py`
