"""keep.md 「B-2. 세부 표시」 24줄."""
from datetime import date, datetime, timezone

from .support import (GOOD_FORM, INSTANTS, BakeryCase, blog_posts, blog_tags, body_links, clone,
                      content, frozen, model, quirk)


def _day(n):
    return datetime(2030, 1, n, tzinfo=timezone.utc)


def _location_hrefs(case):
    return [l[1] for l in case.get("/locations/").links_under("/locations/") if l[1] != "/locations/"]


def _pager(screen):
    return [x for x in screen.lines if x in ("previous", "next") or "(current)" in x
            or x.isdigit()]


def _more_breads(n):
    anadama = model("breads.BreadPage").objects.get(slug="anadama-bread")
    for i in range(1, n + 1):
        clone(anadama, "Extra bread %d" % i, "extra-bread-%d" % i, first_published_at=_day(i))


class HomeDetailTests(BakeryCase):

    def test_b2_01_cta_is_link_only_when_link_exists(self):
        """홈: 히어로 아래 CTA가 hero_cta_link가 있으면 링크로, 없으면 글자로만 나온다."""
        Home = model("base.HomePage")
        facts = {}
        s = self.get("/")
        facts["with_link"] = {"lines": content(s)[:5], "links": [l for l in body_links(s) if l[1] == "/about/"]}
        Home.objects.update(hero_cta_link=None)
        s = self.get("/")
        facts["without_link"] = {"lines": content(s)[:5], "links": [l for l in body_links(s) if l[1] == "/about/"]}
        self.observe(facts)

    def test_b2_02_promo_area_needs_at_least_one_of_three(self):
        """홈: 프로모션 영역(이미지, 제목, 본문)은 셋 중 하나라도 있을 때만 나온다."""
        Home = model("base.HomePage")
        orig = Home.objects.values("promo_image", "promo_title", "promo_text").get()
        variants = {
            "all_three": {},
            "title_only": {"promo_image": None, "promo_text": ""},
            "text_only": {"promo_image": None, "promo_title": ""},
            "image_only": {"promo_title": "", "promo_text": ""},
            "none": {"promo_image": None, "promo_title": "", "promo_text": ""},
        }
        facts = {}
        for name, change in variants.items():
            Home.objects.update(promo_image=orig["promo_image"], promo_title=orig["promo_title"],
                                promo_text=orig["promo_text"])
            Home.objects.update(**change)
            s = self.get("/")
            facts[name] = {"lines": content(s), "imgs": s.imgs}
        self.observe(facts)

    def test_b2_03_featured_sections_show_up_to_four_three_six(self):
        """홈: 추천 섹션의 최대 개수는 1번 4개, 2번 3개(소개 15단어로 자름), 3번 6개다."""
        facts = {"as_loaded": content(self.get("/"))}
        # ➕ 블로그를 7개로 늘려 「6개」 상한을 본다(원본 예제 데이터는 정확히 6개)
        post = model("blog.BlogPage").objects.get(slug="sliced-bread")
        clone(post, "Seventh post", "seventh-post", date_published=date(2030, 3, 1))
        facts["blog_seven"] = content(self.get("/"))
        self.observe(facts)


class HeaderDetailTests(BakeryCase):

    def test_b2_04_standard_page_header_small_image_and_title(self):
        """상단 머리말: 일반 페이지는 작은 이미지(width-500) + 제목을 쓴다."""
        s = self.get("/about/")
        self.observe({"imgs": s.imgs, "top": content(s)[:4]})

    def test_b2_05_hero_when_image_else_title_and_subtitle(self):
        """상단 머리말: 블로그 글, 갤러리, 문의 페이지는 이미지가 있으면 히어로, 없으면 제목만, 부제가 같이 나온다."""
        screens = {"post": "/blog/wild-yeast/", "gallery": "/gallery/", "contact": "/contact-us/"}
        facts = {"with_image": {}, "without_image": {}}
        for name, url in screens.items():
            s = self.get(url)
            facts["with_image"][name] = {"imgs": s.imgs, "top": content(s)[:5]}
        for label in ("blog.BlogPage", "base.GalleryPage", "base.FormPage"):
            model(label).objects.update(image=None)
        for name, url in screens.items():
            s = self.get(url)
            facts["without_image"][name] = {"imgs": s.imgs, "top": content(s)[:5]}
        self.observe(facts)


