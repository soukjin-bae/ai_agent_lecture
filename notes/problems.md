# 문제 목록 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

작성: 2026-12-10. 이 문서는 읽기만 해서 만들었다(코드는 고치지 않았고 패키지도 설치하지 않았다).
원자료: `notes/gap.md`(막는 것과 위험 35행) · `notes/keep.md`(지킬 기능) · `notes/baseline/`(2022 원본 기준 스냅샷).
여기에는 **올리기를 막는 줄**과 **keep.md 기능을 깨뜨릴 수 있는 줄**만 문제로 올렸다. 뺀 줄은 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.

## 읽는 법
- 근거 표기: **확인**(이번에 직접 본 코드 · PyPI · 명령 출력), **문서**(공식 Upgrading Wagtail 표와 릴리스 노트에서 가져옴), **추측**(직접 확인하지 못함).
- `gap N`은 `notes/gap.md` 2장 표의 행 번호다.
- 「완료 상태」는 그 문제가 풀렸다고 볼 수 있는 상태다. 「직접 확인」은 사용자가 직접 돌려 볼 방법이다.

## 공통 준비 (확인 방법에서 계속 쓴다)
- `PY` = 새 가상환경의 python (예: `.\.venv312\Scripts\python.exe`).
- 확인은 원본 DB가 아니라 **복사본**으로 한다: `D:\Lecture\AI_Agent\lab\modernize\baseline-db\bakerydemodb.2022-baseline`.
- 새 서버는 원본 서버(8040)를 끈 뒤 같은 포트로 띄운다: `PY manage.py runserver 8040`.
- 화면과 API 전체 비교: `PY notes\baseline\snap.py notes\after` → `git diff --no-index --stat notes\baseline notes\after`.
- 코드 검색 도구(PowerShell): `Get-ChildItem bakerydemo -Recurse -Filter *.py | Select-String -Pattern "<정규식>"` → 결과가 없어야 한다.

## 서로 얽혀 함께 풀어야 하는 묶음
| 묶음 | 문제 | 왜 얽히나 |
|---|---|---|
| **A. 판과 범위** | P01 · P02 · P06 · P12 | Wagtail을 한 판 올릴 때마다 Django, modelcluster, taggit 등의 허용 범위가 같이 바뀐다. modeladmin 호환 판과 debug-toolbar 판도 그 단계의 Wagtail/Django 판에 맞춰야 한다. 한 판씩 올리라는 문서 권고와 함께 계획해야 한다. |
| **B. 마이그레이션 사슬** | P03 · P04 · P05 · P07 · P20 | 과거 마이그레이션의 `wagtail.core` import, StreamField의 텍스트→JSON 변환, `Query` 이동, `form_data` 변환이 모두 같은 마이그레이션 체인 안에서 일어난다. 한 곳이 막히면 나머지 마이그레이션도 돌지 못한다. P03을 풀어야 P05, P07, P20을 시험할 수 있다. |
| **C. 검색** | P07 · P08 | 검색 뷰는 `Query` import(P07)에 막히고, 풀려도 검색 구현 변경(P08)으로 결과가 달라질 수 있다. |
| **D. 본문 렌더링** | P05 · P14 | 블록 템플릿(P14)은 StreamField 저장 방식 변경(P05) 뒤에야 같은 화면인지 볼 수 있다. |
| **E. 템플릿 패키지** | P11 · P13 | 둘 다 `head.html`과 `base.html`에서 모든 화면에 영향을 주므로 한 화면이라도 500이면 나머지 확인이 불가능하다. |

---

## 문제 목록

### P01. Python · Django · Wagtail 판이 목표와 맞지 않는다
- **근거**: Python 3.10.22(`runtime.txt`: 3.10.2, `Dockerfile:1`: 3.9), Django 4.0.10(`requirements/base.txt:1` `>=4.0,<4.1`), Wagtail 2.16.3(`base.txt:3` `>=2.16,<2.17`). Wagtail 8.1은 Python 3.11–3.15, Django 5.2/6.0/6.1을 요구하고(문서 지원 표, PyPI `requires_python>=3.11`), Django 6.0은 Python 3.12–3.14를 요구한다. Django 4.0.10의 PyPI 분류에는 3.8–3.10만 있고 3.12는 Django 4.2부터 나온다. 지원 표에서 Django 4.0을 지원하는 마지막 Wagtail은 4.1 LTS다. 문서는 한 번에 한 feature release씩 올리라고 권고한다(2.16에서 8.1까지 19단계). **확인+문서**.
- **영향받는 keep.md 기능**: 전체.
- **얽힘**: 묶음 A. P02와 P06, P12가 같은 단계 계획에 묶인다.
- **완료 상태**: Python 3.12.x에서 Wagtail 8.1과 Django 6.0.x로 서버가 뜬다.
- **직접 확인**: `PY --version`이 3.12.x. `PY -m pip list`에서 wagtail 8.1, django 6.0.x. `PY manage.py check`가 `System check identified no issues`.

