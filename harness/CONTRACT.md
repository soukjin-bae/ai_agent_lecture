# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전후에 바뀌면 안 되는 기능(지킬 기능)과, 「됐다」고 말하려면 통과해야 하는 것(완료 기준), 고쳐도 되는 곳과 안 되는 곳(변경 범위)의 목록이다.
- 요청: `notes/request.md` · 지킬 기능 목록: `notes/keep.md` · 문제와 근거: `notes/problems.md`(P01~P20) · 규칙: `CLAUDE.md`
- **기대값은 계산하지 않는다.** 업무 규칙으로 계산한 값이 아니라 2022년 원본이 실제로 낸 출력(`notes/baseline/` — `pages.json` · `html/` · `api/`, 2026-12-10 16:49, Wagtail 2.16.3 · Django 4.0.10 · Python 3.10.22)이다.
- 근거 표기는 problems.md와 같다: **확인**(직접 본 코드 · 명령 출력), **문서**, **추측**(직접 확인하지 못함).
- `PY` = 올린 판의 가상환경 python. 원본 `.venv`는 Python 3.10 · Wagtail 2.16.3 · Django 4.0.10이라 올린 판의 PY가 될 수 없다(Wagtail 8.1은 Python 3.11 이상). 올린 판용 가상환경의 이름은 **미정**이다(problems.md는 `.venv312`를 예로 썼다).
- 이 문서는 사람이 정한 뒤에 고친다. 올리는 동안 Claude는 이 문서의 표를 고치지 않는다(「미정」 칸을 사람이 채운다).

## 목표

| 항목 | 지금(2022 원본) | 목표 | 근거 |
|---|---|---|---|
| Python | 3.10.22 | 3.12.x | request.md · CLAUDE.md 첫머리 |
| Django | 4.0.10 | 6.0.x | problems.md P01 |
| Wagtail | 2.16.3 | 8.1 | request.md |
| 올리는 방식 | — | 목표 판으로 한 번에(CLAUDE.md 「공통 규칙」). problems.md 묶음 A·P01의 「한 판씩 올리라는 문서 권고(19단계)」와 어긋난다 — 사람이 정할 것 | CLAUDE.md · problems.md P01 |
| 유저 기능 | request.md의 8개 | 그대로 | request.md |

## 유지할 기능

기대값 출처는 모두 `notes/baseline/`이다. 시각에 따라 달라지는 것(매장 영업 상태)은 시각을 고정하고 비교한다(`notes/baseline/README.md` 「주의」).

| 번호 | 지킬 기능 (request.md 원문) | 2022 원본이 낸 값 (기대값 출처) | 자동으로 보나 |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴로 모든 화면에 간다 | `html/root.html`의 메뉴 링크. 활성 표시 · `<title>` · body 클래스는 `html/about.html` | 자동(HTML 대조) |
| K1′ | 메뉴: 좁은 화면에서 ☰ 단추로 메뉴가 열린다 | 기대값 파일 없음(브라우저 동작, P17) | **사람이 직접**(폭 375px에서 열림 · 접힘) |
| K2 | 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다 | `html/blog.html` · `html/blog_*.html` · `pages.json`의 `/blog/tags/…` 항목 | 자동 |
| K3 | 빵: 빵마다 원산지와 종류가 보인다 | `html/breads.html` · `html/breads_*.html`(11개) | 자동 |
| K4 | 매장: 영업시간과 영업 상태 문구가 보인다 | `html/locations.html` · `html/locations_*.html`(6개). 찍은 시각에는 6개 모두 「currently closed」 | 자동(시각 고정 필요) |
| K5 | 검색: 맞는 글 · 빵 · 매장이 나온다 | `html/search_q_bread.html` · `search_q.html` · `search_q_bread_page_2.html`, `pages.json`의 `results`. `q=croissant`는 Hof · Vik · Selfoss, `q=london`과 `q=`는 0건 | 자동 |
| K6 | 문의: 보내면 감사 화면이 뜬다 | 폼 화면은 `html/contact_us.html`. **감사 화면은 기대값이 없다**(`snap.py`는 GET만 찍었다) | 기대값을 먼저 만들어야 한다 — **미정** |
| K7 | 외부 연동 API: `/api/v2/pages/` 응답의 항목 이름과 값이 그대로다 | `api/*.json` 40개. `meta.total_count` 30, images 37. 기본 필드만 나온다(`api_fields` 없음) | 자동(JSON 대조) |
| K8 | 데이터: DB의 페이지와 이미지가 그대로다 | 페이지 31 · 이미지 37 · 문서 0 · 태그 13 · 빵 11 · 블로그 6 · 매장 6 · 폼 제출 1(Scot Hacker) · 검색 기록 4 (`notes/baseline/README.md` 2행) | 자동(복사본 DB에서) |

