# 올리기를 막는 것과 깨질 위험 — Wagtail 2.16 → 8.1 · Django 4.0 → 6 · Python 3.10 → 3.12

작성: 2026-12-10. 이 문서는 읽기만 해서 만들었다(저장소 코드는 고치지 않았고 패키지도 설치하지 않았다).
관련 문서: `notes/request.md`(요청) · `notes/keep.md`(지킬 기능) · `notes/baseline/`(2022 원본 기준 스냅샷).

## 확인 수준 표기
- **확인**: 이번에 직접 본 코드 · 명령 출력 · PyPI 메타데이터.
- **문서**: Wagtail「Upgrading Wagtail」지원 표와 릴리스 노트, Django 릴리스 노트에서 가져온 내용.
- **추측**: 직접 확인하지 못한 것. 중간 판(3.x–7.x)에서의 import · 마이그레이션 · 렌더링, 8.1에서의 API 응답 · 검색 결과 · 블록 렌더링이 여기에 든다.
- 등급: 🚫 막음(올리면 앱이 뜨지 않거나 설치가 안 된다) · ⚠️ 위험(올리면 깨질 수 있다) · ✅ 낮음.

## 1. 막는 것 — 패키지별 요구 범위 (PyPI 메타데이터, 확인)

| 패키지 | 현재 (`.venv`) | 현재 판이 묶는 범위 | 목표(8.1)가 요구하는 범위 | 단계별로 막는 지점 |
|---|---|---|---|---|
| **Python** | 3.10.22 | Wagtail 2.16.3 `>=3.7` | Wagtail 8.1 `>=3.11`, Django 6.0.11 `>=3.12` | Django 4.0.10 분류에는 3.8~3.10만 있고 3.12는 Django 4.2.28부터 나온다. Python 3.12로 가려면 Django를 먼저 4.2 이상으로 올려야 한다. |
| **Django** | 4.0.10 (`requirements/base.txt:1` `>=4.0,<4.1`) | 2.16.3과 3.0.3은 `<4.1`, 4.0.4~4.2.4는 `<4.2`, 5.0.5/5.1.3은 `<4.3` | 6.0.6~6.3.7은 `<6.0,>=4.2`, 7.4/8.0/8.1은 `>=5.2` | 5.2 이상은 Wagtail 7.4부터만 허용한다. Django 6.0은 Wagtail 7.2~8.1 행에만 있다(문서 표). |
| **Wagtail** | 2.16.3 (`base.txt:3` `>=2.16,<2.17`) | – | 8.1 | 문서는 "한 번에 한 feature release씩" 올리라고 권고한다(Django/Python은 별도 단계). LTS를 반드시 거치라는 말은 없다. 2.16에서 8.1까지 feature release가 19개다. |
| **django-modelcluster** | 5.3 | 2.16.3 `>=5.2,<6` | 3.0.3부터 `>=6.0,<7`, 6.0.6 `>=6.2.1`, 8.1 `>=6.5,<7` | **첫 단계(3.0)에서 막힌다.** |
| **django-taggit** | 2.1.0 | 2.16.3 `>=2.0,<3` | 4.0.4 `<4`, 5.1.3 `<5`, 6.0.6 `>=4.0,<5.1`, 6.3.7 `>=5.0,<6.2`, 8.1 `>=5.0,<7` | 3.0.3은 `<3.0`이라 2.1.0으로 3.0까지 가능하고, 4.0 이후부터 올려야 한다. |
| **djangorestframework** | 3.15.1 | 2.16.3 `>=3.11.1,<4` | 6.3.7 `>=3.15.1`, 8.0/8.1 `>=3.18.0` | 8.0 단계에서 막힌다. |
| **django-filter** | 21.1 | 2.16.3 `<22` | 4.0.4 `<23`, 6.0.6 `>=23.3,<24`, 8.1 `>=23.3` | 6.0 단계에서 막힌다. |
| **beautifulsoup4** | 4.9.3 | 2.16.3 `<4.10` | 7.4/8.0/8.1 `>=4.13.3,<5` | 7.4 단계에서 막힌다. |
| **Willow** | 1.4.1 | 2.16.3 `<1.5` | 5.1.3 `[heif]>=1.6.2,<1.7`, 6.3.7부터 `[heif]>=1.11,<2` | 5.1 단계에서 막힌다. |
| **django-treebeard** | 4.7.1 | 2.16.3 `>=4.5.1,<5` | 7.4/8.x `>=4.8,<6` | 7.4 단계에서 막힌다. |
| **Pillow** | 9.5.0 | 2.16.3 `>=4.0,<10` | 5.0.5 `>=9.1,<11`, 7.0.6/8.1 `>=9.1` | 9.5.0은 2.16.3 범위 안이고 8.1 요구도 충족한다. PyPI에 cp312 휠은 Windows용 2개(win32, win_amd64)뿐이라 Linux/macOS는 소스 빌드가 필요할 수 있다(**추측**). |
| **modelsearch** (새로 생김) | 없음 | – | 7.4 `>=1.3,<1.4`, 8.1 `>=1.3.2,<1.4`, Python `>=3.10` | 7.4 단계에서 새로 필요해진다. |
| **laces** · django-ninja · django-tasks · django-permissionedforms | 없음 | – | 6.0.6부터 `laces>=0.1,<0.2`. 8.1은 나머지 셋도 요구한다. | 올릴 때 새로 설치된다. |
| **django-dotenv** | 1.4.1 | – | 분류에 Python 3.2~3.4만 있고 `requires_python`이 없다. 최신 1.4.2도 사실상 정지 상태다. | `python-dotenv`에는 `read_dotenv`가 없다(실행으로 확인: `AttributeError`). Django 6/3.12에서 이 패키지 자체가 동작하는지는 **추측**. |
| **django-debug-toolbar** | 3.8.1 (`base.txt:5` `>=3.2,<4`) | `requires_python>=3.7`, 분류는 3.11까지 | 9.0.0은 Django `>=5.2` | 중간 단계별 호환 판은 **추측**. |
| **wagtailfontawesome** | 1.1.4 (`base.txt:4` `>=1.1.3,<1.2`) | 메타데이터에 상한이 없다 | 1.2.1도 상한이 없고 8.1에서 import는 된다 | 렌더링 동작은 **추측**. |
| **운영 패키지** | `production.txt:2` `elasticsearch==5.5.3`, `:4` `dj-database-url==0.4.1`, `:7` `whitenoise>=5.0,<5.1`, `:8` `boto3==1.9.189`, `:10` `django-storages>=1.8,<1.9`, `:12` `botocore<1.13`, `:14` `django-redis==5.2.0` | – | django-storages 1.14.6은 Django 5.1까지 명시, whitenoise 6.12는 6.0까지, django-redis 7.0은 `>=5.2`, dj-database-url 3.1.2는 Django 6 명시 | 3.12/Django 6에서의 실제 동작은 **추측**. |

