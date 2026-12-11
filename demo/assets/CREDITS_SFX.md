# 효과음·전투 이펙트 출처 (v85)

## 효과음
- 게임의 모든 효과음은 `demo/app.js`의 `SFX`/`SFX_X`/`SFX.pain`에서 Web Audio API로 실시간 합성합니다. 외부 음원 파일을 쓰지 않으므로 별도 라이선스 표기 대상이 없고 상업적 이용에 제약이 없습니다.
- 영웅 외마디 비명(`SFX.pain`)은 톱니파 성대음 + 떨림 + 숨소리를 모음 포먼트 필터 3개로 거른 합성음입니다. 힐러·궁수·원소술사는 여성 음역, 기사·강령술사·야만용사는 남성 음역.

| 상황 | 소리 키 |
|---|---|
| 몬스터 공격 휘두름 | `e_blade`(해골) `e_squish`(슬라임) `e_flap`(박쥐) `e_lunge`(늑대) `e_heavy`(오크·악마) `e_bow`(고블린) `e_fire_cast`(화염술사·악마 불덩이) `e_spit`(식물) |
| 영웅 피격 | `e_cut` 베임 · `e_claw` 할큄 · `e_bite` 물림 · `e_club` 둔기 · `e_arrow` 화살 · `e_burn` 화상 · `e_acid` 산성 · `e_explode` 폭발 · `e_sizzle` 장판/화상 지속 · `e_thud` 기본 · `e_block` 보호막 막음 · `thump` 몸통 울림 |
| 내가 때린 몬스터 재질 | `m_bone` 뼈 · `m_goo` 점액 · `m_flesh` 살 · `m_ember` 불꽃 · `m_wood` 나무/덩굴 |
| 기타 | `gulp` 물약 마시기 · `chest` 상자 삐걱 · `equip_all` 일괄 장착 · `e_splat` 투사체 바닥 착탄 |

## 전투 이펙트
- 몬스터 공격·피격 도트 이펙트 18종(`claw`, `bite`, `slash_down`, `hit_heavy`, `smash`, `arrow_hit`, `arrow_plain`, `proj_fire`, `fire_burst`, `proj_orb`, `acid_splash`, `explosion_small`, `poison_tick`, `proj_thunder`, `splash`, `bleed_tick`, `shock_ring`, `clash`)은 저장소의 자체 이펙트 라이브러리 `PixelFX_v4/PixelFX/addons/pixel_fx/sheets`에서 `demo/pixel_fx/sheets`로 복사하고 manifest에 병합했습니다.
