# 성소의 잔광 (working title)

픽셀 아트 기반 핵앤슬래시 액션 RPG 프로토타입입니다. 현재 웹 PWA 전투 데모와 힐러 캐릭터/픽셀 이펙트 원본 에셋을 포함합니다.

## 빠르게 실행하기

Python 3가 설치되어 있다면 저장소 루트에서:

```powershell
python -m http.server 8765 --directory demo
```

브라우저에서 `http://localhost:8765`를 여세요. 이동은 WASD·방향키 또는 땅 클릭, 공격은 몬스터 좌클릭, 회피는 Space, 질주는 Shift, 스킬은 Q/F/E/R, 물약은 1/2입니다. 키는 게임 안 설정(Esc)에서 바꿀 수 있습니다. PWA 설치와 오프라인 캐시는 localhost 또는 HTTPS 환경에서 사용할 수 있습니다.

## 주요 폴더

- `demo/` — PWA 전투 데모, 타일 맵, 몬스터/아이템/UI 에셋
- `힐러/` — 힐러 방향별 캐릭터 애니메이션 원본 시트
- `PixelFX_v4/PixelFX/` — 전투용 픽셀 이펙트 원본 및 런타임 리소스
- `거너/`, `궁수/`, `기사/`, `마법사/` — 후속 직업 아트 작업 폴더

에셋별 라이선스와 출처 메모는 각 에셋 폴더의 안내 파일을 확인하세요. 데모 에셋 출처는 [`demo/assets/craftpix/ATTRIBUTION.md`](demo/assets/craftpix/ATTRIBUTION.md)에 기록되어 있습니다.
