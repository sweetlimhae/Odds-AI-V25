# Odds AI Pro V25 - Multi Source No API

API와 Playwright를 모두 제거한 Render Free 호환 버전입니다.

## 수집 방식
- BetExplorer requests
- Sofascore requests
- BMBets requests
- 실패 시 Demo fallback

## 추가 기능
- 배당 변화 추적 저장
- 🔴 급락
- 🟢 급상승
- ⭐ Sharp 진입
- 단일 TOP5
- 2폴더 안정형/평균형/도전형
- 중복 경기 제거

## Render 설정
Build Command:
```bash
pip install -r requirements.txt
```

Start Command:
```bash
gunicorn app:app
```

환경변수:
```bash
ALLOW_DEMO_FALLBACK=1
MIN_START_MINUTES=0
MAX_START_MINUTES=1440
```

## 현실적인 한계
무료 웹사이트가 JS 렌더링/봇 차단을 사용하면 requests만으로는 일부 사이트가 0건일 수 있습니다.
그래도 API와 Playwright 없이 Render Free에서 돌릴 수 있는 가장 안정적인 구조입니다.