## 2. 구분별 표 (패키지 · 코드 · 템플릿 · 프런트 · 데이터)

| # | 구분 | 등급 | 내용 | 근거 | 확인 | 영향받는 keep.md 기능 |
|---|---|---|---|---|---|---|
| 1 | 패키지 | 🚫 | **Python**: 현재 3.10.22. Wagtail 8.1은 3.11–3.15, Django 6.0은 3.12–3.14를 요구. Wagtail이 3.12를 처음 지원하는 판은 5.2 LTS. | `.venv` pip list, 지원 표 8.1 행, `runtime.txt`(3.10.2), `Dockerfile:1`(3.9), PyPI `wagtail 8.1` `requires_python>=3.11` | 확인+문서 | 전체 |
| 2 | 패키지 | 🚫 | **Django**: 현재 4.0.10(`<4.1`). Wagtail 8.1은 Django 5.2/6.0/6.1을 요구. 지원 표에서 Django 4.0을 지원하는 마지막 Wagtail은 4.1 LTS(5.0 행부터 없음). | `requirements/base.txt:1`, 지원 표 | 확인+문서 | 전체 |
| 3 | 패키지 | 🚫 | **Wagtail**: `<2.17`. 한 번에 한 feature release씩 올리라는 권고(19단계). | `requirements/base.txt:3`, 지원 표, "upgrading one feature release at a time" | 확인+문서 | 전체 |
| 4 | 패키지 | 🚫 | **하위 패키지 요구 범위**: 위 1장의 표 참고(modelcluster, taggit, DRF, django-filter, beautifulsoup4, Willow, treebeard, modelsearch 등). | PyPI `wagtail` 각 판 메타데이터, `.venv` pip list | 확인 | 블로그 태그, API, 이미지 |
| 5 | 패키지 | ⚠️ | **Pillow 9.5.0**: 2.16.3 범위(`<10`)와 8.1 요구(`>=9.1`) 모두 충족. PyPI 파일 66개 중 cp312는 Windows 휠 2개뿐 → "3.12용 설치 파일이 없다"는 Windows에서는 사실과 다르다. Linux/macOS는 소스 빌드 필요 가능(**추측**). | PyPI `Pillow/9.5.0` 파일 목록 | 확인 / 빌드는 추측 | 이미지, 렌디션 |
| 6 | 패키지 | 🚫 | **modeladmin**: 6.0에서 제거, 외부 패키지 `wagtail-modeladmin`으로 이동. 그런데 `wagtail-modeladmin 2.5.0`은 Wagtail ≥7.0을 요구하므로 6.0–6.4 구간용 판은 따로 찾아야 한다(**추측**). | 6.0 릴리스 노트, PyPI `wagtail-modeladmin 2.5.0` | 문서+확인 / 중간 구간은 추측 | 없음(관리 화면). 앱 로딩 실패로 전체 영향 |
| 7 | 패키지 | ⚠️ | **django-debug-toolbar 3.8.1**: 9.0.0은 Django ≥5.2. 중간 단계별 호환 판은 **추측**. | `base.txt:5`, PyPI, `urls.py:5,24` | 확인 / 중간은 추측 | 없음(개발 도구). import가 `urls.py`에 조건 없이 있어 실패하면 전체 장애 |
| 8 | 패키지 | ⚠️ | **wagtailfontawesome 1.1.4**: 1.2.1은 상한이 없고 8.1에서 import는 된다. 렌더링은 확인 못 함. | `base.txt:4`, 임시 환경 import 결과 | 확인 / 렌더링은 추측 | 푸터, 브레드크럼 아이콘 |
| 9 | 패키지 | 🚫 | **django-dotenv**: 패키지가 범위를 요구해서가 아니라 `python-dotenv`에 `read_dotenv`가 없어서 막힌다. | `manage.py:9`, `wsgi.py:16`, `base.txt:2`, 실행 결과 `AttributeError` | 확인 | 서버 기동 자체 |
| 10 | 패키지 | ⚠️ | **운영 의존성**(위 1장 마지막 줄). 개발 경로에는 영향이 없다. | `requirements/production.txt:2,4,7,8,10,12,14` | 확인(범위) / 동작은 추측 | 없음(배포 경로) |
| 11 | 코드 | 🚫 | **`wagtail.core`**: 3.0에서 `wagtail`로 이름 변경(`wagtail updatemodulepaths` 명령 제공), 5.0에서 제거. 8.1에서 `ModuleNotFoundError`. | `base/models.py:16-17`, `base/blocks.py:3`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `navigation_tags.py:3`, `load_initial_data.py:8`, `urls.py:9`, `settings/base.py:60` | 문서+확인 | 전체 |
| 12 | 코드 | 🚫 | **과거 마이그레이션 16개**가 `wagtail.core.*`를 import. 위 명령이 마이그레이션도 고쳐 주는지는 문서에 없다(**추측**). | `*/migrations/*.py` 16개(예: `base/migrations/0001_initial.py:8-9`) | 확인 / 자동 수정은 추측 | 데이터 전체(마이그레이션 로딩) |
| 13 | 코드 | 🚫 | **`edit_handlers`와 전용 패널**: 3.0에서 `panels`로 변경, 5.0에서 제거. `StreamFieldPanel`, `ImageChooserPanel`, `SnippetChooserPanel`이 5.0 제거 목록에 있다. `PageChooserPanel`은 제거 목록에 없고 8.1에도 남아 있어 **막히지 않는다**. | `base/models.py:8,13-14,19,60,129,130,253,257,261,265,269-277,320,321,356,357`, `blog/models.py:13,16,18,38,82,83,156`, `breads/models.py:7,14,127,128,174`, `locations/models.py:10,13,123,169,170` | 문서+확인 | 없음(관리 화면). import 실패로 전체 영향 |
| 14 | 코드 | 🚫 | **StreamField**: `use_json_field`가 3.0에서 추가, 5.0에서 필수, 6.0에서 효과 없음. 5.0 전에 TextField에서 JSON으로 마이그레이션이 필요하다고 문서에 있다. 건너뛰면 본문 데이터가 위험. | `base/models.py:124,174,306,350`, `blog/models.py:70`, `breads/models.py:101`, `locations/models.py:142` | 문서 | 홈, 일반, 블로그, 빵, 매장 본문, 문의 폼 본문 |
| 15 | 코드 | 🚫 | **`Query` 이동**: 5.0에서 `wagtail.contrib.search_promotions`로 이동. 8.1의 `wagtail/search/models.py`에는 `class Query`가 없고 contrib 쪽에만 있다. 앱은 이미 `INSTALLED_APPS`에 있다. 6.0 노트는 설정 누락 시 불필요한 마이그레이션이 생길 수 있다고 경고. | `search/views.py:6,36-39`, `settings/base.py:44` | 문서+확인 | 검색 화면(import 실패), 검색어 기록 |
| 16 | 코드 | ⚠️ | **검색 구현 변경**: 8.1의 `wagtail/search/models.py`가 외부 패키지 `modelsearch`를 import한다(7.4 `>=1.3,<1.4`, 8.1 `>=1.3.2,<1.4`). 결과 순서와 내용이 달라지는지는 **추측**. | `search/views.py:21-36`, 임시 환경 `wagtail/search/models.py`, PyPI `wagtail 7.4/8.1` | 확인(import, 요구 범위) / 동작은 추측 | 검색(맞는 글·빵·매장, 순서) |
| 17 | 코드 | 🚫 | **제거된 Django 설정**: `STATICFILES_STORAGE`, `DEFAULT_FILE_STORAGE`는 5.1에서 제거(`STORAGES`가 있음, Django 6 전역 설정 확인). `USE_L10N`은 5.0에서 제거(남아 있어도 오류는 아닌 듯하나 **추측**). | `settings/production.py:92,101,110`, `settings/base.py:152` | 문서+확인 | 운영 정적/미디어 서빙 |
| 18 | 코드 | ⚠️ | **Elasticsearch 5 백엔드**: 6.0에서 제거(문서는 ES 7/8로 먼저 올리라고 안내). | `settings/production.py:54` | 문서+확인 | 운영 검색만 |
| 19 | 코드 | ⚠️ | **API v2**: 8.1에서는 "변경 없이 유지"되지만 8.2부터 deprecation 경고, 9.0에서 제거 예정이며 별도 패키지로 분리된다. 8.1 응답이 현재와 같은지는 **추측**이라 기준 스냅샷 비교가 필요. | `api.py:1-14`, `urls.py:23`, 8.1 릴리스 노트 | 문서 / 응답 동일성은 추측 | 외부 연동 API 전체 |
| 20 | 코드 | ⚠️ | **사이트맵**: 8.1은 `WAGTAIL_I18N_ENABLED`일 때 모든 로케일을 포함한다. 로케일이 `en` 하나뿐이라 변화가 없을 가능성이 높다(**추측**). 기준은 30개 URL. | `settings/base.py:189`, DB `wagtailcore_locale`, `urls.py:8` | 문서+확인 / 영향은 추측 | `/sitemap.xml` |
| 21 | 코드 | ✅ | **라우팅과 폼**: `@route`는 4.0 노트에서 제거 계획 없음. `get_context(request, *args, **kwargs)` 시그니처는 호환. 코드에서 `form_data`, `construct_wagtail_userbar`, `submissions_list_view_class`를 쓰는 곳은 없다. | `blog/models.py:181-182`, `base/models.py:350-357`, grep 0건 | 문서+확인 | 블로그 태그, 문의 |
| 22 | 코드 | ✅ | **Python 3.12/Django 6 제거 API**: `url(`, `ugettext`, `force_text`, `index_together`, `default_app_config`, `distutils`, `imp`, `pytz`를 `bakerydemo/` 아래 `.py`에서 검색한 결과 0건. `DEFAULT_AUTO_FIELD`가 명시돼 6.0 기본값 변경(BigAutoField)의 영향이 없다. 문의 폼에 URL 필드가 없어 6.0의 `forms.URLField` https 기본값 변경도 영향이 없다. | `settings/base.py:91`, DB `base_formfield`, 위 검색 | 확인 | 문의 |
| 23 | 템플릿 | 🚫 | **`wagtailfontawesome` 태그**: 패키지를 바꾸면 템플릿 로드가 실패해 모든 화면이 500이 된다. | `templates/includes/head.html:30-31` | 확인 | 전체 |
| 24 | 템플릿 | ⚠️ | **`self` 변수**: 8.1 코드에는 아직 있다(`wagtail/models/pages.py:1334`). 릴리스 노트 7개에서 `self` 언급은 못 찾았다(문서 상태 불명). 제거되면 `<title>`, 메타, 히어로, 브레드크럼, 메뉴 활성 표시가 빈다. | `base.html:7,12`, `head.html:16-23`, `base/gallery_page.html:5`, `blog/blog_page.html:6`, `location_page.html:14`, `navigation_tags.py:48,68,81` | 확인(코드) / 향후는 추측 | 메뉴 활성 표시, 브레드크럼, `<title>`, 히어로 |
| 25 | 템플릿 | ⚠️ | **블록 템플릿**의 `{{ self.* }}`와 `{{ self }}`는 StreamField 렌더링에 의존한다. 8.1에서의 동작은 확인 못 함. | `templates/blocks/heading_block.html:6-13`, `image_block.html:4-5`, `blockquote.html:3-4`, `paragraph_block.html:1`, `embed_block.html:3` | 추측 | 일반, 블로그, 빵, 매장 본문 |
| 26 | 템플릿 | ⚠️ | **이미지 렌디션**(`fill-WxH`)은 판 사이에 파일명이나 크기 처리가 바뀔 수 있다. | `home_page.html:7,31,49,87,112`, `bread_page.html:13,29`, `tags/gallery.html:4` | 추측 | 이미지가 있는 모든 화면 |
| 27 | 프런트 | ⚠️ | **jQuery 1.12.4 + bootstrap.js 3.x**: Django/Wagtail 업그레이드가 이 정적 파일을 건드리지는 않는다. 다만 교체하면 ☰ 메뉴와 드롭다운이 깨진다. 업그레이드 자체를 막지는 않는다. | `base.html:42-43`, `includes/header.html:8`, `tags/top_menu.html:7` | 확인 | ☰ 메뉴(브라우저 테스트 필요) |
| 28 | 프런트 | ⚠️ | **FontAwesome 글꼴** 클래스를 푸터와 브레드크럼이 쓴다. 8번 패키지를 바꾸면 아이콘이 사라진다. | `includes/footer.html:10-27`, `tags/breadcrumbs.html:11` | 확인 | 푸터, 브레드크럼 |
| 29 | 프런트 | ✅ | **Google Maps**: 외부 스크립트와 키는 업그레이드와 무관하다(키 하드코딩은 별개의 보안 문제). | `location_page.html:109`, `settings/base.py:176` | 확인 | 매장 지도 |
| 30 | 데이터 | 🚫 | **StreamField 본문(7개 모델)**의 TextField→JSON 변환이 데이터 손실 지점. 기준 DB는 `baseline-db`에 있다. | 14번 근거, DB 페이지 31개 | 문서 | 모든 본문 |
| 31 | 데이터 | ⚠️ | **`FormSubmission.form_data`**가 4.0에서 TextField→JSONField로 바뀐다. 기존 제출 1건(2019-02-15)이 변환 대상. | 4.0 릴리스 노트, DB `wagtailforms_formsubmission` | 문서+확인 | 문의 제출 기록 |
| 32 | 데이터 | ⚠️ | **검색어 기록 4건**(`wagtailsearch_query`)이 `Query` 이동(15번)과 함께 마이그레이션된다. 테이블 처리 방식은 **추측**. | DB, 5.0·6.0 릴리스 노트 | 문서+확인 / 처리는 추측 | 검색어 기록 |
| 33 | 데이터 | ⚠️ | **미디어 파일 9.5MB**(`bakerydemo/media`)는 git이 무시하고, 기준 백업(`baseline-db`)에도 DB만 있고 파일은 없다. 업그레이드 전에 따로 복사하지 않으면 이미지 원본을 되돌릴 수 없다. | `bakerydemo/media/.gitignore:2`, `du -sh` = 9.5M, git 추적 1개 | 확인 | 모든 이미지, 갤러리 |
| 34 | 데이터 | ⚠️ | **마이그레이션 상태**가 과거 `wagtail.core` import에 묶여 있다. 문서는 한 번에 변경이 많으면 `makemigrations`가 실패할 수 있다고 경고. | 12번 근거, Upgrading Wagtail "liable to fail" | 문서 | 데이터 전체 |
| 35 | 데이터 | ⚠️ | **SQLite 최소 버전**: Django 6.0 노트에서 찾지 못했다(5.1에서 3.31로 올랐다는 기록만 확인). 현재 환경의 SQLite 버전은 확인하지 않았다. | Django 5.1 릴리스 노트 | 추측 | 데이터(DB 접근) |

