import json, re, sys, hashlib, urllib.request, urllib.error, urllib.parse
from html.parser import HTMLParser
BASE="http://127.0.0.1:8040"; OUT=sys.argv[1]
import os; os.makedirs(OUT+"/html",exist_ok=True); os.makedirs(OUT+"/api",exist_ok=True)
class NoRedir(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**k): return None
op=urllib.request.build_opener(NoRedir)
def get(path):
    try:
        r=op.open(BASE+path,timeout=30); return r.status,dict(r.headers),r.read()
    except urllib.error.HTTPError as e:
        return e.code,dict(e.headers),e.read()
def norm(b):
    t=b.decode("utf8","replace")
    t=re.sub(r'(name="csrfmiddlewaretoken" value=")[^"]+',r'\1X',t)
    return t
class P(HTMLParser):
    def __init__(s): super().__init__(); s.links=[]; s.title=""; s.h1=[]; s._t=None; s.imgs=0
    def handle_starttag(s,t,a):
        a=dict(a)
        if t=="a" and a.get("href"): s.links.append(a["href"])
        if t=="img": s.imgs+=1
        if t in("title","h1"): s._t=t; s._buf=""
    def handle_data(s,d):
        if s._t: s._buf+=d
    def handle_endtag(s,t):
        if t==s._t:
            v=" ".join(s._buf.split())
            if t=="title": s.title=v
            else: s.h1.append(v)
            s._t=None
def slug(p): return re.sub(r'[^A-Za-z0-9]+','_',p).strip('_') or "root"
pages={}; queue=["/","/search/?q=bread","/search/?q=","/sitemap.xml","/no-such-page/","/blog/tags/","/blog/tags/no-such-tag/","/api/v2/pages/?limit=20","/api/v2/pages/?limit=20&offset=20","/api/v2/images/?limit=20","/api/v2/images/?limit=20&offset=20","/api/v2/pages/?type=blog.BlogPage&fields=*","/api/v2/pages/?type=breads.BreadPage&fields=*","/api/v2/pages/?type=locations.LocationPage&fields=*","/api/v2/pages/?search=bread","/api/v2/pages/?order=title","/search/?q=croissant","/search/?q=london","/search/?q=bread&page=2","/api/v2/documents/","/search?q=bread"]
seen=set()
while queue:
    p=queue.pop(0)
    if p in seen: continue
    seen.add(p)
    st,h,b=get(p)
    rec={"status":st,"location":h.get("Location"),"content_type":h.get("Content-Type","").split(";")[0],"bytes":len(b)}
    if st==200 and "json" in rec["content_type"]:
        j=json.loads(b); open(f"{OUT}/api/{slug(p)}.json","w",encoding="utf8").write(json.dumps(j,ensure_ascii=False,indent=1,sort_keys=True))
        rec["sha"]=hashlib.sha256(json.dumps(j,sort_keys=True).encode()).hexdigest()[:16]
        if p.startswith("/api/v2/pages/?limit=20") and "offset" not in p or p.startswith("/api/v2/pages/?limit=20&offset"):
            rec["total"]=j["meta"]["total_count"]
            for it in j["items"]: queue.append(f"/api/v2/pages/{it['id']}/"); 
            for it in j["items"]:
                u=urllib.parse.urlparse(it["meta"]["html_url"] or "").path
                if u: queue.append(u)
        if p.startswith("/api/v2/images/?limit=20"):
            rec["total"]=j["meta"]["total_count"]
    elif st==200 and "html" in rec["content_type"]:
        t=norm(b); open(f"{OUT}/html/{slug(p)}.html","w",encoding="utf8").write(t)
        ps=P(); ps.feed(t); rec.update(results=re.findall(r"<h4>.*?<a href=\"([^\"]+)\">([^<]+)</a>",t,re.S) if p.startswith("/search/") else None,title=ps.title,h1=ps.h1,imgs=ps.imgs,links=len(ps.links),sha=hashlib.sha256(t.encode()).hexdigest()[:16])
        for l in ps.links:
            if l.startswith("/") and not l.startswith(("//","/admin","/django-admin","/static","/media","/documents","/__debug__")) and "#" not in l: queue.append(l)
        if "?page=" in p or p.split("?")[0] in ("/breads/","/search/"): pass
    elif st==200:
        t=b.decode("utf8","replace"); open(f"{OUT}/html/{slug(p)}.xml","w",encoding="utf8").write(t); rec["sha"]=hashlib.sha256(t.encode()).hexdigest()[:16]; rec["urls"]=t.count("<loc>")
    pages[p]=rec
    if len(seen)>400: break
json.dump(pages,open(OUT+"/pages.json","w",encoding="utf8"),ensure_ascii=False,indent=1,sort_keys=True)
from collections import Counter
print(len(pages),"URL", Counter(r["status"] for r in pages.values()))
