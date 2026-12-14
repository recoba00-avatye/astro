# Claude Code 인계 문서

이 문서를 `TODO.md`와 함께 먼저 읽고 작업을 이어가세요.

## 저장소

- 로컬 경로: `C:\Users\user\Desktop\도트`
- Git 원격: `https://github.com/recoba00-avatye/astro.git`
- 브랜치: `main`
- 게임 PWA: `demo/`
- 최신 버전: v142 (SW 캐시 `ashen-relic-v142`, 음악 `ashen-relic-music-v2`). 앱 파일을 고치면 `demo/sw.js`의 캐시 이름을 올리세요. 같은 번호를 두 PR이 쓰면 기존 설치본에 반영이 안 되니(v138/v139 사례) 병합 전에 main의 번호를 확인할 것
- 다음 우선 작업: `TODO_LIST.md`의 1순위(v142 수정분 실기기 재확인), 이어서 밸런스 미세 조정·보스 일러스트 등 2순위
- 1차 실기기 테스트(12/14, 사용자)는 큰 문제 없이 끝났습니다
- 최신 커밋은 `git log -1 --oneline`으로 확인하세요. 작업 전 `git status --short`를 확인하고, 기존 사용자 변경 사항을 덮어쓰지 마세요.

## 이번 인계의 구현

- 스킬별 실제 사거리/범위와 스킬 버튼 표시: 신성 탄 700, 성화 폭발 반경 150, 천벌 620, 치유/수호 장막은 자신 대상
- 스킬북 드롭: 화염구와 수호의 장막을 배우고 인벤토리의 습득 스킬 목록에서 Q/F/E/R에 장착
- 가방에 장착 중인 부위보다 능력치가 높은 장비는 “상향” 배지로 표시
- 일반 몬스터 초기 9마리, 최대 18마리, 스폰 주기 단축
- 화면 프레임과 모바일 조작을 기기 좌우 가장자리에서 띄우고 가로형 안전 여백 적용
- 디아블로 고대 보장 보상, 승리 화면, 파밍 계속/재도전 선택 추가
- PWA 캐시 버전은 `demo/sw.js`에 기록되어 있음(현재 `ashen-relic-v66`, 음악은 별도 캐시 `ashen-relic-music-v1`). 앱 파일 수정 시 버전을 올립니다.
- 캠페인 5장 `CHAPTERS`(`abil`로 보스 패턴, `final` 최종장, `mobHue`), 테마 15개 `THEMES`, 난이도 `DIFF`(노멀/나이트메어/헬/고행), 난이도별 웨이포인트 `maxDepths`, 다음 난이도 이동 `setDifficulty(i,silent)`
- 마을 `goTown`/`leaveTown`/`toggleTown`(던전 상태는 `dungeonSnap`에 보관), `townLayout`, `NPC_DEFS`/`talkNpc`/`drawTown`. 안전 영역 CSS 변수 `--sa-t/r/b/l`
- 맵 테마 `THEMES`(`themeOf`, `makeFloorAtlas`, `decorateFloor`), 조명 `drawLighting`(`world.lights`, `lightXf`), 횃불 `world.fires`, 상자 `world.chests`. 몬스터 역할 `FOE`/`ROLE_UI`
- 원거리 몹(구 `RANGED`, 현재 `FOE`의 caster), 보스 패턴 `bossKind`(0 소환 `summonAdds`, 1 독 웅덩이 `hazards`/`drawHazards`, 2 화염 고리 `pierce` 투사체)
- 물약 `usePotion`/`potionCd`, 큰 지도 `drawBigMap`/`bigMap`, 창고 `stash`(저장), 유니크 `spawnUnique`/`UNIQUES`, 스토리 `STORY`/`showStory`(`storySeen` 저장). QA용 `?debug` 쿼리로 `window.__game` 노출
- 챕터 `CHAPTERS`(3층 단위, `chapterInfo`/`floorInChapter`/`isFinalFloor`/`cycleOf`), 층 생성 `generateLayout`(64×46)·`populateFloor`·`world.stairs`, 웨이포인트(`maxDepth` 저장). 손으로 만든 1층 맵 `handLayout`은 더 이상 쓰지 않음
- 사운드는 `SFX.play(name)`(Web Audio 절차 생성, 파일 없음)·`SFX.startAmbient()`, 화면 연출은 `hurtFlash`/`screenFlash`/`hitStop`
- 난이도 `DIFF`(`difficulty`/`diffMax` 저장)와 세트 장비 `SETS`(`setOn(key,n)`으로 효과 판정)
- 야영지(`openCamp`/`renderCamp`: 상인 `SHOP`, 도박 `gamble`, 정복자 `PARAGON`)와 레벨 상한 `LEVEL_CAP=50`(시작 레벨 1, `xpNeed`). 정복자 진행은 저장되고 새 영웅에게도 유지
- 새 직업 스킬 룬은 `genSkill` 안의 표 `M`(스킬→룬→`g` 수정)으로 적용. 추가 키: `leech/leechMax`(적중 회복), `stun`, `rot`(저주 독), `mr`(표식 범위), `nr/nmul`(버프 시 주변 피해), `rage`, `manaHit`, `heal`. 야만용사 회오리는 cast의 `whirl`에서 `wr`로 처리
- 스킬 룬(`RUNES`, `rune()`, `skillCd`/`skillCost`)과 장착 장비 강화·재련(`upgradeGear`/`enchantGear`). 룬 선택과 강화 단계는 저장됨
- 직업 선택(힐러/기사)과 기사 근접 전투·분노 자원·직업별 전설. 직업 정의는 `app.js`의 `CLASSES`, 기사 스프라이트는 `demo/assets/knight/`, 근접 이펙트 7종은 `PixelFX_v4`에서 `demo/pixel_fx`로 복사
- 균열식 층 진행(정화 진행도 → 균열 수호자 → 다음 층), 2층부터 무작위 맵, 층별 스케일링, 탐색형 미니맵, 히트스톱·넉백·생명 구슬. 보스는 더 이상 타이머로 나오지 않음
- 디아블로식 전리품(등급·옵션·전설 능력·바닥 이름표·빛기둥·판매)과 챔피언 몬스터 추가. 규칙은 `TODO.md`의 “아이템 규칙”
- 가방 장비 칸에 장착 장비 대비 공격/방어/종합 증감 표시, 인벤토리 모달의 가방 개수(`#bagItemsCount`) 갱신과 “상향” 배지 위치 수정

