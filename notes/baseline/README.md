# 2022 원본 기준 스냅샷 (업그레이드 전)

- 찍은 때: 2026-12-10(목) 16:49, `runserver 8040`(Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)
- DB 복사본(깃에 올리지 않음): `D:\Lecture\AI_Agent\lab\modernize\baseline-db\bakerydemodb.2022-baseline`
  (SQLite 백업 API로 복사. 페이지 31 · 이미지 37 · 문서 0 · 태그 13 · 빵 11 · 블로그 6 · 매장 6 · 폼 제출 1 · 검색 기록 4)
- 다시 찍기: `.\.venv\Scripts\python.exe notes\baseline\snap.py <출력폴더>` 후 `pages.json`의 `sha`·`status`를 비교
- 내용: `pages.json`(URL별 상태·제목·h1·검색 결과·해시), `html/`(화면 원문, csrf 토큰은 X로 치환), `api/`(API 응답 JSON)
- 같은 서버에서 두 번 찍어 비교한 결과 차이 0건(재현됨)

## 주의 — 시각에 따라 달라지는 것
- 매장 상세의 영업 상태 문구(`is_open`)는 찍은 시각 기준이다. 이때는 6개 매장 모두 'currently closed'이다. 테스트에서는 시각을 고정해야 한다.
- 검색 `q=` 빈 값은 결과 0건, `q=croissant`는 매장 3곳(Hof, Vik, Selfoss), `q=london`은 0건이다. 검색은 조회 기록을 DB에 쓴다(`Query.add_hit`).
- API `limit=200`은 400 오류를 돌려준다(Wagtail 기본 최대는 20). `limit=20`으로 `offset`을 바꿔 가며 받는다.
