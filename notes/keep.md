# 유지할 기능 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올려도 그대로여야 하는 것

범위: 유저가 쓰는 화면과 외부 연동 API. 관리 화면(`/admin/`, `/django-admin/`)은 제외한다.
출처: `notes/request.md`의 「유지할 기능」(요청 원문) + 코드(`urls.py`, 각 `models.py`, 템플릿)를 읽어 보탠 항목.
표기: ⚠️ = 업그레이드에서 깨지기 쉬운 지점. `[요청]` = request.md 원문 항목, 나머지는 코드에서 보탠 것.

## 요청 원문 (request.md)
- [ ] [요청] 메뉴: 홈과 위 메뉴로 모든 화면에 간다. 좁은 화면에서는 ☰ 단추로 메뉴가 열린다
- [ ] [요청] 블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다
- [ ] [요청] 빵: 빵마다 원산지와 종류가 보인다
- [ ] [요청] 매장: 영업시간과 영업 상태 문구가 보인다
- [ ] [요청] 검색: 검색하면 맞는 글 · 빵 · 매장이 나온다
- [ ] [요청] 문의: 문의를 보내면 감사 화면이 뜬다
- [ ] [요청] 외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다
- [ ] [요청] 데이터: DB의 페이지와 이미지가 그대로다

## A. 공통 화면
- [ ] **헤더 메뉴**: 로고(`/`)와 상단 메뉴(빵, 매장, 블로그, 갤러리, 문의, 소개)가 사이트 루트의 메뉴 노출 페이지를 순서대로 보여 주고, 클릭하면 해당 화면으로 간다.
- [ ] 현재 위치한 메뉴 항목이 활성 표시된다 (`calling_page.url_path` 기준).
- [ ] ⚠️ **좁은 화면 ☰ 단추**를 누르면 메뉴가 열리고 다시 누르면 접힌다. 지금은 jQuery 1.12와 `bootstrap.js 3.3.7`(`data-toggle="collapse"`)에 의존한다. 서버 응답 테스트로는 못 지키므로 브라우저 테스트가 필요하다.
- [ ] **헤더 검색 폼**: `GET /search`(슬래시 없음, 파라미터 `q`)로 간다. 슬래시 유무로 404가 나지 않아야 한다.
- [ ] **푸터**: 외부 링크 3개(GitHub, Twitter, wagtail.org)와 관리자가 입력한 푸터 문구(`FooterText`)가 보인다. ⚠️ 아이콘은 FontAwesome 글꼴이다.
- [ ] 브레드크럼이 하위 페이지에서 올바른 경로로 나온다.
- [ ] 404와 500 화면이 사이트 디자인으로 뜬다.
- [ ] 이미지와 정적 파일(CSS, JS, 파비콘)이 깨지지 않고 나온다.
- [ ] **`<title>`과 meta description**: 제목은 `Wagtail demo bakery` + `seo_title` 또는 `title`, 설명은 `search_description`. (`templates/includes/head.html:11-23`)
- [ ] **body 클래스** `template-<모델이름>`이 붙는다. CSS가 이 클래스에 기대는지 확인한다. (`templates/base.html:7`)
- [ ] **`/favicon.ico`**: DEBUG일 때만 `static/img/bread-favicon.ico`로 리다이렉트한다. (`urls.py:34-38`)

