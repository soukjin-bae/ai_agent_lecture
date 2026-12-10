"""기능 중심 테스트의 공통 도구.

지키는 것은 「옳은 동작」이 아니라 「지금 동작」(2022 원본이 낸 출력)이다.
기대값(tests/expected/*.json)은 원본(태그 legacy-start + .venv)에서 같은 테스트를
기록 모드로 돌려 꺼낸 것이다. 확인은 유저가 보는 글 · 순서 · 링크로만 한다.

기록 모드(원본에서 기대값을 꺼낼 때만): 환경 변수 BAKERY_RECORD_DIR=<빈 폴더>
"""
import contextlib
import io
import json
import os
import re
import shutil
import tempfile
from datetime import datetime
from html.parser import HTMLParser
from unittest import mock

from django.core.management import call_command
from django.test import TestCase, override_settings

EXPECTED_DIR = os.path.join(os.path.dirname(__file__), "expected")
RECORD_DIR = os.environ.get("BAKERY_RECORD_DIR")

_BLOCK = {
    "address", "article", "aside", "blockquote", "br", "dd", "div", "dl", "dt",
    "fieldset", "figcaption", "figure", "footer", "form", "h1", "h2", "h3", "h4",
    "h5", "h6", "header", "hr", "li", "main", "nav", "ol", "p", "pre", "section",
    "table", "tr", "ul", "option", "label", "button", "select", "textarea", "td", "th",
}
_SKIP = {"script", "style", "noscript", "template"}
_VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta",
         "param", "source", "track", "wbr"}


def _clean(text):
    return " ".join(text.split())