### P02. 하위 패키지가 8.1 범위와 충돌한다
- **근거**: 현재 판과 8.1 요구 범위(PyPI, **확인**): django-modelcluster 5.3 → `>=6.5,<7`(3.0부터 `>=6.0`), django-taggit 2.1.0 → `>=5.0,<7`, djangorestframework 3.15.1 → `>=3.18.0`(8.0부터), django-filter 21.1 → `>=23.3`(6.0부터), beautifulsoup4 4.9.3 → `>=4.13.3,<5`(7.4부터), Willow 1.4.1 → `[heif]>=1.11,<2`, django-treebeard 4.7.1 → `>=4.8,<6`. 새 요구: `modelsearch>=1.3.2,<1.4`(7.4부터), laces(6.0부터), django-ninja, django-tasks, django-permissionedforms(8.x). 각 판별 범위 전체는 `notes/gap.md` 1장 표.
- **영향받는 keep.md 기능**: 블로그 태그(taggit), 빵 재료(modelcluster), API(DRF), 이미지(Willow).
- **얽힘**: 묶음 A(P01).
- **완료 상태**: 설치된 패키지가 서로의 요구 범위 안에 있다.
- **직접 확인**: `PY -m pip check`가 `No broken requirements found`.

### P03. `wagtail.core` import와 과거 마이그레이션 16개
- **근거**: `wagtail.core`는 3.0에서 `wagtail`로 이름이 바뀌었고(`wagtail updatemodulepaths` 명령 제공) 5.0에서 제거됐다(문서). 8.1에서 `ModuleNotFoundError`(**확인**). 코드: `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `base/templatetags/navigation_tags.py:3`, `base/management/commands/load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60`. 마이그레이션 16개: `*/migrations/*.py`(예: `base/migrations/0001_initial.py:8-9`). 위 명령이 마이그레이션까지 고쳐 주는지는 문서에 없다(**추측**).
- **영향받는 keep.md 기능**: 전체(헤더 메뉴의 `Site.find_for_request`는 `navigation_tags.py:3,17`), 사이트 레코드, 데이터.
- **얽힘**: 묶음 B의 첫 관문. P04, P05, P07, P20을 시험하려면 먼저 풀려야 한다.
- **완료 상태**: `wagtail.core` 참조가 코드와 마이그레이션에 모두 없고, 마이그레이션이 로딩된다.
- **직접 확인**: 코드 검색 `-Pattern "wagtail\.core"`가 결과 없음(`migrations` 포함). DB 복사본으로 `PY manage.py migrate`가 오류 없이 끝나고 `PY manage.py showmigrations`가 모두 `[X]`.

### P04. 제거된 패널 클래스와 `edit_handlers`
- **근거**: `wagtail.admin.edit_handlers`는 3.0에서 `panels`로 바뀌고 5.0에서 제거, `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`도 5.0에서 제거(문서). 8.1에서 import 실패(**확인**). 위치: `base/models.py:8,19,60,129,130,253,261,265,320,321,356,357`, `blog/models.py:13,16,18,38,82,83,156`, `breads/models.py:7,14,127,128,174`, `locations/models.py:10,13,123,169,170`. `PageChooserPanel`(`base/models.py:13,257,269-277`)은 5.0 제거 목록에 없고 8.1에도 남아 있어 이 문제에 포함하지 않는다.
- **영향받는 keep.md 기능**: 직접은 없다(관리 화면). 다만 import 실패로 앱이 뜨지 않아 전체 영향.
- **얽힘**: 묶음 B. 이 import가 막히면 모델이 로딩되지 않아 P05, P07을 시험할 수 없다.
- **완료 상태**: 모델 정의가 새 패널 이름으로 로딩된다.
- **직접 확인**: 코드 검색 `-Pattern "edit_handlers|ImageChooserPanel|StreamFieldPanel|SnippetChooserPanel"`이 결과 없음. `PY manage.py check`가 `no issues`.

### P05. StreamField 저장 방식 변경(텍스트 → JSON)과 데이터 보존
- **근거**: `use_json_field`는 3.0에서 추가, 5.0에서 필수, 6.0에서 효과 없음. 5.0 전에 TextField에서 JSON으로 마이그레이션이 필요하다고 문서에 있다(**문서**). 문서는 한 번에 변경이 많으면 `makemigrations`가 실패할 수 있다고 경고한다(**문서**). 대상: `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142`(7개 모델). DB: 페이지 31개.
- **영향받는 keep.md 기능**: 홈, 일반 페이지, 블로그, 빵, 매장 본문, 문의 폼 본문, 데이터(페이지·이미지).
- **얽힘**: 묶음 B(P03 선행), 묶음 D(P14).
- **완료 상태**: 마이그레이션이 끝났고 본문이 기준 화면과 같다. 페이지 수 31이 그대로다.
- **직접 확인**: DB 복사본에서 마이그레이션 뒤 `PY manage.py makemigrations --check --dry-run`이 `No changes detected`. 7개 테이블 열 정의에 JSON 제약이 있는지 `select sql from sqlite_master where name='blog_blogpage'`로 본다(Django가 SQLite JSONField에 붙이는 제약이라는 점은 **추측**). `/about/`, 블로그 글, 빵 상세, 매장 상세의 본문이 `notes\baseline\html\`과 같다. 페이지 수는 `select count(*) from wagtailcore_page`가 31.

### P06. `wagtail.contrib.modeladmin` 제거
- **근거**: 6.0에서 제거, 외부 패키지 `wagtail-modeladmin`으로 이동(문서). 8.1에서 `ModuleNotFoundError`(**확인**). 위치: `settings/base.py:57`, `base/wagtail_hooks.py:1-2,24-72`. `wagtail-modeladmin 2.5.0`은 Wagtail ≥7.0을 요구해 6.0–6.4 구간에서 쓸 판은 따로 찾아야 한다(PyPI **확인**, 중간 구간은 **추측**).
- **영향받는 keep.md 기능**: 직접은 없다(관리 화면). 앱 로딩 실패로 전체 영향.
- **얽힘**: 묶음 A(어느 Wagtail 단계에서 어느 modeladmin 판을 쓸지는 P01의 단계 계획에 달렸다).
- **완료 상태**: `INSTALLED_APPS`와 `wagtail_hooks.py`가 새 패키지(또는 대체 방식)로 로딩된다.
- **직접 확인**: `PY manage.py check`가 통과. 코드 검색 `-Pattern "contrib\.modeladmin"`이 의도한 새 경로 외에는 결과 없음.

### P07. `Query` 모델이 이동했다 — 검색 뷰와 검색어 기록
- **근거**: `Query`가 5.0에서 `wagtail.contrib.search_promotions`로 이동(문서). 8.1의 `wagtail/search/models.py`에는 `class Query`가 없고 contrib 쪽에만 있다(**확인**). 6.0 노트는 설정 누락 시 불필요한 마이그레이션이 생길 수 있다고 경고(문서). 위치: `search/views.py:6,36-39`, `settings/base.py:44`(앱은 이미 등록됨). DB: `wagtailsearch_query` 4건(`chocolate`, `london`, `circus`, `potato`).
- **영향받는 keep.md 기능**: 검색, 검색어 기록.
- **얽힘**: 묶음 B(P03 선행), 묶음 C(P08).
- **완료 상태**: 검색 요청이 오류 없이 처리되고 기존 기록 4건이 남아 있으며 새 검색이 기록된다.
- **직접 확인**: `curl.exe -s -o NUL -w "%{http_code}" "http://127.0.0.1:8040/search/?q=bread"`가 `200`. DB 복사본에서 `select name from sqlite_master where name like '%query%'`로 테이블을 찾아 4건이 남아 있는지 본다(새 테이블 이름은 **추측**). 새 단어로 검색한 뒤 건수가 늘어난다. `PY manage.py makemigrations --check --dry-run`이 `No changes detected`.

### P08. 검색 구현이 바뀌어 결과가 달라질 수 있다
- **근거**: 8.1의 `wagtail/search/models.py`가 외부 패키지 `modelsearch`를 import한다(7.4 `>=1.3,<1.4`, 8.1 `>=1.3.2,<1.4`, PyPI **확인**). 결과 순서와 내용이 달라지는지는 **추측**. 위치: `search/views.py:21-36`.
- **영향받는 keep.md 기능**: 검색(맞는 글·빵·매장, 순서).
- **얽힘**: 묶음 C(P07 선행).
- **완료 상태**: 기준 검색 결과와 같다.
- **직접 확인**: `/search/?q=bread`가 Bagel, Black bread, Bread and Circuses, The Great Icelandic Baking Show, The Joy of (Baking) Soda, The Greatest Thing Since Sliced Bread. `q=croissant`가 Hof, Vik, Selfoss. `q=london`과 `q=`가 0건. 순서까지 기준(`notes\baseline\pages.json`의 `results`)과 같다.

### P09. 제거된 Django 설정(운영 설정)
- **근거**: `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE`는 5.1에서 제거(문서, Django 6 전역 설정에서도 `STORAGES`만 있음 **확인**). `USE_L10N`은 5.0에서 제거(남아 있어도 오류는 아닌 듯하나 **추측**). 위치: `settings/production.py:92,101,110`, `settings/base.py:152`.
- **영향받는 keep.md 기능**: 운영 환경의 정적 파일과 미디어 서빙(이미지, CSS). 개발 서버에는 영향이 없다.
- **얽힘**: 없음(독립). 다만 정적 파일 문제가 P11의 아이콘 증상과 겹쳐 보일 수 있다.
- **완료 상태**: 새 설정 이름(`STORAGES`)으로 바뀌었고 옛 이름이 없다.
- **직접 확인**: 코드 검색 `-Pattern "STATICFILES_STORAGE|DEFAULT_FILE_STORAGE|USE_L10N"`이 결과 없음. 운영 설정으로 `PY manage.py collectstatic --noinput`이 성공(**추측**: 이 PC에서 운영 설정이 실행되는지는 확인하지 않았다).

### P10. `django-dotenv`의 `read_dotenv`
- **근거**: `python-dotenv`에는 `read_dotenv`가 없다. 실행 결과 `AttributeError: module 'dotenv' has no attribute 'read_dotenv'`(**확인**). 위치: `manage.py:9`, `bakerydemo/wsgi.py:16`, `requirements/base.txt:2`. django-dotenv 1.4.1은 PyPI 분류에 Python 3.2–3.4만 있다(**확인**). 3.12/Django 6에서의 동작은 **추측**.
- **영향받는 keep.md 기능**: 서버 기동 자체(전체).
- **얽힘**: 없음(독립).
- **완료 상태**: `manage.py`와 `wsgi.py`가 오류 없이 시작된다.
- **직접 확인**: `PY manage.py check`가 `AttributeError` 없이 끝난다. 코드 검색 `-Pattern "read_dotenv"`가 결과 없음(또는 대체 함수로 바뀐 것만 남음).

### P11. `wagtailfontawesome` 태그와 아이콘
- **근거**: `{% load wagtailfontawesome %}{% fontawesome_css %}`가 모든 화면의 `<head>`에 있다(`templates/includes/head.html:30-31`). 패키지를 바꾸거나 빼면 템플릿 로드가 실패해 모든 화면이 500(**확인**: 코드). `wagtailfontawesome 1.2.1`은 상한이 없고 8.1에서 import는 된다. 렌더링은 확인 못 했다(**추측**). 아이콘 사용처: `templates/includes/footer.html:10-27`, `templates/tags/breadcrumbs.html:11`. 설정: `settings/base.py:65`, `requirements/base.txt:4`.
- **영향받는 keep.md 기능**: 전체 화면(500 가능성), 푸터와 브레드크럼 아이콘, 404/500 화면.
- **얽힘**: 묶음 E(P13).
- **완료 상태**: 모든 화면이 200이고 아이콘이 원본과 똑같이 보인다.
- **직접 확인**: `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8040/`가 `200`(500이 아님). 홈 하단에 GitHub, Twitter, 링크 아이콘 3개가 동그라미 안에 보이고, `/breads/`에서 집 모양 아이콘이 보인다(네모 글자로 보이면 실패).

### P12. `django-debug-toolbar`가 조건 없이 import된다
- **근거**: `urls.py:5,24`가 항상 `debug_toolbar`를 import하고 `include`하며, `settings/base.py:66,78`에도 등록돼 있다. 현재 3.8.1(`requirements/base.txt:5`: `>=3.2,<4`)은 `requires_python>=3.7`이고 분류는 3.11까지다. 9.0.0은 Django ≥5.2를 요구한다(PyPI **확인**). 중간 단계별 호환 판은 **추측**.
- **영향받는 keep.md 기능**: 직접은 없다(개발 도구). import가 실패하면 전체 장애.
- **얽힘**: 묶음 A(각 단계의 Django 판에 맞는 toolbar 판이 필요).
- **완료 상태**: 선택한 Django 판에서 import가 되고 서버가 뜬다.
- **직접 확인**: `PY manage.py check`가 통과하고 `curl.exe -s -o NUL -w "%{http_code}" http://127.0.0.1:8040/`가 `200`.

### P13. 템플릿의 `self` 변수에 의존한다
- **근거**: 8.1 코드에는 아직 있다(`wagtail/models/pages.py:1334`의 `"self": self`, **확인**). 릴리스 노트 7개에서 `self` 언급은 찾지 못했다(문서 상태 불명, **추측**). 사용처: `templates/base.html:7,12`, `templates/includes/head.html:16-23`, `templates/base/gallery_page.html:5`, `templates/blog/blog_page.html:6`, `templates/locations/location_page.html:14`, `base/templatetags/navigation_tags.py:48,68,81`. 없어지면 `<title>`, meta, body 클래스, 메뉴 활성 표시, 브레드크럼, 히어로 이미지가 빈다.
- **영향받는 keep.md 기능**: 헤더 메뉴 활성 표시, `<title>`/meta/body 클래스, 브레드크럼, 갤러리·블로그·매장 히어로, 404.
- **얽힘**: 묶음 E(P11). 템플릿 공통 부분이라 한 화면이 500이면 확인이 어렵다.
- **완료 상태**: 기준 HTML과 같은 `<title>`, meta, body 클래스, 활성 메뉴, 브레드크럼이 나온다.
- **직접 확인**: `curl.exe -s http://127.0.0.1:8040/about/`로 받은 HTML에서 `<title>`에 `About`이 들어가고, `class="template-standardpage"`가 있고, 메뉴 `<li>`에 `active`가 붙는다. `notes\baseline\html\about.html`과 비교한다.

### P14. 블록 템플릿(`self`) 렌더링
- **근거**: 블록 템플릿이 `{{ self.* }}`와 `{{ self }}`로 StreamField 값에 의존한다: `templates/blocks/heading_block.html:6-13`, `image_block.html:4-5`, `blockquote.html:3-4`, `paragraph_block.html:1`, `embed_block.html:3`. 8.1에서의 동작은 확인하지 못했다(**추측**).
- **영향받는 keep.md 기능**: 일반, 블로그, 빵, 매장, 홈 본문(제목, 문단, 이미지, 인용).
- **얽힘**: 묶음 D(P05 선행).
- **완료 상태**: 본문 블록이 기준 화면과 같다.
- **직접 확인**: `/about/`의 제목, 문단, 목록이 기준과 같다. 블로그 글과 빵 상세의 이미지 블록 캡션, 인용 블록도 기준과 같다. `git diff --no-index --stat notes\baseline\html notes\after\html`에서 본문 영역 차이가 없다.

### P15. 이미지 렌디션(`fill-WxH`) 처리 변화
- **근거**: 화면마다 정해진 크기로 이미지를 자른다: `templates/base/home_page.html:7,31,49,87,112`, `templates/breads/bread_page.html:13,29`, `templates/tags/gallery.html:4`. 판 사이에 파일명이나 크기 처리가 바뀔 수 있다(**추측**). 기준: 빵 목록 이미지는 `width="180" height="180"`.
- **영향받는 keep.md 기능**: 이미지가 있는 모든 화면, API 이미지 URL.
- **얽힘**: P16(원본 파일이 있어야 렌디션을 다시 만든다).
- **완료 상태**: 이미지가 깨지지 않고 같은 크기로 나온다.
- **직접 확인**: `/breads/`의 `<img>`가 `width="180" height="180"`인지 기준 `html/breads.html`과 비교. 홈 히어로와 블로그 카드 이미지가 보인다.

### P16. 미디어 원본 파일이 git 밖에 있어 사라질 수 있다
- **근거**: `bakerydemo/media`(9.5MB)는 git이 무시한다(`bakerydemo/media/.gitignore:2`, git 추적 1개). 기준 백업(`baseline-db`)에는 DB만 있고 이미지 파일은 없다(**확인**). 이 복사는 아직 하지 않았다.
- **영향받는 keep.md 기능**: 모든 이미지, 갤러리, 데이터(이미지가 그대로).
- **얽힘**: P15.
- **완료 상태**: 업그레이드 전에 `media`를 복사해 두었고, 후에 파일 수와 용량이 같다.
- **직접 확인**: 전후로 `(Get-ChildItem bakerydemo\media -Recurse -File).Count`와 용량을 비교한다(지금 용량은 9.5MB).

### P17. ☰ 모바일 메뉴가 jQuery 1.12.4 + bootstrap.js 3.x에 의존한다
- **근거**: `templates/includes/header.html:8`(`data-toggle="collapse"`), `templates/base.html:42-43`(jQuery 1.12.4, bootstrap.min.js). Django/Wagtail 업그레이드가 이 정적 파일을 건드리지는 않지만, 교체하면 메뉴가 열리지 않는다(**확인**: 코드). 서버 응답 테스트로는 못 지킨다.
- **영향받는 keep.md 기능**: ☰ 모바일 메뉴(keep.md A, request.md 메뉴).
- **얽힘**: 없음(독립). JS를 바꾸는 시점에만 문제가 된다.
- **완료 상태**: 좁은 화면에서 ☰를 누르면 메뉴가 열리고 다시 누르면 접힌다.
- **직접 확인**: 브라우저 개발자 도구에서 폭을 375px로 줄이고 ☰를 눌러 본다(직접 눈으로 확인해야 하고 자동 테스트는 아직 없다).

### P18. 외부 연동 API 응답이 같은지 확인되지 않았다
- **근거**: `wagtail.api.v2`는 8.1에서 "변경 없이 유지"되지만 8.2부터 deprecation 경고, 9.0에서 제거 예정이며 별도 패키지로 분리된다(문서). 8.1 응답이 현재와 같은지는 **추측**. DRF는 8.0부터 `>=3.18.0`이 필요하다(PyPI **확인**). 위치: `api.py:1-14`, `urls.py:23`. 모델에 `api_fields`가 없어 기본 필드만 나온다(검색 0건).
- **영향받는 keep.md 기능**: 외부 연동 API(`/api/v2/pages/` 응답의 항목 이름과 값), images, documents, 이미지 URL.
- **얽힘**: 묶음 A(P02의 DRF 범위).
- **완료 상태**: 기준 응답과 항목 이름과 값이 같다.
- **직접 확인**: `notes\after\api\`와 `notes\baseline\api\`를 `git diff --no-index --stat`으로 비교. `/api/v2/pages/?limit=20`의 `meta.total_count`가 30, `/api/v2/images/?limit=20`이 37.

### P19. `/sitemap.xml`이 달라질 수 있다
- **근거**: 8.1은 `WAGTAIL_I18N_ENABLED`일 때 모든 로케일의 페이지를 사이트맵에 넣는다(문서). 위치: `settings/base.py:189`, `urls.py:8`. 로케일이 `en` 하나뿐이라 변화가 없을 가능성이 높다(**추측**). 기준은 30개 URL이다.
- **영향받는 keep.md 기능**: `/sitemap.xml`.
- **얽힘**: 없음(독립).
- **완료 상태**: 기준과 같은 30개 URL.
- **직접 확인**: `(curl.exe -s http://127.0.0.1:8040/sitemap.xml | Select-String "<loc>").Count`가 `30`.

### P20. 문의 제출 기록(`form_data`)의 저장 형식이 바뀐다
- **근거**: `AbstractFormSubmission.form_data`가 4.0에서 TextField에서 JSONField로 바뀐다(문서). 코드에서 `form_data`를 직접 쓰는 곳은 없다(검색 0건). 기존 제출 1건(2019-02-15, `Scot Hacker`)이 변환 대상(DB). 위치: `base/models.py:350-357`.
- **영향받는 keep.md 기능**: 문의 제출 → DB 저장, 감사 화면.
- **얽힘**: 묶음 B(P03 선행).
- **완료 상태**: 기존 제출 1건이 그대로 읽히고, 새 제출도 저장되며 감사 화면이 뜬다.
- **직접 확인**: DB 복사본에서 `select count(*) from wagtailforms_formsubmission`이 마이그레이션 뒤에도 1이고 `your_name`이 `Scot Hacker`. `/contact-us/`에서 제출하면 감사 화면이 뜨고 건수가 2가 된다. 서버 창에 `us@example.com`으로 가는 메일 본문이 찍힌다(`settings/dev.py:5` 콘솔 백엔드).

---

## 올리지 않은 줄

`notes/gap.md` 행:

| gap | 줄 | 올리지 않은 이유 |
|---|---|---|
| 5 | Pillow 9.5.0 | 이 PC(Windows)에는 cp312 휠이 있고 8.1 요구 `>=9.1`도 충족한다. Linux/macOS 소스 빌드는 **추측**이라 이 환경에서는 막지 않는다. |
| 10 | 운영 패키지(`production.txt`) | 배포 경로에만 해당하고 keep.md의 유저 기능과 무관하다. |
| 18 | Elasticsearch 5 백엔드 | 운영 검색에만 해당한다. 개발 검색은 DB 백엔드(`settings/base.py:181`)다. |
| 21 | 라우팅과 폼 | `@route`는 4.0 노트에서 제거 계획이 없고 시그니처도 호환돼 낮은 위험이다. |
| 22 | Python 3.12/Django 6 제거 API | `bakerydemo/` 아래 `.py`에서 해당 API 검색 결과가 0건이다. |
| 29 | Google Maps | 외부 스크립트와 키는 업그레이드와 무관하다(키 하드코딩은 별개의 보안 문제). |
| 35 | SQLite 최소 버전 | Django 6.0의 요구 버전을 못 찾았지만 `migrate`가 성공하면 확인되므로 별도 문제로 세우지 않았다(P03·P05 확인에서 함께 걸린다). |

`notes/keep.md` 기능:

| keep.md 기능 | 올리지 않은 이유 |
|---|---|
| 헤더 검색 `/search`(슬래시 없는 경로) | `CommonMiddleware`가 처리하고(`settings/base.py:81`) 변경 요인이 보이지 않는다. |
| 정적 파일, 파비콘 | `staticfiles_urlpatterns`와 `STATIC_URL`은 개발용이라 변경 요인이 없다(운영 저장소 설정은 P09). |
| 갤러리 | `Image.objects.filter(collection=…)`(`gallery_tags.py:11`)는 단순 쿼리다(히어로의 `self`는 P13). |
| 빵 목록 12개 나눔, 정렬 | Django `Paginator`(`breads/models.py:197`)와 `-first_published_at`(`:183`)로 변경 요인이 없다. |
| 매장 영업시간, 영업 상태 | `Orderable`과 `datetime.now()`(`locations/models.py:185-186`)라 업그레이드 요인이 없다. 시각만 고정하면 된다. |
| `/documents/…` | `wagtail.documents.urls` import는 되고 DB에 문서가 0건이라 확인할 대상이 없다. |
| 공개된 것만 노출 | `.live()` 쿼리(`blog/models.py:173,207`, `breads/models.py:183`, `locations/models.py:117`, `search/views.py:21-36`)로 변경 요인이 없다. |
| 미반영 수정본(공개본 표시) | 개정 저장 구조가 판 사이에 바뀌었는지 문서에서 확인하지 못했다(근거 없는 **추측**이라 문제로 올리지 않았다). 근거를 찾으면 올린다. |
| 사이트 레코드(기본 사이트로 메뉴 표시) | `Site.find_for_request`의 import 문제는 P03에 포함돼 있다. |

## 아직 하지 못한 것
- 중간 판(3.x–7.x)에서의 import, 마이그레이션, 렌더링은 확인하지 못했다.
- 8.1에서의 API 응답, 검색 결과, 블록 렌더링은 기준 스냅샷과 비교해야 확정된다.
- 미디어 파일 복사(P16)는 아직 하지 않았다.
- ☰ 메뉴(P17)와 아이콘 모양(P11)은 사람이 브라우저에서 직접 봐야 한다.
