"""keep.md 「D. 데이터」 4줄과 「D-2. 화면에 안 보이는 결과」 7줄."""
import hashlib
import json
import re
from datetime import date

from django.core import mail
from django.core.files.storage import default_storage
from django.test import override_settings

from .support import (GOOD_FORM, INSTANTS, BakeryCase, clone, content, frozen, header_links, model)


def search_query_model():
    try:
        from wagtail.search.models import Query
    except ImportError:  # 판이 올라가면 위치가 바뀐다
        from wagtail.contrib.search_promotions.models import Query
    return Query


def _form_data(sub):
    data = sub.form_data
    return json.loads(data) if isinstance(data, str) else data


class DataTests(BakeryCase):

    def test_d1_page_and_image_counts_by_type(self):
        """페이지 수와 이미지 수가 업그레이드 전후 같다. 종류별(빵, 블로그, 매장 등) 개수도 같다."""
        labels = ("wagtailcore.Page", "wagtailimages.Image", "wagtaildocs.Document", "breads.BreadPage",
                  "blog.BlogPage", "locations.LocationPage", "base.StandardPage", "base.HomePage",
                  "base.FormPage", "base.GalleryPage", "breads.BreadsIndexPage", "blog.BlogIndexPage",
                  "locations.LocationsIndexPage", "taggit.Tag", "base.People")
        self.observe({label: model(label).objects.count() for label in labels})

    def test_d2_each_page_title_slug_path_live_and_body(self):
        """각 페이지의 제목, 슬러그, URL 경로, 공개 상태, 본문이 유지된다."""
        Page = model("wagtailcore.Page")
        facts = []
        with frozen(*INSTANTS["wed12:00"]):
            for page in Page.objects.filter(depth__gt=1).order_by("path"):
                row = {"title": page.title, "slug": page.slug, "url_path": page.url_path, "live": page.live}
                if page.live:
                    s = self.get(page.url_path.replace("/home/", "/", 1))
                    text = "\n".join(content(s))
                    row["screen"] = {"status": s.status, "lines": len(content(s)),
                                     "sha1": hashlib.sha1(text.encode()).hexdigest()[:12]}
                facts.append(row)
        self.observe(facts)

    def test_d3_images_collections_tags_people_kept(self):
        """이미지 파일과 컬렉션, 태그, 저자(People)가 유지된다."""
        Image = model("wagtailimages.Image")
        images = [[i.title, i.collection.name, i.file.name] for i in Image.objects.order_by("id")]
        missing = [name for _, _, name in images if not default_storage.exists(name)]
        self.observe({
            "images": images, "files_missing": missing,
            "collections": sorted(model("wagtailcore.Collection").objects.values_list("name", flat=True)),
            "tags": sorted(model("taggit.Tag").objects.values_list("name", flat=True)),
            "people": sorted("%s %s" % (p.first_name, p.last_name) for p in model("base.People").objects.all())})

    def test_d4_all_migrations_apply_on_a_new_database(self):
        """⚠ 마이그레이션이 데이터 손실 없이 끝난다(새 DB 기준: 원본 마이그레이션 16개가 모두 적용되고 대기 중인 것이 없다).

        기존 DB에 적용할 때의 데이터 보존은 이 테스트로 못 지킨다 — DB 복사본으로 따로 확인한다(harness/CONTRACT.md D3).
        원본은 `makemigrations --check`가 이미 `blog`의 새 마이그레이션을 요구한다(0004_alter_blogpagetag_tag) — 그것은 지키지 않는다.
        """
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        pending = [m.app_label + "." + m.name for m, _ in plan]
        ORIGINAL_MIGRATIONS = 16  # base 6 + blog 3 + breads 3 + locations 4
        mine = [k for k in executor.loader.applied_migrations
                if k[0] in ("base", "blog", "breads", "locations")]
        self.observe({"pending": pending, "applied_of_the_four_apps_up_to_original_count": min(len(mine), ORIGINAL_MIGRATIONS)})

    # ---- D-2 ----
    def test_d2_1_contact_submission_saved_with_five_fields(self):
        """문의 제출 → DB 저장: 제출하면 행이 1개 늘고 필드 5개가 들어간다. 기존 1건이 그대로 남는다."""
        Submission = model("wagtailforms.FormSubmission")
        existing = [_form_data(s) for s in Submission.objects.order_by("id")]
        self.post("/contact-us/", GOOD_FORM)
        rows = [_form_data(s) for s in Submission.objects.order_by("id")]
        self.observe({"existing": existing, "after_count": len(rows), "new": rows[-1], "new_field_count": len(rows[-1])})

    def test_d2_2_contact_mail_addresses_and_subject(self):
        """문의 메일: 받는이 us@example.com, 보내는이 you@example.com, 제목 `Contact message from Wagtail Demo site`."""
        self.post("/contact-us/", GOOD_FORM)
        self.observe([{"to": m.to, "from": m.from_email, "subject": m.subject, "body": m.body}
                      for m in mail.outbox])

    def test_d2_3_search_queries_recorded_with_hits(self):
        """검색어 기록: 검색할 때마다 조회수가 쌓인다(기준 DB에 chocolate, london, circus, potato 4건)."""
        Query = search_query_model()

        def rows():
            return sorted([q.query_string, q.hits] for q in Query.objects.all())
        facts = {"loaded": rows()}
        self.get("/search/?q=croissant")
        facts["after_croissant"] = rows()
        self.get("/search/?q=croissant")
        self.get("/search/?q=potato")
        facts["after_croissant_again_and_potato"] = rows()
        self.get("/search/?q=")
        facts["after_empty_query"] = rows()
        self.observe(facts)

    def test_d2_4_only_live_pages_are_shown(self):
        """공개된 것만 노출: 블로그, 빵, 매장, 검색에 비공개 페이지가 안 나온다(예제 DB에는 비공개가 0건이라 더한다)."""
        post = model("blog.BlogPage").objects.get(slug="sliced-bread")
        bread = model("breads.BreadPage").objects.get(slug="anadama-bread")
        place = model("locations.LocationPage").objects.get(slug="akranes")
        clone(post, "Secret bread post", "secret-post", live=False, date_published=date(2030, 5, 1))
        clone(bread, "Secret bread loaf", "secret-loaf", live=False, first_published_at=None)
        clone(place, "Secret bread place", "secret-place", live=False)
        sitemap = self.client.get("/sitemap.xml").content.decode()
        self.observe({
            "blog": [l[0][:40] for l in self.get("/blog/").links_under("/blog/")],
            "breads": [l[1] for l in self.get("/breads/").links_under("/breads/")],
            "locations": [l[1] for l in self.get("/locations/").links_under("/locations/")],
            "search_secret": content(self.get("/search/?q=secret")),
            "search_bread": content(self.get("/search/?q=bread")),
            "sitemap_mentions_secret": "secret" in sitemap.lower()})

    def test_d2_5_published_version_shown_when_unpublished_draft_exists(self):
        """미반영 수정본: 공개 상태인데 미반영 수정본이 있는 글은 화면에 공개본이 나온다."""
        Page = model("wagtailcore.Page")
        facts = {"has_unpublished_changes": sorted(Page.objects.filter(has_unpublished_changes=True)
                                                  .values_list("title", flat=True))}
        post = model("blog.BlogPage").objects.get(slug="wild-yeast")
        before = content(self.get("/blog/wild-yeast/"))
        post.title = "DRAFT TITLE NOT PUBLISHED"
        post.save_revision()  # ➕ 새 미반영 수정본(공개하지 않는다)
        after = content(self.get("/blog/wild-yeast/"))
        facts["public_screen_unchanged"] = before == after
        facts["draft_title_visible"] = any("DRAFT TITLE" in x for x in after)
        facts["screen"] = after
        self.observe(facts)

    def test_d2_6_site_record_and_menu_on_other_host(self):
        """사이트 레코드: 사이트 1개(127.0.0.1:8000, 루트 페이지 60, 기본 사이트). 다른 호스트로 접속해도 메뉴가 나온다."""
        Site = model("wagtailcore.Site")
        sites = [[s.hostname, s.port, s.root_page_id, s.is_default_site] for s in Site.objects.all()]
        with override_settings(ALLOWED_HOSTS=["*"]):
            other = self.get("/", HTTP_HOST="127.0.0.1:8040")
            unknown = self.get("/", HTTP_HOST="elsewhere.example:9000")
        self.observe({"sites": sites, "menu_on_8040": header_links(other), "menu_unknown_host": header_links(unknown)})

    def test_d2_7_image_renditions_per_screen(self):
        """이미지 렌디션: 화면마다 정해진 크기로 잘려 나온다(fill-1920x600, fill-180x140-c100, width-500 등)."""
        facts = {}
        for url in ("/", "/about/", "/blog/", "/blog/bread-circuses/", "/breads/", "/breads/bagel/", "/locations/",
                    "/gallery/"):
            s = self.get(url)
            facts[url] = {"sizes": s.imgs,
                          "files": sorted({re.sub(r"^.*/", "", a[1]) for a in s.assets if a[0] == "img"})}
        self.observe(facts)
