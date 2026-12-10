"""keep.md 「C. 외부 연동 API」 7줄. 응답의 항목 이름과 값을 그대로 본다."""
import json

from django.core.files.base import ContentFile

from .support import BakeryCase, clone, model, quirk


class ApiTests(BakeryCase):

    def api(self, path):
        r = self.client.get(path)
        return {"status": r.status_code, "body": json.loads(r.content)}

    def first_id(self, page_type):
        return self.api("/api/v2/pages/?type=%s&limit=1" % page_type)["body"]["items"][0]["id"]

    def test_c1_pages_field_names_and_values(self):
        """/api/v2/pages/: 항목 이름(필드)과 값이 그대로다. meta도 포함한다."""
        self.observe({"first": self.api("/api/v2/pages/?limit=20"),
                      "second": self.api("/api/v2/pages/?limit=20&offset=20")})

    def test_c2_paging_fields_and_query_parameters(self):
        """목록 페이징 필드(total_count, limit, offset)와 ?type=, ?fields=, ?order=, ?search= 쿼리가 동작한다."""
        queries = ["/api/v2/pages/?limit=5&offset=5", "/api/v2/pages/?type=blog.BlogPage&fields=*",
                   "/api/v2/pages/?type=breads.BreadPage&fields=title,slug&limit=3",
                   "/api/v2/pages/?order=title&limit=5", "/api/v2/pages/?order=-first_published_at&limit=3",
                   "/api/v2/pages/?search=bread", "/api/v2/pages/?search=croissant&fields=*",
                   "/api/v2/pages/?limit=200"]
        self.observe({q: self.api(q) for q in queries})

    def test_c3_page_detail_same_shape_for_each_type(self):
        """/api/v2/pages/<id>/ 상세가 같은 모양으로 나온다(빵, 블로그, 매장, 일반 페이지 각각)."""
        facts = {}
        for kind in ("breads.BreadPage", "blog.BlogPage", "locations.LocationPage", "base.StandardPage",
                     "base.HomePage", "base.FormPage", "base.GalleryPage"):
            pk = self.first_id(kind)
            facts[kind] = self.api("/api/v2/pages/%d/" % pk)
        self.observe(facts)

    def test_c4_images_and_documents_respond(self):
        """/api/v2/images/, /api/v2/documents/도 응답한다."""
        facts = {"images": self.api("/api/v2/images/?limit=20"),
                 "images_page2": self.api("/api/v2/images/?limit=20&offset=20"),
                 "documents_empty": self.api("/api/v2/documents/")}
        model("wagtaildocs.Document").objects.create(title="Menu", file=ContentFile(b"fresh bread\n", name="menu.txt"))
        body = self.api("/api/v2/documents/")
        for item in body["body"]["items"]:
            item["id"] = "N"
            item["meta"]["detail_url"] = item["meta"]["detail_url"].rsplit("/", 2)[0] + "/N/"
            item["meta"]["download_url"] = "/documents/N/" + item["meta"]["download_url"].rsplit("/", 1)[1]
        facts["documents_with_one"] = body
        self.observe(facts)

    def test_c5_image_url_and_rendition_path_format(self):
        """⚠ 이미지 URL과 렌디션 경로 형식이 유지된다."""
        facts = {}
        for item in self.api("/api/v2/images/?limit=3")["body"]["items"]:
            facts[item["title"]] = self.api("/api/v2/images/%d/" % item["id"])
        self.observe(facts)

    @quirk("모델에 api_fields가 없어 API는 기본 필드만 낸다(소개문, 본문, 원산지 같은 모델 고유 필드는 안 나온다)")
    def test_c6_only_default_fields_without_api_fields(self):
        """⚠ 모델에 api_fields가 없으므로 API는 기본 필드만 낸다."""
        facts = {}
        for kind in ("breads.BreadPage", "blog.BlogPage", "locations.LocationPage", "base.StandardPage"):
            detail = self.api("/api/v2/pages/%d/" % self.first_id(kind))["body"]
            listing = self.api("/api/v2/pages/?type=%s&fields=*&limit=1" % kind)["body"]["items"][0]
            facts[kind] = {"detail_keys": sorted(detail), "detail_meta_keys": sorted(detail["meta"]),
                           "list_keys": sorted(listing), "list_meta_keys": sorted(listing["meta"])}
        self.observe(facts)

    def test_c7_private_pages_not_in_api(self):
        """비공개 페이지는 API에 나오지 않는다."""
        bread = model("breads.BreadPage").objects.get(slug="anadama-bread")
        secret = clone(bread, "Secret bread", "secret-bread", live=False)  # ➕ 비공개 페이지
        first = self.api("/api/v2/pages/?limit=20")["body"]
        second = self.api("/api/v2/pages/?limit=20&offset=20")["body"]
        self.observe({"total_count": first["meta"]["total_count"],
                      "secret_in_list": any(i["id"] == secret.pk for i in first["items"] + second["items"]),
                      "detail_status": self.api("/api/v2/pages/%d/" % secret.pk)["status"],
                      "search_status_and_count": [self.api("/api/v2/pages/?search=secret")["status"],
                                                  self.api("/api/v2/pages/?search=secret")["body"]["meta"]["total_count"]]})