## B. 페이지별
- [ ] **홈(`/`)**: 히어로 이미지와 소개 문구, 하위 섹션(빵, 블로그, 매장 등)의 추천 항목이 나온다.
- [ ] **일반 페이지(소개)**: 본문 블록(제목, 문단, 인용, 이미지, 임베드)이 모두 렌더링된다. ⚠️ StreamField 블록 렌더링은 Wagtail 업그레이드에서 바뀌기 쉽다.
- [ ] **갤러리**: 선택한 컬렉션의 이미지가 모두 나온다 (`gallery_tags`).
- [ ] **블로그 목록**: 글이 `-date_published` 순서(최신 먼저)로 나온다. 저자와 태그가 보인다.
- [ ] **블로그 태그**: 태그를 누르면 `/<블로그경로>/tags/<slug>/`로 이동하고, 그 태그의 글만 남는다.
- [ ] 존재하지 않는 태그는 목록으로 리다이렉트되고 안내 메시지가 뜬다 (`There are no blog posts tagged with "..."`).
- [ ] **블로그 글**: 본문, 저자, 태그, 날짜, 이미지가 나온다.
- [ ] **빵 목록**: `-first_published_at` 순서이고, 12개씩 페이지가 나뉜다. 이전, 다음, 번호 링크가 동작한다.
- [ ] **빵 상세**: 원산지(Country)와 종류(BreadType), 재료가 보인다.
- [ ] **매장 목록**: 이름(title) 순서로 나온다.
- [ ] **매장 상세**: 주소, 지도 좌표(`lat_long`), 요일별 영업시간, 영업 상태 문구(`is_open`)가 보인다.
- [ ] ⚠️ 영업 상태는 현재 시각과 요일(`datetime.now()`, `%a`)에 따라 달라진다. 비교하려면 시각과 로케일을 고정해야 한다.
- [ ] **검색**: `/search/?q=키워드`가 맞는 블로그, 빵, 매장 글만 보여 준다(이 셋만 대상). 빈 질의는 결과가 없다. 10개씩 페이지가 나뉜다. ⚠️ 결과 순서와 검색 백엔드가 달라질 수 있다.
- [ ] **문의 폼**: 필드가 나오고, 보내면 감사 화면(`thank_you_text`)이 뜬다. 필수 필드를 비우면 오류가 나온다.
- [ ] ⚠️ 문의 제출 데이터가 저장되는지(Wagtail 폼 제출)와 메일 발송 설정이 유지되는지는 범위 여부를 정해야 한다.
- [ ] `/sitemap.xml`이 응답하고 공개 페이지 URL이 담긴다.
- [ ] `/documents/…` 문서 다운로드 링크가 동작한다.

### B-2. 세부 표시 (2차 점검에서 추가)
**홈**
- [ ] 히어로 아래 **CTA**가 `hero_cta_link`가 있으면 링크로, 없으면 글자로만 나온다. (`templates/base/home_page.html:15-21`)
- [ ] **프로모션 영역**(이미지, 제목, 본문)은 셋 중 하나라도 있을 때만 나온다. (`home_page.html:30-36`)
- [ ] **추천 섹션**의 최대 개수: 1번 4개, 2번 3개(소개 15단어로 자름), 3번 6개. (`home_page.html:43,83,92,108`)

**상단 머리말 변형**
- [ ] 일반 페이지는 작은 이미지(width-500) + 제목을 쓴다. (`templates/base/include/header.html:6-13`)
- [ ] 블로그 글, 갤러리, 문의 페이지는 이미지가 있으면 히어로, 없으면 제목만 나온다. **부제(`subtitle`)**가 있으면 같이 나온다. (`include/header-hero.html:3-28`, `blog/models.py:73`)

**블로그**
- [ ] 목록 맨 위에 **태그 목록**(글에 달린 태그의 중복 없는 정렬 목록)이 나온다. (`templates/blog/blog_index_page.html:16-22`, `blog/models.py` `get_child_tags`)
- [ ] 태그 화면 상단에 `Viewing all blog posts by <태그>`가 나온다. (`blog_index_page.html:8-14`)
- [ ] 글이 하나도 없으면 안내 문구 `Oh, snap…`이 나온다. (`blog_index_page.html:48-52`)
- [ ] 목록 카드에 이미지(fill-850x450), 제목, 소개(15단어로 자름), 날짜 + 저자가 나온다. (`blog_index_page.html:29-44`)
- [ ] 글 상세에 저자 아바타(fill-50x50)와 `Tagged with:` 태그 링크가 나온다. (`templates/blog/blog_page.html:17-24,35-40`)

**빵**
- [ ] 목록 카드에 이미지(fill-180x180), 제목, 원산지(`Origin`), 종류(`Type`)가 나온다. (`templates/breads/breads_index_page.html:19-32`)
- [ ] ⚠️ 페이지 번호는 **빵이 2개 이상이면** 항상 나온다(페이지 수가 아니라 항목 수를 센다). 지금은 빵 11개, 한 페이지뿐인데도 나온다. (`breads_index_page.html:41`)
- [ ] ⚠️ 페이지 번호 링크 주소가 `?page=&page=N`처럼 중복된다. 그대로 지킬지 고칠지 정해야 한다. (`templates/includes/pagination.html`)
- [ ] 상세에 재료 목록과 이미지(width-500)가 나온다. 원산지와 종류가 없으면 그 칸이 숨는다. (`templates/breads/bread_page.html:13,29,32-57`)