- `notes/keep.md`의 세부 항목(B-2 · D-2)은 K1~K8의 하위 확인이다. 비공개 페이지와 미반영 수정본은 원본 DB에 해당 데이터가 없어 기대값이 없다(keep.md D-2).

## 완료 기준

「됐다」는 아래가 **모두** 통과하고, 줄마다 실제 명령 출력이 보고에 붙었을 때만 쓴다. 출력 없는 줄은 「추측」이다.

| 번호 | 기준 | 확인 방법 | 근거 |
|---|---|---|---|
| D0 | 올린 판의 환경이다 | `PY --version`이 3.12.x, `PY -m pip list`에 wagtail 8.1 · django 6.0.x, `PY -m pip check`가 `No broken requirements found` | P01 · P02 |
| D1 | 시스템 점검 통과 | `PY manage.py check` → `no issues` | P01 · P04 · P06 · P10 · P12 |
| D2 | 새 마이그레이션이 필요 없다 | `PY manage.py makemigrations --check --dry-run` → `No changes detected` | P05 · P07 |
| D3 | 마이그레이션이 **DB 복사본**에서 끝난다 | 복사본 DB로 `migrate` 오류 없음, `showmigrations`가 모두 `[X]`. 뒤에 K8의 개수가 그대로(페이지 31 · 이미지 37 · 폼 제출 1 · 검색 기록 4) | P03 · P05 · P07 · P20 |
| D4 | 옛 이름이 코드에 없다 | 코드 검색(마이그레이션 포함) 0건: `wagtail\.core` · `edit_handlers\|ImageChooserPanel\|StreamFieldPanel\|SnippetChooserPanel` · `contrib\.modeladmin`(새 경로 제외) · `STATICFILES_STORAGE\|DEFAULT_FILE_STORAGE\|USE_L10N` · `read_dotenv` | P03 · P04 · P06 · P09 · P10 |
| D5 | **빈 통과가 아니다** | `PY manage.py test`가 통과하고 `Found N test(s)`의 N이 0이 아니며, K1~K8(K1′ 제외)마다 테스트가 1개 이상 있다. `Found 0 test(s)`는 실패로 읽는다 | 지금 `Ran 0 tests … OK`(**확인**) |
| D6 | 화면과 API가 원본과 같다 | 복사본 DB로 서버를 띄우고 `PY notes\baseline\snap.py <새 폴더>` 뒤, `pages.json`의 `status` · `title` · `h1` · `results` · `total`과 `api/*.json` 값이 기준과 같다. HTML 해시 차이는 「허용 차이」 밖이면 실패 | P08 · P13 · P14 · P18 |
| D7 | 숫자가 같다 | `/api/v2/pages/?limit=20`의 `meta.total_count` 30 · `/api/v2/images/?limit=20` 37 · `/sitemap.xml`의 `<loc>` 30개 · `/breads/`의 `<img>`가 `width="180" height="180"` · 검색 `q=bread`가 6건(Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread) | P08 · P15 · P18 · P19 |
| D8 | 문의가 동작한다 | `/contact-us/` 제출 → 감사 화면, 폼 제출 1 → 2건, 서버 창에 `us@example.com`으로 가는 메일 본문 | P20 · K6 |
| D9 | 미디어가 그대로다 | 올리기 전후 `(Get-ChildItem bakerydemo\media -Recurse -File).Count`와 용량이 같다(지금 9.5MB) — 올리기 전에 사람이 `media`를 복사해 둔다 | P16 |
| D10 | 변경 범위를 지켰다 | `git diff --stat legacy-start`의 파일이 아래 「고칠 파일」 안에만 있고, `git diff --exit-code legacy-start -- notes/baseline tests/expected`가 종료 0(기대값이 커밋돼 있어야 한다) | 아래 변경 범위 |
| D11 | 실제 DB가 그대로다 | 올리는 동안 `bakerydemodb`와 `..\baseline-db\bakerydemodb.2022-baseline`의 크기 · 해시가 시작할 때와 같다(기준값은 사람이 올리기 전에 적는다 — **미정**. 지금 `bakerydemodb`는 1,232,896바이트, 2026-12-10 16:49:53) | **확인**(읽기만 한 값) |
| D12 | 사람이 눈으로 본다 | ☰ 메뉴가 375px에서 열리고 접힌다(P17). 푸터 GitHub · Twitter · 링크 아이콘과 `/breads/`의 집 아이콘이 원본과 같다(P11) | P11 · P17 |