class BlogDetailTests(BakeryCase):

    def test_b2_06_tag_list_is_distinct_and_sorted(self):
        """블로그: 목록 맨 위에 태그 목록(글에 달린 태그의 중복 없는 정렬 목록)이 나온다."""
        self.observe(blog_tags(self.get("/blog/")))

    def test_b2_07_tag_screen_heading(self):
        """블로그: 태그 화면 상단에 `Viewing all blog posts by <태그>`가 나온다."""
        facts = {}
        for text, href in blog_tags(self.get("/blog/"))[:3]:
            facts[text] = content(self.get(href, follow=True))[:2]
        self.observe(facts)

    def test_b2_08_empty_blog_shows_oh_snap(self):
        """블로그: 글이 하나도 없으면 안내 문구 `Oh, snap…`이 나온다."""
        index = model("blog.BlogIndexPage").objects.get()
        clone(index, "Empty blog", "empty-blog")
        s = self.get("/empty-blog/")
        self.observe({"status": s.status, "lines": content(s)})

    def test_b2_09_blog_card_image_title_intro_date_author(self):
        """블로그: 목록 카드에 이미지(fill-850x450), 제목, 소개(15단어로 자름), 날짜 + 저자가 나온다."""
        s = self.get("/blog/")
        self.observe({"imgs": s.imgs, "cards": [p[0] for p in blog_posts(s)]})

    def test_b2_10_blog_post_avatar_and_tagged_with(self):
        """블로그: 글 상세에 저자 아바타(fill-50x50)와 `Tagged with:` 태그 링크가 나온다."""
        facts = {}
        for href in ("/blog/wild-yeast/", "/blog/bread-circuses/", "/blog/joy-baking-soda/"):
            s = self.get(href)
            facts[href] = {"imgs": s.imgs, "tagged_with": s.after("Tagged with:"),
                           "tag_links": s.links_under("/blog/tags/")}
        self.observe(facts)


class BreadDetailTests(BakeryCase):

    def test_b2_11_bread_card_image_title_origin_type(self):
        """빵: 목록 카드에 이미지(fill-180x180), 제목, 원산지(Origin), 종류(Type)가 나온다."""
        s = self.get("/breads/")
        self.observe({"imgs": s.imgs, "cards": [l[0] for l in body_links(s) if l[1].startswith("/breads/")]})

    @quirk("페이지 번호는 페이지 수가 아니라 빵 항목 수가 2개 이상이면 항상 나온다(한 페이지뿐이어도)")
    def test_b2_12_page_numbers_shown_whenever_two_or_more_breads(self):
        """⚠ 페이지 번호는 빵이 2개 이상이면 항상 나온다."""
        Bread = model("breads.BreadPage")
        facts = {"eleven": _pager(self.get("/breads/"))}
        Bread.objects.exclude(slug__in=["anadama-bread", "anpan"]).update(live=False)
        facts["two"] = _pager(self.get("/breads/"))
        Bread.objects.exclude(slug="anadama-bread").update(live=False)
        facts["one"] = _pager(self.get("/breads/"))
        self.observe(facts)

    @quirk("페이지 번호 링크 주소가 `?page=&page=N`처럼 page가 두 번 들어간다")
    def test_b2_13_page_number_link_address(self):
        """⚠ 페이지 번호 링크 주소가 `?page=&page=N`처럼 중복된다."""
        _more_breads(2)
        facts = {}
        for url in ("/breads/", "/breads/?page=2"):
            s = self.get(url)
            facts[url] = [l for l in s.links if "page=" in l[1]]
        self.observe(facts)

    def test_b2_14_bread_detail_ingredients_image_hidden_when_empty(self):
        """빵: 상세에 재료 목록과 이미지(width-500)가 나온다. 원산지와 종류가 없으면 그 칸이 숨는다."""
        Bread = model("breads.BreadPage")
        facts = {"slugs_with_ingredients_as_loaded": [b.slug for b in Bread.objects.all() if b.ingredients.exists()]}
        s = self.get("/breads/bagel/")
        facts["bagel_without_ingredients"] = {"lines": content(s), "imgs": s.imgs}
        # ➕ 예제 데이터에는 재료가 붙은 빵이 없어서 재료 3개를 붙인다
        bagel = Bread.objects.get(slug="bagel")
        bagel.ingredients = list(model("breads.BreadIngredient").objects.order_by("name")[:3])
        bagel.save()
        s = self.get("/breads/bagel/")
        facts["bagel_with_three_ingredients"] = {"lines": content(s), "imgs": s.imgs}
        Bread.objects.filter(slug="bagel").update(origin=None, bread_type=None)
        s = self.get("/breads/bagel/")
        facts["bagel_without_origin_and_type"] = {"lines": content(s), "imgs": s.imgs}
        self.observe(facts)