**매장**
- [ ] 목록 카드마다 **지도 링크(`Map`)**가 `https://google.com/maps/?q=<좌표>`로 가고, 주소도 나온다. (`templates/locations/locations_index_page.html:27-28`)
- [ ] 상세의 영업시간은 요일별로 나오고, 쉬는 날은 `Closed`, 아니면 시작-끝 시각이 나온다. (`templates/locations/location_page.html:44-58`)
- [ ] 상세에 주소(`<address>`), 지도 영역, 본문이 나온다. (`location_page.html:68-84`)
- [ ] 지도 스크립트가 `lat`, `long`, `google_map_api_key`로 만들어진다. 외부 서비스라 자동 테스트에서는 태그 존재만 확인한다. (`location_page.html:88-109`, `locations/models.py:203-207`)

**검색**
- [ ] 결과 줄 접두어가 종류별로 다르다: `Blog post:`, `Location:`, 그 외는 `Bread`. 소개문(`search_description`)이 있으면 같이 나온다. (`templates/search/search_results.html:19-30`)
- [ ] 문구 세 가지: `You searched for “…”` / `No results found` / `You didn’t search for anything!`. (`search_results.html:14-37`)
- [ ] 잘못된 `page` 값은 1페이지로, 범위를 넘는 값은 마지막 페이지로 처리한다. (`search/views.py:48-54`)

**문의 폼**
- [ ] 필드 5개가 이 순서로 나온다: Subject, Your Name, Your Email, Purpose(선택지 `Comment, Question, Feedback`), Body. 필수 필드에는 `*`와 `aria-required`가 붙는다. (`templates/base/form_page.html:37-48`, DB `base_formfield`)
- [ ] ⚠️ 오류 표시는 **제목(subject) 필드 것만** 나온다. 다른 필드 오류는 화면에 안 보인다. (`form_page.html:29-35`)
- [ ] 제출은 같은 URL로 POST하고, 성공하면 감사 화면(`thank_you_text`)이 뜬다. (`form_page.html:27`, `templates/base/form_page_landing.html:10`)

## C. 외부 연동 API (`/api/v2/`)
- [ ] `/api/v2/pages/`: 항목 이름(필드)과 값이 그대로다. `meta`(type, detail_url, slug, first_published_at 등)도 포함한다.
- [ ] 목록 페이징 필드(`meta.total_count`, `limit`, `offset`)와 `?type=`, `?fields=`, `?order=`, `?search=` 쿼리가 동작한다.
- [ ] `/api/v2/pages/<id>/` 상세가 같은 모양으로 나온다 (빵, 블로그, 매장, 일반 페이지 각각).
- [ ] `/api/v2/images/`, `/api/v2/documents/`도 응답한다. 요청서에는 pages만 있지만 코드는 셋을 모두 등록하므로, 포함 여부를 정해야 한다.
- [ ] ⚠️ 이미지 URL과 렌디션 경로 형식이 유지된다. 올리면 파일명 해시가 바뀔 수 있어, 허용할 차이를 미리 정해야 한다.
- [ ] ⚠️ 모델에 `api_fields`가 없으므로 API는 **기본 필드만** 낸다. 소개문, 본문, 원산지 같은 모델 고유 필드는 나오지 않는다. 올린 뒤에도 이 상태가 그대로여야 한다. (`api.py:1-14`, `api_fields` 검색 0건)
- [ ] 비공개 페이지는 API에 나오지 않는다. (D의 "공개된 것만 노출"과 같이 확인)

## D. 데이터
- [ ] 페이지 수와 이미지 수가 업그레이드 전후 같다. 종류별(빵, 블로그, 매장 등) 개수도 같다.
- [ ] 각 페이지의 제목, 슬러그, URL 경로, 공개 상태, 본문이 유지된다.
- [ ] 이미지 파일과 컬렉션, 태그, 저자(People)가 유지된다.
- [ ] 마이그레이션이 데이터 손실 없이 끝난다. ⚠️ StreamField 저장 방식이 바뀌는 구간이 있다.