class _Reader(HTMLParser):
    def __init__(self):
        super().__init__()
        self.title = ""
        self.description = None
        self.body_class = None
        self.lines = []
        self.links = []
        self.imgs = []
        self.scripts = []
        self.script_srcs = []
        self.assets = []
        self.active = []
        self._stack = []
        self._cur = []
        self._skip = 0
        self._in_head = False
        self._in_title = False
        self._a = None
        self._script = None

    def _flush(self):
        text = _clean("".join(self._cur))
        self._cur = []
        if text:
            self.lines.append(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "head":
            self._in_head = True
        elif tag == "title" and self._in_head:
            self._in_title = True
        elif tag == "meta" and (a.get("name") or "").lower() == "description":
            self.description = a.get("content")
        elif tag == "body":
            self._in_head = False
            self.body_class = a.get("class")
        elif tag == "script":
            self._script = []
        if tag == "link" and a.get("href") and (
                "stylesheet" in (a.get("rel") or "") or "icon" in (a.get("rel") or "")):
            self.assets.append(["link", a["href"]])
        if tag == "script" and a.get("src"):
            self.script_srcs.append(a["src"])
            self.assets.append(["script", a["src"]])
        if tag not in _VOID:
            self._stack.append((tag, set((a.get("class") or "").split())))
        if tag in _SKIP:
            self._skip += 1
            return
        if self._in_head or self._skip:
            return
        if tag in _BLOCK:
            self._flush()
        if tag == "a" and a.get("href") is not None:
            is_active = any("active" in cls for _, cls in self._stack)
            self._a = {"href": a["href"], "text": [], "active": is_active}
        elif tag == "img":
            self.imgs.append([a.get("width"), a.get("height")])
            if a.get("src"):
                self.assets.append(["img", a["src"]])

    def handle_endtag(self, tag):
        for i in range(len(self._stack) - 1, -1, -1):
            if self._stack[i][0] == tag:
                del self._stack[i:]
                break
        if tag == "head":
            self._in_head = False
        elif tag == "title":
            self._in_title = False
        if tag in _SKIP:
            self._skip = max(0, self._skip - 1)
            if tag == "script" and self._script is not None:
                self.scripts.append("".join(self._script))
                self._script = None
            return
        if self._in_head or self._skip:
            return
        if tag == "a" and self._a is not None:
            text = _clean("".join(self._a["text"]))
            self.links.append([text, self._a["href"]])
            if self._a["active"]:
                self.active.append(text)
            self._a = None
        if tag in _BLOCK:
            self._flush()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._script is not None:
            self._script.append(data)
        if self._in_head or self._skip:
            return
        self._cur.append(data)
        if self._a is not None:
            self._a["text"].append(data)

    def close(self):
        super().close()
        self._flush()


def _local(url):
    """테스트 서버 주소(http://testserver)만 떼어 경로로 만든다. 바깥 사이트 주소는 그대로 둔다."""
    return re.sub(r"^https?://testserver", "", url or "")


class Screen:
    """응답을 유저가 보는 것(글 · 순서 · 링크)으로 읽는다."""

    def __init__(self, response):
        self.status = response.status_code
        self.chain = [[_local(u), c] for u, c in getattr(response, "redirect_chain", [])]
        self.location = _local(response["Location"]) if response.has_header("Location") else None
        self.content_type = response.get("Content-Type", "").split(";")[0]
        self.text = response.content.decode("utf-8", "replace")
        self.title = self.description = self.body_class = None
        self.lines, self.links, self.imgs, self.scripts = [], [], [], []
        self.script_srcs, self.assets, self.active = [], [], []
        if "html" in self.content_type:
            r = _Reader()
            r.feed(self.text)
            r.close()
            self.title = _clean(r.title)
            self.description = r.description
            self.body_class = r.body_class
            self.lines = r.lines
            self.links = [[t, _local(h)] for t, h in r.links]
            self.imgs = r.imgs
            self.scripts = r.scripts
            self.script_srcs = [_local(x) for x in r.script_srcs]
            self.assets = [[k, _local(v)] for k, v in r.assets]
            self.active = r.active

    def links_under(self, prefix):
        """prefix로 시작하는 링크를 나타난 순서대로, 같은 링크는 처음 것만."""
        seen, out = set(), []
        for text, href in self.links:
            if href.startswith(prefix) and href not in seen:
                seen.add(href)
                out.append([text, href])
        return out

    def after(self, marker, count=None):
        """marker인 줄 뒤의 줄들."""
        if marker not in self.lines:
            return None
        rest = self.lines[self.lines.index(marker) + 1:]
        return rest if count is None else rest[:count]

    def containing(self, needle):
        return [line for line in self.lines if needle in line]


def frozen(year, month, day, hour, minute):
    """영업 상태가 보는 「지금」을 고정한다(원본은 naive datetime.now()와 %a를 쓴다)."""
    fake = datetime(year, month, day, hour, minute)

    class FakeDateTime(datetime):
        @classmethod
        def now(cls, tz=None):
            return fake if tz is None else fake.replace(tzinfo=tz)

    return mock.patch("bakerydemo.locations.models.datetime", FakeDateTime)


# 시각 5곳 + 원본 스냅샷을 찍은 때(2026-12-10 목 16:49)
INSTANTS = {
    "wed12:00": (2024, 1, 3, 12, 0),
    "sat12:30": (2024, 1, 6, 12, 30),
    "sun12:00": (2024, 1, 7, 12, 0),
    "thu23:30": (2024, 1, 4, 23, 30),
    "mon05:00": (2024, 1, 1, 5, 0),
    "thu16:49(스냅샷 시각)": (2026, 12, 10, 16, 49),
}

GOOD_FORM = {"subject": "Hello", "your_name": "Tester", "your_email": "t@example.com",
             "purpose": "Feedback", "body": "Nice"}


def content(screen):
    """머리(메뉴까지)와 꼬리(푸터)를 뺀 본문 줄."""
    lines = list(screen.lines)
    if "About" in lines[:10]:
        lines = lines[lines.index("About") + 1:]
    for i, line in enumerate(lines):
        if line.startswith("Copyright"):
            return lines[:i]
    return lines


def header_links(screen):
    """맨 위 로고와 메뉴 링크(☰ 단추의 빈 `#`은 뺀다)."""
    return [l for l in screen.links[:8] if l[1] != "#"]


def body_links(screen):
    """머리 메뉴와 푸터 아이콘 링크를 뺀 본문 링크."""
    return [l for l in screen.links[8:] if not (l[0] == "" and l[1].startswith("http"))]


def blog_posts(screen):
    """블로그 목록 화면의 글 링크(태그 링크 · 목록 링크 제외)."""
    return [l for l in screen.links_under("/blog/")
            if l[1] != "/blog/" and not l[1].startswith("/blog/tags/")]


def blog_tags(screen):
    return screen.links_under("/blog/tags/")


def value_after(screen, label):
    """`Origin` 같은 이름표 줄 바로 뒤의 줄(없으면 None)."""
    rest = screen.after(label, 1)
    return rest[0] if rest else None


def quirk(why):
    """원본의 버그나 별난 동작을 지키는 테스트에 붙인다(고치지 않는다는 표시)."""
    def mark(fn):
        fn.__doc__ = "[원본 버그 — 지킴] " + why
        return fn
    return mark


def model(label):
    """'blog.BlogPage' → 모델 클래스(앱 라벨로 찾아 가져오는 위치가 바뀌어도 쓸 수 있다)."""
    from django.apps import apps
    app, name = label.split(".")
    return apps.get_model(app, name)


def clone(page, title, slug, live=True, **attrs):
    """페이지를 같은 부모 아래 복사한다(테스트가 더하는 데이터)."""
    return page.specific.copy(update_attrs=dict(title=title, slug=slug, **attrs),
                              keep_live=live, copy_revisions=False)


@contextlib.contextmanager
def debug_urls():
    """DEBUG일 때만 생기는 주소(정적 · 미디어 · 파비콘)를 연다."""
    import importlib
    from django.urls import clear_url_caches
    urls = importlib.import_module("bakerydemo.urls")
    try:
        with override_settings(DEBUG=True):
            clear_url_caches()
            importlib.reload(urls)
            yield
    finally:
        clear_url_caches()
        importlib.reload(urls)


_recorded = {}


class BakeryCase(TestCase):
    """원본 서버와 같은 예제 데이터(load_initial_data)가 든 테스트 DB."""

    @classmethod
    def setUpClass(cls):
        cls._media = tempfile.mkdtemp(prefix="bakery-media-")
        cls._media_override = override_settings(MEDIA_ROOT=cls._media)
        cls._media_override.enable()
        super().setUpClass()

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        cls._media_override.disable()
        shutil.rmtree(cls._media, ignore_errors=True)
        cls._flush_record()

    @classmethod
    def setUpTestData(cls):
        with contextlib.redirect_stdout(io.StringIO()):
            call_command("load_initial_data")
        # keep.md D-2: 검색어 기록은 chocolate · london · circus · potato 4건.
        # 예제 데이터에는 앞의 3건뿐이라 potato는 원본 서버에서처럼 검색으로 만든다.
        from django.test import Client
        Client().get("/search/?q=potato")

    def setUp(self):
        super().setUp()
        # 앞 테스트가 만든 렌디션 파일이 남아 있으면 같은 이름으로 저장할 때 무작위 접미사가 붙는다.
        # 렌디션 행은 테스트가 끝날 때 되돌려지므로 파일도 매번 비워 이름이 늘 같게 한다.
        shutil.rmtree(os.path.join(self._media, "images"), ignore_errors=True)

    # ---- 화면 ----
    def get(self, path, follow=False, **kw):
        return Screen(self.client.get(path, follow=follow, **kw))

    def post(self, path, data, follow=False):
        return Screen(self.client.post(path, data, follow=follow))

    # ---- 기대값 ----
    @classmethod
    def _expected_file(cls):
        return cls.__module__.split(".")[-1] + ".json"

    def observe(self, facts, part=None):
        """지금 화면에서 읽은 값이 기대값과 같은지 본다(기록 모드면 기록한다)."""
        facts = json.loads(json.dumps(facts, ensure_ascii=False))
        key = self._testMethodName + ("#" + part if part else "")
        if RECORD_DIR:
            _recorded.setdefault(self._expected_file(), {})[key] = facts
            return
        path = os.path.join(EXPECTED_DIR, self._expected_file())
        with open(path, encoding="utf-8") as f:
            expected = json.load(f)
        self.assertIn(key, expected, "기대값이 없다: " + key)
        self.assertEqual(expected[key], facts, "원본이 낸 값과 다르다: " + key)

    @classmethod
    def _flush_record(cls):
        if not RECORD_DIR or cls._expected_file() not in _recorded:
            return
        os.makedirs(RECORD_DIR, exist_ok=True)
        path = os.path.join(RECORD_DIR, cls._expected_file())
        data = {}
        if os.path.exists(path):
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
        data.update(_recorded.pop(cls._expected_file()))
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1, sort_keys=True)