- 특성 트리 `TREE`(직업별 3탭, 노드 `{id,r,c,lv,req,max,per}`), 랭크 `talents`/`talentPts`/`talentFree`(무료 1랭크 스킬)/`talentBonus`(기술서 포인트) 저장. 배율 `skMul(name)`(cast 안의 모든 `state.power`에 적용), `basicMul`, `rageMul`, `tr(id)`, 룬 해금 `runeReq`. UI `openTree`/`renderTree`/`invest`/`resetTree`, HUD `#treeOpen`
- 타이틀 `showTitle(hadSave)`, 프롤로그 `showPrologue`, 챕터 인트로 `showStory`→`cine(opts)`(`#cine`, `[data-story-go]`), 전투 개시 `battleStart(sub)`, 세계관 텍스트 `LORE`/`PROLOGUE`. 타이틀을 거치기 전(`booted=false`)에는 저장하지 않음. 새 게임은 저장 삭제 후 `sessionStorage['ar-boot']='new'`로 새로고침
- 평타 버튼 `buttonAttack`/`whiff`(`attackHeld` 누르고 있는 동안 반복), 돌진 대상 `chargePick`/`clearLine`, 방향 맞춘 먼지 `dustFx`
- 밸런스: 적 생명력 `3×(1+0.4×(층-1))×난이도`, 적 피해 층당 +18%, 장비 공격 `(20+ilvl×6)×배율`/방어 `(10+ilvl×3)×배율`. 야영지 '플레이 기록' 탭(층별 시간·처치·사망·물약·DPS·받은 DPS, JSON 복사)으로 실플레이 데이터 수집

- 음악 파일 `MFILE`(상황→파일·루프 길이), `MUSIC.getBuf/playFile/stopFile`(AudioBufferSourceNode loop, loopStart 0.5). 곡을 바꾸려면 `tools` 없이 m4a를 같은 규칙(앞뒤 0.5초 여분)으로 만들고 `MFILE` 루프 길이를 고칠 것
- 음악 `MUSIC`(`TRACKS`/`MODES`, `start/stop/pick/update/tick`, 음악 버스 `SFX.mlp`(덕킹 로우패스)→`SFX.mgain`), 몬스터 음성 `CRY`/`cry(e,kind)`(`SFX.voice`), 탭음 `tap`

- 성소 `SHRINES`/`useShrine`/`drawShrines`(`world.shrines`, `decorateFloor`에서 생성), 버프 `buffs`/`updateBuffBar`. 보석 `GEMS`/`makeGem`/`gemGrade`/`socketGem`/`combineGem`/`sellGem`, 장비 `sockets`·`gems`(합산은 `recalcEquipment`의 `sum`). 새 스킬 chain/judgment/bless/whirl/bash(`defs`에 `Object.assign`, 번개 선 `arcs`). 사거리 `RANGE_T`/`RADIUS_T`(칸), `tl()`, 시야 `losOk(e)`, 범위 표시 `showRange`/`showSkillRange`/`drawRangeView`, 몸통 분리 `separateBodies`, 몹 사거리 `foeReach`/`foeRange`/`foeBody`(`FOE`의 reach/range/body)

- 용병 `merc`/`MERC_TYPES`/`hireMerc`/`reviveMerc`/`mercUpdate`/`drawMerc`/`updateMercHud`/`mercCampHtml`(저장 `merc:{type,dead,hp}`), 야영지 NPC `merc`. 몬스터 어픽스 `MODS`/`e.mods`/`modHurt`/`modHit`/`modDeath`/`modTick`/`modTeleport`, 디버프 `debuffs`(chill/burn), 저주 `curseNear`

- 능력치 `attr`/`attrPts`/`ATTR`/`spendAttr`/`renderAttr`(특성 창 treeTab 3), 평타 속도 `atkMul()`. 룬 `RUNE_ITEMS`/`RUNE_BY`/`makeRune`/`runeTier`/`runeBonus`, 룬워드 `RUNEWORDS`/`checkRuneword`(희귀도 `룬워드`, 새 옵션 키 powPct/hpPct/defPct/dr은 `AFFIX`에 slots:[]로 등록되어 무작위 옵션에는 안 나옴), 도감 `rwCampHtml`