- **허용 차이**(폰트 · 아이콘 파일명 · 정적 파일 해시 등)는 아직 정해지지 않았다(keep.md 「아직 정해야 할 것」). 정해질 때까지 D6의 HTML 해시 차이는 사람에게 보고하고 멈춘다 — **미정**.
- **DB 복사본으로 확인하는 방법**이 아직 없다. 설정이 DB 경로를 `BASE_DIR/bakerydemodb`로 고정하고(`bakerydemo/settings/base.py:116-120`) dev 설정은 덮어쓰지 않는다(`settings/dev.py` 전체). 복사본을 쓰는 방법은 사람이 정한다 — **미정**.

## 변경 범위

### 고칠 파일 (근거: problems.md의 위치 표기)

| 파일 | 고치는 이유 | 문제 |
|---|---|---|
| `requirements/base.txt` | 판과 허용 범위(Django · Wagtail · taggit · modelcluster · DRF · debug-toolbar · dotenv). `requirements/`는 묻고 고친다 | P01 · P02 · P10 · P12 |
| `bakerydemo/settings/base.py` | `wagtail.core` · modeladmin 등록 · `USE_L10N` | P03 · P06 · P09 |
| `bakerydemo/settings/production.py` | `STATICFILES_STORAGE` · `DEFAULT_FILE_STORAGE` 제거 | P09 |
| `bakerydemo/base/models.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` | import 이름, 패널 이름, StreamField 설정 | P03 · P04 · P05 |
| `bakerydemo/base/blocks.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `urls.py` | `wagtail.core` import | P03 |
| `bakerydemo/base/wagtail_hooks.py` | modeladmin 대체 | P06 |
| `bakerydemo/search/views.py` | `Query` 이동, `wagtail.core` | P03 · P07 · P08 |
| `bakerydemo/urls.py` · `bakerydemo/wsgi.py` · `manage.py` | debug-toolbar 조건 · `read_dotenv` | P10 · P12 |
| `bakerydemo/*/migrations/*.py`(16개) + 새 마이그레이션 | `wagtail.core` import, StreamField JSON 변환, `form_data` 변환 | P03 · P05 · P20 |
| 템플릿(`templates/base.html` · `includes/head.html` · `blocks/*.html` · `base/gallery_page.html` · `blog/blog_page.html` · `locations/location_page.html`) | **8.1에서 실제로 깨진 것이 확인된 뒤에만**(지금은 **추측**). 깨진 근거를 analysis 기록에 적는다 | P11 · P13 · P14 |

### 고치지 않을 파일

| 파일 · 폴더 | 이유 |
|---|---|
| `notes/baseline/**` · `tests/expected/**` | 기대값이다. 사람만 고친다(CLAUDE.md 「폴더」) |
| `..\baseline-db\bakerydemodb.2022-baseline` | 2022 원본 DB 복사본. 읽기만 한다 |
| `bakerydemodb`(작업본 DB) | 마이그레이션은 복사본에서만 한다. 작업본을 올릴지는 사람이 정한다 — **미정** |
| `.venv/`(원본 가상환경) | 2022 원본 화면을 다시 찍는 기준이다. 올린 판은 새 가상환경에 만든다 |
| `bakerydemo/static/**`(jQuery 1.12.4 · bootstrap 3.3.7 · CSS · 이미지) | 바꾸면 ☰ 메뉴와 화면이 달라진다(P17) |
| `bakerydemo/media/**` · `base/fixtures/**` | 이미지와 초기 데이터. 복사 전에는 건드리지 않는다(P16) |
| 코드 안의 보존 대상: `.live()` 쿼리, `Paginator`와 정렬(`breads/models.py:183,197`), 영업 상태(`locations/models.py:185-186`), `/search`의 `q` 처리 | 업그레이드 요인이 없고 유저 기능이다 |
| `.gitignore` · `.gitattributes` · `runtime.txt` · `Dockerfile` · `requirements/production.txt` | 셋업 · 배포 경로. 판 표기(runtime.txt 3.10.2 · Dockerfile 3.9)를 맞출지는 사람이 정한다 — **미정** |
| `CLAUDE.md` · `.claude/` · `harness/` | 하네스. 묻고 고친다 |

## 하지 말 것

- 테스트 · 기대값을 지금 화면 값에 맞춰 고치기. 테스트가 실패하면 그대로 두고 멈추고 실패 출력을 보고한다.
- 원본 `.venv`에 패키지를 더하거나 빼기, 작업본 DB · DB 복사본에 `migrate` · `loaddata` · `flush` · 직접 쓰기.
- `git commit` · `tag` · `push` · `reset --hard` · `clean`(커밋과 태그는 사람이 한다).
- 직접 확인하지 못한 것을 「됐다」고 쓰기 — 「추측」이라고 쓴다.