class LocationDetailTests(BakeryCase):

    def test_b2_15_location_card_map_link_and_address(self):
        """매장: 목록 카드마다 지도 링크(Map)가 `https://google.com/maps/?q=<좌표>`로 가고, 주소도 나온다."""
        s = self.get("/locations/")
        self.observe({"lines": content(s), "map_links": [l for l in s.links if l[0] == "Map"]})

    def test_b2_16_opening_hours_by_weekday_closed_or_range(self):
        """매장: 상세의 영업시간은 요일별로 나오고, 쉬는 날은 `Closed`, 아니면 시작-끝 시각이 나온다."""
        facts = {}
        for href in _location_hrefs(self):
            facts[href] = [x for x in self.get(href).lines if "MON:" in x]
        self.observe(facts)

    def test_b2_17_location_detail_address_map_and_body(self):
        """매장: 상세에 주소(address), 지도 영역, 본문이 나온다."""
        facts = {}
        with frozen(*INSTANTS["wed12:00"]):
            for href in _location_hrefs(self)[:2]:
                s = self.get(href)
                facts[href] = {"lines": content(s), "map_script": any("google.maps.Map" in x for x in s.scripts)}
        self.observe(facts)

    def test_b2_18_map_script_has_lat_long_and_api_key(self):
        """매장: 지도 스크립트가 lat, long, google_map_api_key로 만들어진다(외부 서비스라 태그 존재만 확인)."""
        facts = {}
        Location = model("locations.LocationPage")
        for page in Location.objects.order_by("slug")[:3]:
            lat, long_ = [x.strip() for x in page.lat_long.split(",")]
            s = self.get("/locations/%s/" % page.slug)
            script = next((x for x in s.scripts if "google.maps.Map" in x), "")
            facts[page.slug] = {"lat_long": page.lat_long, "script_has_lat": lat in script,
                                "script_has_long": long_ in script,
                                "map_api_script": [x for x in s.script_srcs if "maps.googleapis.com" in x]}
        self.observe(facts)


class SearchDetailTests(BakeryCase):

    def test_b2_19_search_result_prefix_and_description(self):
        """검색: 결과 줄 접두어가 종류별로 다르다(`Blog post:` · `Location:` · 그 외는 `Bread`). 소개문이 있으면 같이 나온다."""
        post = model("blog.BlogPage").objects.get(slug="sliced-bread")
        # ➕ 소개문(search_description)이 있는 글을 더한다
        clone(post, "Described bread post", "described-bread-post", date_published=date(2030, 4, 1),
              search_description="A described bread post for search.")
        facts = {}
        for q in ("bread", "croissant"):
            facts[q] = content(self.get("/search/?q=" + q))
        self.observe(facts)

    def test_b2_20_three_search_messages(self):
        """검색: 문구 세 가지 — `You searched for “…”` / `No results found` / `You didn’t search for anything!`."""
        facts = {}
        for label, url in {"found": "/search/?q=bread", "none": "/search/?q=zzzzqq", "empty": "/search/?q=",
                           "no_query": "/search/"}.items():
            facts[label] = content(self.get(url))[:3]
        self.observe(facts)

    def test_b2_21_bad_page_goes_first_too_large_goes_last(self):
        """검색: 잘못된 page 값은 1페이지로, 범위를 넘는 값은 마지막 페이지로 처리한다."""
        post = model("blog.BlogPage").objects.get(slug="sliced-bread")
        for i in range(1, 7):  # ➕ 결과를 12개로 만들어 2페이지가 생기게 한다
            clone(post, "Bread extra post %d" % i, "bread-extra-post-%d" % i, date_published=date(2030, 2, i))
        facts = {}
        for page in ("abc", "0", "1", "2", "3", "99", "-1"):
            facts["page=" + page] = content(self.get("/search/?q=bread&page=" + page))
        self.observe(facts)


class ContactDetailTests(BakeryCase):

    def test_b2_22_five_fields_in_order_with_required_marks(self):
        """문의 폼: 필드 5개가 Subject, Your Name, Your Email, Purpose(Comment, Question, Feedback), Body 순서로 나오고 필수에 `*`가 붙는다."""
        self.observe(content(self.get("/contact-us/")))

    @quirk("오류 표시는 제목(subject) 필드 것만 나온다. 다른 필드 오류는 화면에 안 보인다")
    def test_b2_23_only_subject_error_is_shown(self):
        """⚠ 오류 표시는 제목(subject) 필드 것만 나온다."""
        facts = {}
        cases = {"empty": {}, "no_subject": {k: v for k, v in GOOD_FORM.items() if k != "subject"},
                 "no_name": {k: v for k, v in GOOD_FORM.items() if k != "your_name"},
                 "no_email": {k: v for k, v in GOOD_FORM.items() if k != "your_email"},
                 "no_body": {k: v for k, v in GOOD_FORM.items() if k != "body"},
                 "bad_email": dict(GOOD_FORM, your_email="x")}
        for name, data in cases.items():
            s = self.post("/contact-us/", data)
            facts[name] = {"status": s.status,
                           "errors": [x for x in content(s) if "required" in x or "valid" in x.lower()],
                           "thanks": "Thanks!" in s.lines}
        self.observe(facts)

    def test_b2_24_post_same_url_then_thank_you(self):
        """문의 폼: 같은 URL로 POST하고, 성공하면 감사 화면이 뜬다."""
        s = self.post("/contact-us/", GOOD_FORM)
        self.observe({"status": s.status, "chain": s.chain, "lines": content(s)})
