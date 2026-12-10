"""keep.md 「요청 원문」 8줄 — 요청서(notes/request.md)의 유지할 기능을 끝에서 끝까지 본다."""
import json

from .support import (GOOD_FORM, INSTANTS, BakeryCase, blog_posts, blog_tags, body_links, content,
                      frozen, header_links, model)


class RequestTests(BakeryCase):

    def test_r1_menu_reaches_every_screen(self):
        """메뉴: 홈과 위 메뉴로 모든 화면에 간다."""
        menu = header_links(self.get("/"))
        reach = {}
        for _, href in menu:
            s = self.get(href)
            reach[href] = [s.status, s.title]
        self.observe({"menu": menu, "reach": reach})

    def test_r2_blog_order_and_tag_filter(self):
        """블로그: 글 목록의 순서가 그대로이고, 태그를 누르면 그 태그의 글만 남는다."""
        index = self.get("/blog/")
        by_tag = {}
        for text, href in blog_tags(index):
            by_tag[text] = [p[1] for p in blog_posts(self.get(href, follow=True))]
        self.observe({"order": [p[1] for p in blog_posts(index)], "by_tag": by_tag})

    def test_r3_bread_origin_and_type(self):
        """빵: 빵마다 원산지와 종류가 보인다."""
        facts = {}
        for _, href in self.get("/breads/").links_under("/breads/"):
            if href == "/breads/":
                continue
            s = self.get(href)
            facts[href] = [s.after("Origin", 1), s.after("Type", 1)]
        self.observe(facts)

    def test_r4_location_hours_and_status(self):
        """매장: 영업시간과 영업 상태 문구가 보인다(시각 고정)."""
        facts = {}
        with frozen(*INSTANTS["sat12:30"]):
            for _, href in self.get("/locations/").links_under("/locations/"):
                if href == "/locations/":
                    continue
                lines = self.get(href).lines
                facts[href] = {"hours": [x for x in lines if x.startswith("MON:")],
                               "status": [x for x in lines if "currently" in x]}
        self.observe(facts)

    def test_r5_search_finds_posts_breads_locations(self):
        """검색: 검색하면 맞는 글 · 빵 · 매장이 나온다."""
        facts = {}
        for q in ("bread", "croissant"):
            s = self.get("/search/?q=" + q)
            facts[q] = {"lines": content(s), "links": body_links(s)}
        self.observe(facts)

    def test_r6_contact_shows_thank_you(self):
        """문의: 문의를 보내면 감사 화면이 뜬다."""
        s = self.post("/contact-us/", GOOD_FORM)
        self.observe({"status": s.status, "lines": content(s)})

    def test_r7_api_pages_items_and_values(self):
        """외부 연동 API: /api/v2/pages/ 응답의 항목 이름과 값이 그대로다."""
        r = self.client.get("/api/v2/pages/?limit=20")
        self.observe({"status": r.status_code, "body": json.loads(r.content)})

    def test_r8_pages_and_images_kept(self):
        """데이터: DB의 페이지와 이미지가 그대로다."""
        self.observe({label: model(label).objects.count() for label in (
            "wagtailcore.Page", "wagtailimages.Image", "breads.BreadPage", "blog.BlogPage",
            "locations.LocationPage", "base.StandardPage")})