### D-2. 화면에 안 보이는 결과 (2차 점검에서 추가)
- [ ] **문의 제출 → DB 저장**: 제출하면 `wagtailforms_formsubmission` 행이 1개 늘고 필드 5개가 JSON으로 들어간다. 기존 1건(2019-02-15, Scot Hacker, `Feedback`)이 그대로 남아 있어야 한다. (`base/models.py:350-357`, DB)
- [ ] **문의 메일**: 받는이 `us@example.com`, 보내는이 `you@example.com`, 제목 `Contact message from Wagtail Demo site`. 지금은 콘솔 백엔드라 실제 발송이 아니라 서버 콘솔에 찍힌다. (`base/models.py` FormPage, `settings/dev.py:5`, `settings/production.py:31`, DB `base_formpage`)
- [ ] **검색어 기록**: 검색할 때마다 `wagtailsearch_query`에 조회수가 쌓인다(기준 DB에 `chocolate`, `london`, `circus`, `potato` 4건). (`search/views.py:36-39`)
- [ ] **공개된 것만 노출**: `.live()`로 걸러서 블로그, 빵, 매장, 검색에 비공개 페이지가 안 나온다. 지금 DB에는 비공개가 0건이라 테스트용 비공개 페이지가 따로 필요하다. (`blog/models.py` get_posts, `breads/models.py:183`, `locations/models.py:116`, `search/views.py:23-33`)
- [ ] **미반영 수정본**: `Tracking Wild Yeast`, `The Greatest Thing Since Sliced Bread`는 공개 상태인데 미반영 수정본이 있다. 화면에는 공개본이 나와야 한다. (DB `has_unpublished_changes`)
- [ ] **사이트 레코드**: 사이트 1개(`127.0.0.1:8000`, 루트 페이지 60, 기본 사이트). 다른 포트(8040)로 접속해도 메뉴가 나오는 것은 이 기본 사이트 덕분이다. (`base/templatetags/navigation_tags.py:12`, DB `wagtailcore_site`)
- [ ] **이미지 렌디션**: 화면마다 정해진 크기로 잘려 나온다(`fill-1920x600`, `fill-180x140-c100`, `width-500` 등). 올린 뒤에도 같은 크기여야 한다. (`home_page.html:7,31,49,87,112`, `bread_page.html:13,29`, `tags/gallery.html:4`)

## 참고 — 코드는 있지만 지금 데이터에서 쓰이지 않는 것 (넣을지는 화면에서 확인해 결정)
- 하위 메뉴(드롭다운): 코드는 있으나(`templates/tags/top_menu.html:6-8`, `top_menu_children.html`) 메뉴 노출 페이지 6개가 모두 최상위라 쓰이지 않는다.
- 리다이렉트: `RedirectMiddleware`가 켜져 있으나(`settings/base.py:77`) DB에 0건이다.
- 검색 프로모션, 다국어: `search_promotions` 0건, 언어는 `en` 하나뿐이다. (`settings/base.py:44,189`)
- 임베드 블록: 코드는 있으나(`templates/blocks/embed_block.html`) 쓴 페이지가 0건이다.
- 죽은 코드: `search/search_box.html`(`query` 파라미터라 검색 뷰의 `q`와 안 맞음), `tags/sidebar_menu.html`(없는 태그 사용), `form_page.html:10`의 `page.intro`(없는 필드).

## 아직 정해야 할 것
- 빵 상세와 매장 상세의 정확한 문구와 표시 항목은 템플릿으로 확정하지 않았다. 테스트로 만들 때 현재 화면을 기대값으로 삼는다.
- 지도(`GOOGLE_MAP_API_KEY`)는 외부 서비스라 자동 테스트에서 빼고, 좌표와 스크립트 태그가 있는지만 확인한다.
- 문의 메일 발송, API의 images/documents 포함 여부, "화면이 원본과 같다"의 허용 차이(폰트, 아이콘 등)를 정한다.
- 원본의 어색한 동작(빵 목록의 항상 나오는 페이지 번호, `?page=&page=N` 링크, 문의 오류가 제목 필드만 표시)을 그대로 지킬지 고칠지 정한다.