- 보스 고유 기술 `bossTick`/`bossSpecial`(e.bossKind 0~4), 예고 `bossFx`/`bossTell`/`drawBossFx`, 번개 줄기 `beams`, `segDist`. 성유물 퀘스트 `RELIC_Q`/`relicKey`(questDone에 F=발견·D=완료 키 저장)/`findRelic`/`turnInRelics`(goTown 후 자동)/`relicAttrBonus`. 디버그 `__game.dbg`

- 특수 던전 `special`(kind elite/rune/uber, retFloor/retSnap 보관)·`SPECIALS`·`enterSpecial`/`populateSpecial`/`specialTick`/`specialDone`/`exitSpecial`/`drawExitPortal`(world.exitPortal), 일일 횟수 `specialDaily`(저장), 열쇠 `KEYS`/`dropKey`(아이템 type `key`). 부적 `makeCharm`/`makeTorch`/`CHARM_POOL`(type `charm`, recalcEquipment가 가방의 부적 합산), 옵션 mf/gf/allsk(`state.mf/gf/allsk`). 전문화 `SPEC`/`specInfo`/`specTitle`/`specMul`(skMul에 곱함). 특수 던전 중 저장되는 층은 retFloor

- 특수 던전 정의 `SPECIALS`(obj: boss/guard/timed/rift/rush/uber, mul: rune/gem/charm/gold 배율, luck: 희귀도 보너스, per: 하루 횟수), `spMul`/`spLuck`, `spawnWorldBoss`/`spawnRushBoss`/`specialBossDown`, 타이머 `special.t`/`updateSpTimer`(#spTimer), 수호자 `e.guardian`, 황금 몹 `e.goldy`

- 장비 칸 `GEAR_SLOTS`(equipment 키 10개: ring1/ring2 포함), 아이템 부위 `ITEM_SLOTS`(ring 하나), `SLOT_STAT`/`SLOT_W`/`rollSlot`/`slotIcon`(아이콘 -1·-2는 `drawSlotGlyph`), 반지 칸 선택 `slotKeyFor`, 비교 대상 `eqFor`, 평타 속도 `state.aspd`

- 스프라이트 배율 `SPR=.75`(몬스터 `drawEnemy`·소환수·영웅 `makeHero` scale/fx_scale/body에 곱함). 몸통·사거리 `FOE` body/reach, `foeReach`/`foeBody` 기본값, 근접 판정 +11, 투사체 피격 반경 17도 함께 75~80%로 축소
- 보석 세공 `CUBE`(제작식 12종: 승급·혼합 승급·변환·다이아몬드·해골·소켓 뚫기·보석 회수·룬 승급/분해/정제·부적 재감정·보석 연금), 야영지 탭 `cube`(`cubeCampHtml`/`runCube`). 제작 전용 보석은 `GEMS`의 `craft:1`(무작위 드롭 제외), 아이콘은 `ico`
- 도트 VFX 연출 `fxAt`(없는 이펙트면 무시)/`fxMoment(levelup|paragon|clear|victory|boss)`/`fxDeath`/`fxCrit`/`fxShrine`. PixelFX_v4에서 29종을 `demo/pixel_fx/sheets`로 복사하고 manifest.json·manifest-inline.js에 병합

- v92: 층 지도는 입장마다 무작위(`floorSeed`, `buildDungeonTiles`에서 새로 뽑음, 테마는 층 번호 기준 유지). 상자는 가까이 가면 `#chestOpen` 버튼(G 키·상자 클릭)으로 `openChest` → '띠링'(`SFX ding`) + 아이템 포물선 등장(`popLoot`, loot의 `pop/z`). 장착보다 좋은 장비 드롭 시 중앙 알림 `upgradeAlert`(`#upAlert`), 드롭 효과음 `drop`/`drop_rare`/`upgrade`

- v98: 길잡이 칩 `#nextGuide`(`guideNow`/`guideTick`, 0.5초마다 갱신): 사망 후 장비 교체·강화 권유 → 상향 장비 → 남은 포인트 → 현상금 수령 → (마을) 던전 이어하기 / (던전) 보스·계단·정화+퀘스트 진행. 성장 반응: `spendAttr`/`invest`/`openTree`/`closeTree`를 같은 블록에서 감싸 변화량 떠오르는 글자(`growFloat`)·하단 배너·능력치 ▲ 표시, 창 닫을 때 `say` 요약. QA `__game.grow`(pts/lv/death/guide)

- v138 거너(`gunner`, 은빛 총잡이): `CLASSES.gunner.gun`이면 평타가 `gunBasic`(히트스캔). 총은 스프라이트에 없고 `drawHeroGun`이 손 위치표 `GUN_HAND`(LPC 석궁 레이어 중심, `tools/lpc_mercs/gunner.py`로 재생성)에 `GUN_ART` 도트 권총을 그림. 반동 `gun.kick`·`withGunRecoil`, 탄피 `gunShells`(바닥 튕김·'shell' 효과음), 예광탄 `gunTr`, 연기 `gunSmoke`, 수류탄 `gunNades`. 스킬 kind `shot/nade/tumble/burst`는 `gunKinds`, 룬은 `GUN_RUNE`. 초상화는 사용자가 준 그림(`assets/portraits/gunner.jpg`)

## 현재 제약/미완료

- 가방, 장비, 물약, 습득 스킬·슬롯, 레벨/XP/기본 공격력/최대 HP는 `localStorage` 키 `ashen-relic-save-v1`에 저장됩니다(변경 시·5초마다·페이지 숨김 시). “다시 시작”은 저장도 초기화합니다. 스킬 칸별 자동 설정은 `ashen-auto-slots`에 저장되지만, 전체 '스킬 자동/수동' 토글(`autoSkills`)은 아직 저장하지 않습니다(새로 열면 자동).
- PWA 업데이트 알림·모바일 레이아웃·사망/부활은 12/14 사용자 실기기 테스트에서 확인됨.
- 헤드리스 확인: `python -m http.server`로 `demo/`를 띄우고 `?debug`로 열면 `window.__game`(버전별 QA 훅)이 노출됩니다. 내부 함수가 필요하면 테스트용 복사본에서 노출 줄을 덧붙여 쓰고, 원본에는 넣지 마세요.

## 로컬 실행

저장소 루트에서 PowerShell:

```powershell
python -m http.server 8765 --directory demo
```

브라우저에서 `http://localhost:8765`를 여세요. 설치형 PWA, 서비스 워커 업데이트, 모바일 세이프 에어리어는 HTTPS 배포 주소 또는 모바일 Chrome에서 확인하세요.

## Git 작업

```powershell
git status --short
git log -5 --oneline
git pull --ff-only origin main
```

변경 후 사용자가 요청한 경우에만 커밋/푸시하세요. `.git` 인덱스 쓰기가 거부되면 `git add` 권한 승인을 받고 재시도하세요. 원격 URL에 자격 증명을 넣지 마세요.

## v62 UI 컴팩트 패스
- style.css 끝 `v62 compact UI` 블록이 최종 오버라이드(대부분 !important). 가방: header display:contents → 그리드 영역 head/tabs/x, pane 전체 폭. 야영지: 열 96px 탭 + 헤더(제목·상태·소리·닫기). 아이템 카드 ::after 힌트 숨김.
- SW 캐시 ashen-relic-v66

## v63 아트 교체
- 캐릭터: assets/{knight,healer,merc_spear,merc_nun}/ 8열x4행(위·대각·아래·옆) 192px 셀, pivot [96,126], scale 1.12. portrait.png는 초상화.
- 몬스터: assets/monsters/<종>/{Idle,Walk,Attack,Hurt,Dead}.png, 4행(위·왼·아래·오른) 192px 셀. species.lpc=true면 enemyRow(e)로 방향 행 선택.
- 아이콘: assets/ui/icons.png(64px, 16열) + JS ICO 맵, gi(key,cls)/itemIco(item)/drawIco(). 출처 assets/CREDITS_ART.md.
- 타격감: PixelChar.silhouette(img,color) 캐시로 흰 번쩍임/외곽선. SW는 allSettled로 설치(없는 파일 때문에 설치 실패하던 문제 수정).
- 생성 스크립트는 클라우드 작업공간(/home/claude/w/lpc, /home/claude/w/icons)에만 있음.
- SW 캐시 ashen-relic-v66

## v64 가방 칸·팝업, HUD
- renderInventory가 카드 HTML을 cell._full에 보관하고 칸에는 itemTile()만 그림. 칸 클릭 → openItemPop(cell) → #itemPop(.inventory-card 안)에 _full과 장착 비교를 그림. 기존 data-equip 등 버튼 처리 그대로, 렌더 후 refreshItemPop()이 팝업 갱신/닫기.
- HUD: .hud-btns 컨테이너(가방·야영지·특성), #hudPortrait, 모바일에서 .frame-top을 상단줄로. CSS는 style.css 끝 v64 블록.
- SW 캐시 ashen-relic-v66

## v65 던전 타일
- assets/tiles/floors.png: 테마별 256x128(8x4칸) 세로로 16줄(THEMES 15 + 야영지). walls.png: 테마별 128x64(정면 4 + 윗면 4). TI=THEMES.indexOf(T)(야영지 15)로 줄 선택, 없으면 예전 절차 생성으로 대체.
- props.png 32px 12칸(PROP_SETS wood 0~5, pots 6~11), chest.png(닫힘 0, 열림 24), fire.png 예전 fire_animation과 같은 배치.
- SW 캐시 ashen-relic-v66

## v66
- pickRules(localStorage ashen-relic-pick), pickCat/pickRuleFor, openPickPop(가방 #filterBtn). 무시는 l.skip으로 끌어당김/줍기 제외, 바닥에 반투명.
- 창고: stashRow가 타일, #campPop(openStashPop/closeStashPop).
- SW 캐시 ashen-relic-v66


## v67 (2026-12-11) 새 직업 4종
- 강령술사(망자의 사도: 뼈 창·해골 소환·저주·시체 폭발), 궁수(그림자 사냥꾼: 다중 사격·화살비·구르기·저격), 원소술사(폭풍의 마녀: 얼음 화살·서리 고리·순간이동·유성), 야만용사(피의 광전사: 회오리·도약·함성·처형)
- 범용 스킬 엔진 genSkill(effect:'gen'), 소환수 minions[], 적 상태 chill/curseT/dotT, 범용 패시브 gp(kind)
- 직업별 장비 이름 CLASS_BASES·아이콘 SLOT_ICO, 아이콘 아틀라스 11행, sw v67


## v70 (2026-12-11)
- 버그: 아이템 획득 시 item_glow(반복 이펙트)가 영구히 남던 문제 → pixel_fx.play에서 manifest 기본 반복 이펙트는 자동 종료(2회 재생)
- 밸런스: 해골 피해 .32→.24·소환 60, 얼음 화살 24, 유성 2.6, 저격 45, 다중 사격 .5/22, 야만용사 hp1450·근접 1.1
- 효과음: 타격·치명타·처치 볼륨 상향, 새 직업 전용 SFX(arrow/ice/shatter/bone/raise/curse/poison/zap/blink/meteor_fall/boom/axe/roar/roll)
- 직업별 전설 3종(necro_l1~barb_l3)·세트 4종(grave/hunt/tempest/immortal)
- 용병 추가: 바람의 궁수(archer)·서리 마법사(mage)
- 옛 에셋 삭제: craftpix, pixel_monsters, enemy, items, ui/skill_icons·ui_icons, dungeon_floor_atlas (22MB→14MB)
- v75: 직업별 고대 유물 `ANCIENT`/`makeAncient`(아이템 `ancient` 키 저장), 직업 업적은 `ACH`의 `cls` 항목 + 스킬 사용 횟수 `stat('sk_'+name)`(`CLASS_ACH_SK`)·`boss_<직업>`. 저장 내보내기/가져오기 `exportSave`/`importSave`(야영지 log 탭, `SAVE_PREFS`). 용병 장비 `mercGear`/`MERC_SLOTS`/`mgSum`/`mercDmg`/`mercTake`/`mercEquip`/`mercUnequip`/`mercGearHtml`(저장 `mercGear`). 음악은 Windows MediaTranscoder로 AAC 64kbps 재인코딩, 음악 캐시 `ashen-relic-music-v2`
- v76: 야영지 그림은 `assets/town/town.png`(64×46타일 전체 맵, `tools/generate_town_art.py`로 생성)을 `buildDungeonTiles`에서 맵 위에 덮어 그림. 천막·수레 등이 놓인 칸은 `townLayout`에서 막음(생성 스크립트가 막을 칸 목록을 출력). 상자 `tiles/chest.png`는 32×32 닫힘|열림 두 칸(던전·창고 공용), 성소 `tiles/shrines.png`는 `SHRINE_KEYS` 순서로 줄마다 8프레임 + 마지막 줄 사용한 회색판, 포털 `tiles/portal.png`는 `drawPortalSprite`(마을·특수 던전 귀환 공용).

## v85 가방 편의·몬스터 공격 연출·피격감·효과음
- 가방: 물약 사용 버튼 삭제(물약은 HUD 물약 버튼·1/P 키). 그 자리에 `#equipBestBtn` 일괄 장착(`equipBest`: 점수 차 `gearUpD`가 가장 큰 상향부터 반복 장착, 반지는 `slotKeyFor`가 약한 칸 교체). 가방을 열면 `floatUpgrades`가 상향 장비를 앞으로, 정렬 버튼도 상향 우선.
- 몬스터 공격: `HITK`(피격 종류→이펙트·소리·흔들림), `FOE_HIT`/`FOE_SND`/`FOE_SW`(몬스터 종류별), 휘두름 `foeSwing`, 빗나감 `foeMiss`, 투사체 도트 `foePr`→`p.spr`(그리기 `drawEP`), 착탄 `p.imp`/`p.isnd`, 피격 종류 `p.hk`. `playerHit(raw,x,y,kind)` 4번째 인자가 피격 종류.
- 피격 연출: `heroHitFx` → `player.hurt(color,dur)`(pixel_char.js: 흰 번쩍 0.05초 후 외형 실루엣대로 붉은 오버레이), 타입별 이펙트, 큰 피격은 히트스톱·흔들림, 비명 `heroPain`→`SFX.pain(fem,lv)`(lv 0 짧은 윽, 1 큰 피격, 2 사망, 음량 `SFX.painVol`).
- 효과음 확장 `SFX_X`(SFX.play의 default 분기), `SFX.sweep`. 내가 때린 몬스터 재질음 `MAT_SND`. 목록은 `demo/assets/CREDITS_SFX.md`.
- SW 캐시 ashen-relic-v85

## v86 피격 파편
- `chips(x,y,재질,세기,방향각)`이 `debris[]`에 조각을 넣음: 높이 z로 튀고(재질별 `DEB`: 튀는 힘·바운스·쌓여 있는 시간), 바닥에 닿으면 쌓였다가 서서히 사라짐. 쌓인 조각이 170개를 넘으면 오래된 것부터 빨리 사라짐. 피·점액·산성은 바닥 얼룩(`splat`), 불씨는 재(`ash`)로 바뀜, 쇠 불꽃·신성·암흑은 쌓이지 않음.
- 재질: 몬스터 `FOE_MAT`(해골 뼈, 슬라임 점액, 식물 잎, 화염술사 불씨, 악마 검붉은 피, 나머지 피), 내 공격 `CLASS_MAT`(강령술사 뼈, 궁수 나무 조각, 원소술사 얼음, 기사·야만용사 쇠 불꽃, 힐러 빛), 스킬 `SKILL_MAT`(시전 후 1.4초 동안 `castMat` 우선), 영웅 피격 `HIT_MAT`(+물리 피격은 내 피, 기사·야만용사는 갑옷 불꽃).
- 그리기: 쌓인 조각은 바닥 층(`drawDebris(true)`, drawHazards 다음), 날아가는 조각은 불꽃과 같은 층(`drawDebris(false)`). 층 이동·마을 이동 때 비움. 디버그 `__game.dbg.chips`.
- SW 캐시 ashen-relic-v86
- v86b: 원거리 평타가 공격 속도보다 애니가 길면 타격 프레임 전에 다음 평타가 애니를 다시 시작해 피해가 통째로 사라지던 버그 수정. `PixelChar.play(name,{rate})`로 애니 재생 배속을 받고(원거리 평타는 공속에 맞춰 배속), 다른 동작으로 끊길 때 아직 안 나간 `onHit`은 즉시 발동(사망 제외). SW 캐시 ashen-relic-v86b

- v99: 가방 칸 `BAG`(let, 기본 `BAG_BASE=50`, `BAG_STEP=5`씩 `BAG_MAX=100`까지) 확장 `buyBag`/`bagCost`(600G×1.5^단계, 10G 반올림), 가방 창 하단 `#bagExpand`와 야영지 상인 `SHOP`의 `bag`. 부적 전용 칸 `charms`(8칸, `CHARM_SLOTS`) `charmPut`/`charmTake`/`charmSell`/`renderCharmSlots`(`#charmSlots`), `recalcEquipment`는 `charms`만 합산. 저장 키 `bagCap`·`charms`, 이전 저장은 가방의 부적 중 판매가 높은 8개를 부적 칸으로 자동 이동

## v109 역할별 신규 몬스터 12종
- `app.js` species 정의 바로 아래 블록. `FOE[type].cls`(assault/magic/tank/support)가 체력바 아이콘(`roleUi(e)`)과 새 AI(`foeAI`)를 켭니다. 기본 근접 로직은 role:'melee', 마법형은 role:'magic', 지원형은 role:'support'.
- 공격형: 트롤 광전사 berserk(도약 강타·체력 50% 광폭), 그림자 암살자 assassin(은신·뒤로 순간이동), 미노타우로스 돌격병 minotaur(예고선 뒤 돌진·넉백)
- 마법형: 서리 마녀 frostwitch(얼음 3갈래·둔화), 뇌전 도마뱀 술사 storm(예고선 번개), 운석 리치 lich(원형 예고 운석)
- 방어형: 방패 수호병 shieldguard(공격 직전·직후 외에는 피해 70% 막음), 시체 거인 brute(경직·밀림 면역, 근접 가시 반사), 철벽 기사 bulwark(자신·주변 아군 3초 결계 75% 감소)
- 지원형: 고블린 치유사 shaman(가장 다친 아군 22% 회복), 멧돼지 고함꾼 warcrier(아군 5초 이속·공속·피해 증가), 흡혈 강령술사 necro(해골 2기 소환, 최대 4)
- 몹 공격 사거리는 모두 MOB_R(6.5칸=208px) 이하. 받는 피해 조정은 `harm`의 `foeGuard`, 지속 효과는 `foeTick`, 오라는 `drawFoeAura`, 반투명은 `e.veil`.
- 스프라이트 합성 스크립트: `demo/tools/lpc_monsters/`. 챕터별 등장 풀은 블록 안 `add` 배열.
- QA: `?debug`에서 `__game.v109.spawnEnemy(type,false,{x,y})`
- SW 캐시 ashen-relic-v109

## v110 몬스터별 공격 거리
- species 아래 블록의 `REACH`(근접 사거리 px)·`RANGE`(원거리 px) 표가 `FOE[type].reach/range`를 덮어씁니다. 종마다 값이 모두 다르고, 근접은 몸 반경+영웅 11px에 4~8px만 더한 "닿는 거리"입니다. 원거리 상한은 MOB_R(208).
- 적 투사체는 `p.maxR`(쏜 몹의 사거리)까지만 날아갑니다. 근접 공격 예고 부채꼴 크기도 `foeReach(e)+14`로 실제 사거리에 맞춤.
- SW 캐시 ashen-relic-v110

- 평타 사거리(v115): 근접(기사·야만용사)은 `meleeReach(e)` = 영웅 몸 11 + 적 몸 `foeBody(e)` + 무기 길이 `meleeGap`(기사 14, 야만용사 18) → 몸이 닿아야 적중. 대상 찾기 `nearestMelee(extra)`, 멀면 걸어가서 침(순간 전진 삭제). `attackRange`는 기사 34/야만용사 38(표시·기준값), 원거리는 힐러 144(4.5칸)·강령술사/원소술사 160(5칸)·궁수 192(6칸). 용병 창병은 근접 판정, 궁수 6칸·수녀 4.5칸

## v118 룬워드·장비 스킬, 룬 아이콘
- 장비 스킬 4종 추가(`defs.g_meteor/g_chain/g_nova/g_cry`, gear:1, X칸): 별똥 심판(무기 잉걸·심연·핏빛), 폭풍 사슬(무기 서약·서리·성소), 서리 장막(갑옷 서리·무덤·재), 전쟁의 함성(무기·갑옷·투구·보조 핏빛·서약). 여러 개를 끼면 `gearSkill()`이 GEAR_SLOTS 순서로 첫 장비 스킬을 씀.
- 룬 아이콘은 `stones.png` 24~33칸을 DCSS 룬 타일로 교체(`demo/tools/apply_dcss_runes.py`, 원본 `demo/tools/dcss_runes/`). `generate_stones.py`를 다시 돌리면 룬이 예전 그림으로 돌아가니 그 뒤에 apply 스크립트를 실행할 것.
- SW 캐시 ashen-relic-v118

## v131 자원 물약 · 물약 회복률
- 자원 물약 `state.manaPots`(저장 `manaPots`, 새 게임 1개): 직업 자원에 따라 `resPot()`이 마나 물약(최대치 45%, 최소 150)·분노 물약(60%)·집중 물약(50%)으로 바뀜. `useManaPotion()`, 쿨 `manaPotCd` 6초(생명 물약과 별개), 키 2/O, HUD `#manaQuick`(생명 물약 버튼 위, 위치는 JS `place()`가 맞춤). 바닥 드롭 `type:'mana'`는 이제 즉시 회복이 아니라 물약 1개. 상점 `mpot`/`mpot5`.
- 물약 회복률 `potRec` 옵션(8~25%, 허리띠·유물·반지·장갑, 부적 작은 3~6/큰 5~10) → `state.potRec`(최대 100), `potMul()`로 생명·자원 물약 회복량에 곱함. 캐릭터 창 '물약 회복률'.
- 아이콘: icons.png 174 분노 물약(DCSS potion/orange), 175 집중 물약(potion/emerald). 마나는 기존 3번.

- v134: 재화·재료 부족 공용 토스트 `lackToast(list,why,hint)`/`lackGold(need,why)`/`gNeed`/`diaNeed`(항목 `{n,need,have,u}`) → `topToast`(body 직속 `#topToast`, 모든 창 위, setTimeout으로 스스로 사라짐) + `SFX deny`. 부족할 때 버튼은 `disabled` 대신 `lk(ok,hard)`로 `data-lack`(흐리게 보이지만 눌러 보면 무엇이 얼마나 부족한지 안내). 창이 열려 있을 때 `say()`도 같은 맨 위 토스트로 비춤. 새 부족 지점은 `say('…부족')` 대신 `lackToast`를 쓸 것

## v135 용병 성장 (장비 강화·소켓·제작·레벨업)
- 용병 레벨 `merc.lv`/`merc.xp`(저장 `merc.lv/xp`, 예전 저장은 주인 레벨로 시작). 새로 고용하면 주인 레벨-3. `mercLv()`는 주인 레벨을 넘지 않음. 경험치는 주인이 얻는 만큼(`mercXpTick`이 `xp` 증가분을 매 프레임 감지, 주인 레벨업 분기에서 `mxLast` 보정) → `mercAddXp`, 필요치 `mercNeed(lv)`(주인 곡선의 80%). 레벨 차이 보정 `mercLvF()`(주인보다 낮으면 공격력 감소), `mercMax`/`mercTake`는 `mercLv()` 사용. 전투력 `mercCP()`
- 용병 장비 키 `'m:weapon'` 등: `gearAt(k)`/`gearSlot(k)`/`slotKo(k)`/`wornKeys()`. `upgradeGear`·`enchantGear`·`socketGem`과 제작(소켓 뚫기·보석 회수·룬워드 만들기)이 용병 장비도 대상으로 함
- 용병 창: 장착 칸 `[data-mequip]` 클릭 → 아이템 팝업(`mq|슬롯`, `_full`=`mercForgeHtml`)에서 강화·재련·벗기기. 가방 장비 팝업에 '용병에게' 버튼(`data-merc-equip`). HUD 용병 이름 앞 `Lv`
- QA `?debug` → `__game.v135`. SW 캐시 ashen-relic-v135

- v136: 용병 4종 외형 교체(플레이어 직업과 겹치지 않게). 수녀가 강령술사와 같은 검은 두건이었던 문제 등 해결. 창병=청동 군단 투구·붉은 깃·청동 창, 수녀=붉은 로브·흰 두건·금 십자가, 궁수=붉은 깃털 모자·망토·리커브 활, 서리 마법사=흰 수염·청록 왕관·하늘색 옷. LPC 레이어를 `demo/tools/lpc_mercs/merc.py`(`specs.json`)로 다시 합성하고, 초상화 `assets/portraits/merc_*.jpg`는 `portrait.py`로 정면 스프라이트를 확대한 도트 초상화로 바꿈. 코드 변경 없음, 캐시 `ashen-relic-v136`

## v137 HUD 다이어트 (PC 전체 화면)
- style.css의 `@media(max-width:760px),(max-height:560px) and (pointer:coarse)` 21개 블록에서 HUD 규칙만 `/*fs*/@media all{…}`로 분리(같은 자리, 순서 유지) → PC도 모바일 가로처럼 전체 화면 캔버스 + 겹친 HUD. 가방·야영지 등 창 규칙은 원래 미디어쿼리에 남아 PC 창 모양은 그대로. 분리 기준은 선택자 이름(HUD 화이트리스트 / 창 블랙리스트)
- style.css 끝 `v137 HUD 다이어트` 블록이 최종 오버라이드: 상단바·위치줄·hud-btns 숨김, `--hudT` 기준 왼쪽 위(초상화·바·용병·길잡이), 오른쪽 위 `#hudDock`(가방 + ☰ `#hudMenuBtn`/`#hudMenu`), 미니맵 캡션 `.map-cap`. PC(`pointer:fine`, 761px 이상)는 가상 패드·공격 버튼 숨김
- app.js 끝 IIFE가 `#hudDock`을 만들고 `#treeOpen #campOpen #soundBtn #pauseBtn #settingsBtn #installBtn`을 메뉴로 옮김(이벤트는 id에 붙어 있어 그대로 동작). 0.5초마다 특성 포인트 → ☰ 빨간 숫자, `.floor-label` 앞 두 토막 → 미니맵 캡션
- 측정: PC 1280 69.7→8.0%, 1920 48.2→4.5%, 세로 28.0→21.7%, 가로 33.9→24.2% (조사·전후 그림은 project-files/v137)
- SW 캐시 ashen-relic-v137

## v138 UI 개선 (가방·미니맵·직업 선택·보스층)
- 모두 app.js 메인 IIFE 끝 `v138 UI` 블록에서 기존 함수를 감싸는 방식(`renderInventory`/`renderMinimap`/`floorBanner`/`SFX.play` 래핑, `openClassSelect` 교체). CSS는 style.css 끝 `v138` 블록
- 가방: `#bagFloat`(.inv-col 안 sticky bottom)에 `#equipBestBtn`(일괄 장착)·`#sellWorseBtn`(일괄 분해 = 장착보다 나쁜 장비 금화 처리, 두 번 눌러 확정)을 옮김
- 미니맵: 계단 뱃지(열림 파랑 ▼ 맥동 / 잠김 🔒), 보스·수호자 뱃지(빨강 ☠ 맥동). 캡션 `.map-cap` 대신 `.map-info`(난이도 칩 · 일반 던전 n/4 / 보스 던전 / 특수 던전 · 위치 · 퀘스트 진행)
- 직업 선택: 왼쪽 초상 명단 + 오른쪽 상세(큰 초상·태그·설명·생명/공격/방어 막대·시작 스킬) → '…(으)로 시작'. `CLASSES`에서 자동 생성되므로 새 직업도 그대로 나옴
- 보스층 진입: `#bossFloorAlert` 딤드 + 경고 테이프 + "⚠ 보스 던전 ⚠" 3.2초(누르면 닫힘, `bannerHold`로 정지) + Web Audio 사이렌 `siren()`(음악 잠시 낮춤). 보스 출현('boss' 효과음) 때 짧은 사이렌 한 번 더
- QA `?debug` → `__game.v138`. SW 캐시 ashen-relic-v138

## v138 거너 (은빛 총잡이)
- `CLASSES.gunner`(자원 '화약', 원거리 192, `gun:true`). 평타는 히트스캔 사격 `gunBasic`/`gunRay`, 연출 `gunFire`(총구 화염·반동)·`gunTracer`(예광탄)·`gunShellOut`(탄피 배출, `gunShells`)·`gunPose`/`gunHand`/`gunCanvas`(총 그리기)
- 스킬 `defs.scatter/grenade/tumble/rail` + 스킬북 `gatling/cluster`(모두 `G({gen:…})` 범용 스킬, 수류탄 폭발 `gunNadeBoom`). 스킬트리 3계열(화염·번개·냉기)은 `NT.gunner` — 거너 블록이 나중에 정의돼도 초기화 때 다시 적용
- 전설 `gunner_l1~l3`, 고대 `ANCIENT.gunner`(첫 방아쇠), 세트 `SETS.silver`(2세트 화약 재생·평타 속도, 3세트 산탄 강화 — `setOn('silver',n)`로 코드에서 판정, 5세트는 v142에서 `stat`으로 추가)
- 스프라이트 합성 `demo/tools/lpc_mercs/gunner.py`(`gunner_spec.json`), 에셋 `demo/assets/gunner/`

## v139~v141
- v139: 캐시 번호만 올린 PR 52 — main에 병합되지 않음, v140으로 대체(닫아도 됨)
- v140: 스킬 모션·UI·챕터 인트로·거너 병합 후 캐시 갱신
- v141: 현상금 '보물 찾기'(`BOUNTY_POOL`)와 현상금 상자가 같은 id `chest`를 써서 보상을 못 받던 문제 수정 · 챕터 퀘스트·업적은 달성 시 자동 지급된다는 안내 문구

## v142 룬워드 제작 대상 선택 · 거너 세트 이름
- 제작 › 룬워드 만들기(`CUBE`의 `cat:'rw'`): 예전엔 후보 장비 중 '장착 중'을 먼저 골랐는데 용병 장비(`wornKeys()`의 `m:` 키)도 장착으로 쳐서, 가방의 내 장비 대신 용병 무기가 룬워드가 되고 장비 스킬도 안 생기던 문제. 이제 후보마다 줄을 따로 만듦(순서: 내 장착 → 가방 → 용병 장착, 룬워드당 최대 4줄), 재료 칸에 `장착 ·`/`가방 ·`/`용병 장착 ·` 표시, 용병 장비면 장비 스킬을 못 쓴다고 안내. `checkRuneword`가 실패하면 룬을 돌려줌
- 룬 직접 박기(`socketGem`) 후 `rwHint(it)`: 일반·마법 장비에 룬만 박혀 있는데 그 순서로 시작하는 룬워드가 없으면 안내 문구
- `SETS.silver`에 투구·장갑 이름과 5세트 효과 추가. 세트 부위는 챕터별 고정(`SET_SLOTS` 무기·투구·갑옷·장갑·유물)이라 고행 2·4장 거너 세트템 이름이 undefined였음. 이름은 이제 `setPieceName(k,slot)`(조각 이름이 없으면 `세트명 · 부위`)로 만들고, `cleanItem`이 이름 없는/'장비'/'undefined' 세트템 이름을 불러올 때 복구
- 새 세트를 추가할 때는 `pieces`에 `SET_SLOTS` 5부위를 모두 넣고 `bonus[5]`/`stat[5]`도 채울 것
- SW 캐시 ashen-relic-v142
