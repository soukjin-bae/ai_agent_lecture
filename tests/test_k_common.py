"""keep.md 「A. 공통 화면」 11줄."""
import unittest

from django.test import RequestFactory
from django.views.defaults import server_error

from .support import (BakeryCase, Screen, body_links, content, debug_urls, header_links, quirk)

PAGES = ["/", "/about/", "/blog/", "/blog/bread-circuses/", "/breads/", "/breads/bagel/",
         "/locations/", "/locations/akranes/", "/gallery/", "/contact-us/"]


class CommonScreenTests(BakeryCase):

    def test_a01_header_menu_in_order_and_clickable(self):
        """헤더 메뉴: 로고(/)와 상단 메뉴가 순서대로 나오고, 클릭하면 해당 화면으로 간다."""
        menu = header_links(self.get("/"))
        reach = {}
        for _, href in menu:
            s = self.get(href)
            reach[href] = [s.status, s.title]
        self.observe({"menu": menu, "reach": reach})

    def test_a02_current_menu_item_is_marked_active(self):
        """현재 위치한 메뉴 항목이 활성 표시된다."""
        self.observe({u: self.get(u).active for u in PAGES + ["/search/?q=bread"]})

    @unittest.skip("☰ 단추는 jQuery 1.12 + bootstrap.js 3.3.7의 브라우저 동작이라 서버 응답 테스트로 못 지킨다(keep.md A). 브라우저 확인은 사람이 한다")
    def test_a03_narrow_screen_menu_button_toggles(self):
        """좁은 화면 ☰ 단추가 메뉴를 열고 접는다."""

    def test_a04_header_search_without_slash(self):
        """헤더 검색 폼: /search(슬래시 없음)로 가도 404가 나지 않는다."""
        s = self.get("/search?q=bread", follow=True)
        self.observe({"chain": s.chain, "status": s.status, "lines": content(s)})

    def test_a05_footer_links_and_text(self):
        """푸터: 외부 링크 3개와 관리자가 입력한 푸터 문구가 보인다."""
        facts = {}
        for u in ("/", "/blog/"):
            s = self.get(u)
            facts[u] = {"external": [l for l in s.links if l[1].startswith("http")],
                        "text": s.lines[-2:]}
        self.observe(facts)

    def test_a06_breadcrumb_path_on_child_pages(self):
        """브레드크럼이 하위 페이지에서 올바른 경로로 나온다."""
        facts = {}
        for u in ("/blog/bread-circuses/", "/breads/bagel/", "/locations/akranes/"):
            s = self.get(u)
            crumbs = [l for l in body_links(s) if u.startswith(l[1]) and l[1] != u]
            facts[u] = {"crumbs": crumbs, "top": content(s)[:3]}
        self.observe(facts)

    def test_a07_404_and_500_use_site_design(self):
        """404와 500 화면이 사이트 디자인으로 뜬다."""
        not_found = self.get("/no-such-page/")
        error = Screen(server_error(RequestFactory().get("/")))
        self.observe({
            "404": {"status": not_found.status, "title": not_found.title, "menu": header_links(not_found),
                    "lines": content(not_found)},
            "500": {"status": error.status, "title": error.title, "menu": header_links(error),
                    "lines": content(error)}})

    def test_a08_images_and_static_files_load(self):
        """이미지와 정적 파일(CSS, JS, 파비콘)이 깨지지 않고 나온다."""
        home = self.get("/")
        result = []
        with debug_urls():
            for kind, src in home.assets:
                if src.startswith("/"):
                    result.append([kind, src, self.client.get(src).status_code])
        self.observe(result)

    @quirk("태그 · 검색 화면은 제목이 `Wagtail demo bakery`뿐이고 설명이 비어 있다")
    def test_a09_title_and_meta_description(self):
        """<title>과 meta description: 제목은 `Wagtail demo bakery` + 페이지 제목, 설명은 search_description."""
        facts = {}
        for u in PAGES + ["/search/?q=bread"]:
            s = self.get(u)
            facts[u] = [s.title, s.description]
        s = self.get("/blog/tags/baking/", follow=True)
        facts["/blog/tags/baking/"] = [s.title, s.description]
        self.observe(facts)

    @quirk("태그 · 검색 화면의 body 클래스는 모델 이름이 비어 `template-`로 끝난다")
    def test_a10_body_class_has_model_name(self):
        """body 클래스 `template-<모델이름>`이 붙는다."""
        facts = {}
        for u in PAGES + ["/search/?q=bread", "/no-such-page/"]:
            facts[u] = self.get(u).body_class
        facts["/blog/tags/baking/"] = self.get("/blog/tags/baking/", follow=True).body_class
        self.observe(facts)

    def test_a11_favicon_redirects_only_in_debug(self):
        """/favicon.ico: DEBUG일 때만 static/img/bread-favicon.ico로 리다이렉트한다."""
        with debug_urls():
            r = self.client.get("/favicon.ico")
            on = [r.status_code, r.get("Location")]
        off = [self.client.get("/favicon.ico").status_code]
        self.observe({"debug": on, "not_debug": off})
