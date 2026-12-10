"""keep.md 「B. 페이지별」 17줄."""
import json
import re
from datetime import date, datetime, timezone

from django.core import mail
from django.core.files.base import ContentFile

from .support import (GOOD_FORM, INSTANTS, BakeryCase, blog_posts, blog_tags, body_links, clone,
                      content, frozen, model)


def _day(n):
    return datetime(2030, 1, n, tzinfo=timezone.utc)


def _location_hrefs(case):
    return [l[1] for l in case.get("/locations/").links_under("/locations/") if l[1] != "/locations/"]


def _bread_hrefs(case):
    return [l[1] for l in case.get("/breads/").links_under("/breads/") if l[1] != "/breads/"]


def _list_screen(case, url):
    s = case.get(url)
    return {"lines": content(s), "links": body_links(s)}


class PageTests(BakeryCase):

    def test_b01_home(self):
        """홈(/): 히어로 이미지와 소개 문구, 하위 섹션의 추천 항목이 나온다."""
        s = self.get("/")
        self.observe({"lines": content(s), "imgs": s.imgs, "links": body_links(s)})

    def test_b02_standard_page_blocks(self):
        """일반 페이지(소개): 본문 블록(제목, 문단, 인용, 이미지)이 모두 렌더링된다. 임베드는 바깥 호출이라 뺐다."""
        s = self.get("/about/")
        facts = {"original": {"lines": content(s), "imgs": s.imgs, "links": body_links(s)}}
        # ➕ 제목 · 문단 · 인용 · 이미지를 한 본문에 넣는다(원본 예제 본문에는 이미지 · 인용 블록이 없다)
        page = model("base.StandardPage").objects.get(slug="about")
        image = model("wagtailimages.Image").objects.order_by("id").first()
        page.body = json.dumps([
            {"type": "heading_block", "value": {"heading_text": "Block heading", "size": "h3"}},
            {"type": "paragraph_block", "value": "<p>Block <b>paragraph</b> text.</p>"},
            {"type": "block_quote", "value": {"text": "Block quote text", "attribute_name": "Quote Author"}},
            {"type": "image_block", "value": {"image": image.pk, "caption": "Block caption",
                                              "attribution": "Block attribution"}},
        ])
        page.save()
        s = self.get("/about/")
        facts["blocks"] = {"lines": content(s), "imgs": s.imgs}
        self.observe(facts)

    def test_b03_gallery_shows_collection_images(self):
        """갤러리: 선택한 컬렉션의 이미지가 모두 나온다."""
        s = self.get("/gallery/")
        self.observe({"lines": content(s), "image_count": len(s.imgs)})

    def test_b04_blog_list_newest_first(self):
        """블로그 목록: 글이 최신 먼저로 나오고, 저자와 태그가 보인다."""
        s = self.get("/blog/")
        self.observe({"lines": content(s), "posts": blog_posts(s), "tags": blog_tags(s)})

    def test_b05_blog_tag_keeps_only_that_tag(self):
        """블로그 태그: 태그를 누르면 그 태그의 글만 남는다."""
        facts = {}
        for text, href in blog_tags(self.get("/blog/")):
            s = self.get(href, follow=True)
            facts[text] = {"chain": s.chain, "lines": content(s)}
        self.observe(facts)

    def test_b06_unknown_tag_redirects_with_message(self):
        """존재하지 않는 태그는 목록으로 리다이렉트되고 안내 메시지가 뜬다."""
        s = self.get("/blog/tags/no-such-tag/", follow=True)
        self.observe({"chain": s.chain, "status": s.status, "lines": content(s)})

    def test_b07_blog_post_detail(self):
        """블로그 글: 본문, 저자, 태그, 날짜, 이미지가 나온다."""
        facts = {}
        for href in ("/blog/wild-yeast/", "/blog/bread-circuses/"):
            s = self.get(href)
            facts[href] = {"lines": content(s), "imgs": s.imgs, "tags": s.links_under("/blog/tags/")}
        self.observe(facts)

    def test_b08_bread_list_newest_published_first_twelve_per_page(self):
        """빵 목록: 최근 게시 순서이고, 12개씩 페이지가 나뉜다. 이전, 다음, 번호 링크가 있다."""
        facts = {"eleven_breads": _list_screen(self, "/breads/")}
        # ➕ 12개씩 나뉨을 보려고 빵을 13개로 늘린다
        anadama = model("breads.BreadPage").objects.get(slug="anadama-bread")
        for i in (1, 2):
            clone(anadama, "Extra bread %d" % i, "extra-bread-%d" % i, first_published_at=_day(i))
        facts["thirteen_page1"] = _list_screen(self, "/breads/")
        facts["thirteen_page2"] = _list_screen(self, "/breads/?page=2")
        self.observe(facts)

    def test_b09_bread_detail_origin_type_ingredients(self):
        """빵 상세: 원산지(Country)와 종류(BreadType), 재료가 보인다."""
        self.observe({href: content(self.get(href)) for href in _bread_hrefs(self)})

    def test_b10_location_list_in_title_order(self):
        """매장 목록: 이름(title) 순서로 나온다."""
        self.observe(_list_screen(self, "/locations/"))

    def test_b11_location_detail(self):
        """매장 상세: 주소, 지도 좌표, 요일별 영업시간, 영업 상태 문구가 보인다(시각 고정)."""
        facts = {}
        with frozen(*INSTANTS["wed12:00"]):
            for href in _location_hrefs(self):
                s = self.get(href)
                facts[href] = {"lines": content(s), "links": body_links(s)}
        self.observe(facts)

    def test_b12_open_status_depends_on_time_and_weekday(self):
        """⚠ 영업 상태는 현재 시각과 요일에 따라 달라진다(시각을 바꿔 가며 본다)."""
        facts = {}
        for label, moment in INSTANTS.items():
            with frozen(*moment):
                facts[label] = {href: [x for x in self.get(href).lines if "currently" in x]
                                for href in _location_hrefs(self)}
        self.observe(facts)

    def test_b13_search_only_posts_breads_locations_ten_per_page(self):
        """검색: 맞는 글 · 빵 · 매장만(이 셋만 대상), 빈 질의는 결과가 없다, 10개씩 페이지가 나뉜다."""
        facts = {}
        for q in ("bread", "croissant", "", "wagtail"):  # wagtail은 소개(일반 페이지)에만 있다 → 나오지 않아야 한다
            s = self.get("/search/?q=" + q)
            facts["q=" + q] = {"lines": content(s), "links": body_links(s)}
        # ➕ 결과를 10개 넘게 만든다: 제목에 bread가 든 글 6개를 더하면 12개
        post = model("blog.BlogPage").objects.get(slug="sliced-bread")
        for i in range(1, 7):
            clone(post, "Bread extra post %d" % i, "bread-extra-post-%d" % i, date_published=date(2030, 2, i))
        for page in ("1", "2"):
            s = self.get("/search/?q=bread&page=" + page)
            facts["twelve page " + page] = {"lines": content(s), "links": body_links(s)}
        self.observe(facts)

    def test_b14_contact_form_fields_thanks_and_required_error(self):
        """문의 폼: 필드가 나오고, 보내면 감사 화면이 뜬다. 필수 필드를 비우면 오류가 나온다."""
        form = self.get("/contact-us/")
        thanks = self.post("/contact-us/", GOOD_FORM)
        empty = self.post("/contact-us/", {})
        self.observe({"form": content(form), "thanks": content(thanks), "empty": content(empty)})

    def test_b15_contact_submission_is_stored_and_mailed(self):
        """⚠ 문의 제출 데이터가 저장되고(Wagtail 폼 제출) 메일이 나간다."""
        Submission = model("wagtailforms.FormSubmission")
        before = Submission.objects.count()
        self.post("/contact-us/", GOOD_FORM)
        sub = Submission.objects.latest("submit_time")
        data = sub.form_data
        data = json.loads(data) if isinstance(data, str) else data
        self.observe({
            "count_before": before, "count_after": Submission.objects.count(), "stored": data,
            "mail": [{"to": m.to, "from": m.from_email, "subject": m.subject, "body": m.body}
                     for m in mail.outbox]})

    def test_b16_sitemap_lists_public_page_urls(self):
        """/sitemap.xml이 응답하고 공개 페이지 URL이 담긴다."""
        r = self.client.get("/sitemap.xml")
        text = r.content.decode()
        locs = [re.sub(r"^https?://[^/]+", "", u) for u in re.findall(r"<loc>(.*?)</loc>", text)]
        self.observe({"status": r.status_code, "type": r.get("Content-Type").split(";")[0],
                      "count": len(locs), "locs": locs})

    def test_b17_document_download_link_works(self):
        """/documents/… 문서 다운로드 링크가 동작한다(예제 데이터에는 문서가 0건이라 하나 더한다)."""
        doc = model("wagtaildocs.Document").objects.create(
            title="Menu", file=ContentFile(b"fresh bread\n", name="menu.txt"))
        r = self.client.get(doc.url)
        body = b"".join(r.streaming_content) if r.streaming else r.content
        self.observe({"url": re.sub(r"/\d+/", "/N/", doc.url), "status": r.status_code, "body": body.decode()})