## 3. keep.md 항목별 위험

등급: 🔴 막힘 또는 깨짐 확실 · 🟠 위험 있음 · 🟢 업그레이드 요인이 보이지 않음. 🟢는 직접 실행한 테스트가 없는 상태라 모두 **추측** 수준이다. "행"은 2장 표의 번호.

| keep.md 항목 | 등급 | 이유와 근거 |
|---|---|---|
| 헤더 메뉴 이동 | 🔴 | `Site`가 `wagtail.core`에서 import된다(`navigation_tags.py:3,17`, 행 11). `in_menu()` 쿼리는 `:24,42,62,70`. |
| 현재 메뉴 활성 표시 | 🟠 | `calling_page=self`와 `url_path` 비교(`navigation_tags.py:48,68`, `base.html:12`, 행 24). |
| ☰ 모바일 메뉴 | 🟠 | `data-toggle="collapse"`가 jQuery 1.12.4와 bootstrap.js 3.x에 의존(`header.html:8`, `base.html:42-43`, 행 27). 서버 테스트로는 못 지킨다. |
| 헤더 검색 `/search` | 🟢 | `CommonMiddleware`가 슬래시를 붙여 준다(`settings/base.py:81`). |
| 푸터, 브레드크럼 | 🟠 | `fa fa-*` 아이콘이 `wagtailfontawesome`에 의존(`footer.html:10-27`, `breadcrumbs.html:11`, 행 28). 브레드크럼은 `self`(`navigation_tags.py:81`)도 쓴다. |
| 404/500 | 🟠 | 404는 `base.html`을 확장하므로 head/header 문제가 그대로 따라온다(행 23, 24). |
| 정적 파일, 파비콘 | 🟢 | `staticfiles_urlpatterns`와 `STATIC_URL`은 개발용이라 변경 요인이 없다. 운영 저장소 설정은 `production.py:92,101,110`(행 17). |
| `<title>`, meta, body 클래스 | 🟠 | 전부 `self` 변수에 의존(`head.html:16-23`, `base.html:7`, 행 24). |
| 홈 (CTA, 프로모션, 추천 섹션) | 🟠 | `featured_section_*.specific.children`(`home_page.html:43,83,108`), 이미지 렌디션(행 26), StreamField 본문(행 14). |
| 일반 페이지, 블록 본문 | 🔴 | StreamField JSON 전환(행 14), 블록 템플릿 `self`(행 25). |
| 갤러리 | 🟢 | `Image.objects.filter(collection=…)`는 단순 쿼리(`gallery_tags.py:11`). 히어로는 `self.image`(행 24). |
| 블로그 목록 정렬, 태그 | 🟠 | `ClusterTaggableManager`(`blog/models.py:74`)가 modelcluster, taggit 범위에 묶인다(1장 표). 정렬은 `-date_published`(`blog/models.py:173`). `@route`는 4.0 노트에서 제거 계획 없음(행 21). |
| 블로그 글, 저자 | 🟠 | 저자 스니펫 선택기 `SnippetChooserPanel`이 제거됨(`blog/models.py:18,38`, 행 13). 화면 렌더링 영향은 없다. |
| 빵 목록 12개 나눔, 정렬 | 🟢 | Django `Paginator`(`breads/models.py:197`), `-first_published_at`(`:183`). |
| 빵 상세 (원산지, 종류, 재료) | 🟠 | `ParentalManyToManyField`(`breads/models.py:123`)가 modelcluster 범위에 묶인다. 스니펫은 `register_snippet`(`:19,40,62`). |
| 매장 목록, 상세, 영업시간 | 🟢 | `Orderable`과 단순 쿼리. 영업 상태 `datetime.now()`(`locations/models.py:185-186`)는 업그레이드 요인이 없고 시각만 고정하면 된다. |
| 검색 | 🔴 | `Query`가 `wagtail.contrib.search_promotions`로 이동(`search/views.py:6`, 행 15). 검색 구현이 `modelsearch`로 바뀜(행 16). |
| 문의 폼 | 🟠 | `AbstractEmailForm`(`base/models.py:350`)은 8.0 노트상 변경이 없다. `form_data`가 JSONField로 바뀐다(행 31). 코드에서 `form_data`를 쓰는 곳은 없다. |
| `/sitemap.xml` | 🟠 | 8.1이 i18n에서 모든 로케일을 포함(`settings/base.py:189`, 행 20). 로케일이 `en` 하나라 변화 없음은 **추측**. |
| `/documents/…` | 🟢 | `wagtail.documents.urls` import는 된다. DB에 문서가 0건이라 동작 확인은 **불가**(미검증). |
| API 응답 이름과 값 | 🟠 | v2는 8.1에서 변경 없음, 8.2부터 deprecation 경고, 9.0에서 제거 예정(행 19). 응답 동일성은 **추측**. DRF는 `>=3.18`이 필요(1장 표). |
| API 이미지 URL | 🟠 | 렌디션 파일명 변화 가능(행 26). |
| 데이터 (페이지, 이미지) | 🔴 | StreamField 변환(행 14, 30), 마이그레이션의 `wagtail.core` import(행 12). |
| 문의 저장, 메일 | 🟠 | `form_data` 변환(행 31). 메일은 콘솔 백엔드(`settings/dev.py:5`, `production.py:31`)라 변경 요인이 없다. |
| 검색어 기록 | 🔴 | `Query` 이동과 마이그레이션(행 15, 32). |
| 공개된 것만 노출 | 🟢 | `.live()` 쿼리(`blog/models.py:173,207`, `breads/models.py:183`, `locations/models.py:117`, `search/views.py:21-36`). |
| 미반영 수정본 | 🟠 | 개정(revision) 저장 구조가 판 사이에 바뀌었는지는 문서에서 확인하지 못했다(**추측**). |
| 사이트 레코드 | 🟠 | `Site.find_for_request`(`navigation_tags.py:17`)는 `wagtail.core`에서 import한다(행 11). |
| 이미지 렌디션 | 🟠 | 행 26. 원본 파일은 git 밖이다(행 33). |

## 4. 앞서 한 말의 정정
- "Pillow 9.5에는 3.12용 설치 파일이 없다"는 PyPI 파일 목록과 다르다. cp312 휠이 Windows용 2개 있다(행 5).
- `PageChooserPanel`은 제거되지 않았다. 5.0 제거 목록에 없고 8.1에도 남아 있다(행 13).
- `Query`는 `wagtail.search.models`가 아니라 `wagtail.contrib.search_promotions`에 있다(행 15).
- `CommonMiddleware`는 `settings/base.py:81`에 있다(앞서 75라고 한 것은 오기).

## 5. 아직 하지 못한 것
- 🟢로 표시한 항목은 실제로 실행해 확인하지 않았다.
- 중간 판(3.x–7.x)에서의 import, 마이그레이션, 렌더링은 확인하지 못했다.
- 8.1에서의 API 응답, 검색 결과, 블록 렌더링은 기준 스냅샷(`notes/baseline`)과 비교해야 확정된다.
- 미디어 파일(`bakerydemo/media`)을 별도로 복사해 두는 작업은 아직 하지 않았다.
