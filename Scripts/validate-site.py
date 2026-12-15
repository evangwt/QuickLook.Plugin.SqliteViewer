#!/usr/bin/env python3
import json, re, sys, urllib.parse
from pathlib import Path
from html.parser import HTMLParser
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
BASE = "/QuickLook.Plugin.SqliteViewer"
SITE = "https://evangwt.github.io/QuickLook.Plugin.SqliteViewer"
OG = SITE + "/assets/og-image.png"
PAGES = {
    "index.html": {"route": "/", "lang": "zh-CN", "canonical": SITE + "/", "hreflang": {"zh-CN": SITE + "/", "x-default": SITE + "/"}},
    "zh/index.html": {"route": "/zh/", "lang": "zh-CN", "canonical": SITE + "/zh/", "hreflang": {"zh-CN": SITE + "/zh/", "en": SITE + "/en/", "x-default": SITE + "/zh/"}},
    "en/index.html": {"route": "/en/", "lang": "en", "canonical": SITE + "/en/", "hreflang": {"zh-CN": SITE + "/zh/", "en": SITE + "/en/", "x-default": SITE + "/zh/"}},
    "dev/index.html": {"route": "/dev/", "lang": "zh-CN", "canonical": SITE + "/dev/", "hreflang": {"zh-CN": SITE + "/dev/", "x-default": SITE + "/dev/"}},
    "404.html": {"route": "/404.html", "lang": "zh-CN", "canonical": None, "hreflang": {}},
}
errors = []
def check(cond, msg):
    if not cond:
        errors.append(msg)

class DocParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = []
        self.headings = []
        self.links = []
        self.imgs = []
        self.metas = {}
        self.link_tags = []
        self.scripts = []
        self.tags = []
        self.title = ""
        self.html_attrs = {}
        self.body_class = ""
        self._in_title = False
        self._in_jsonld = False
        self._jsonld_buf = []
        self._script_type = ""
        self._heading = None
        self._heading_text = []
        self._a = None
        self._a_text = []
        self.cur = None
        self._footer_depth = 0
        self._search_depth = 0
        self._heading_excluded = False

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        self.tags.append(tag)
        if tag == "html":
            self.html_attrs = d
        if tag == "body":
            self.body_class = d.get("class", "")
        if "id" in d:
            self.ids.append(d["id"])
        if tag == "title":
            self._in_title = True
        if tag == "footer":
            self._footer_depth += 1
        if tag == "div":
            if self._search_depth > 0:
                self._search_depth += 1
            elif d.get("id") == "search-overlay":
                self._search_depth = 1
        if tag in ("h1", "h2", "h3", "h4"):
            self._heading = (tag, d.get("id", ""))
            self._heading_text = []
            self._heading_excluded = self._footer_depth > 0 or self._search_depth > 0
        if tag == "a":
            self._a = d
            self._a_text = []
        if tag == "img":
            self.imgs.append(d)
        if tag == "meta":
            key = d.get("name") or d.get("property")
            if key:
                self.metas.setdefault(key, []).append(d.get("content", ""))
        if tag == "link":
            self.link_tags.append(d)
        if tag == "script":
            self._script_type = d.get("type", "")
            if self._script_type == "application/ld+json":
                self._in_jsonld = True
                self._jsonld_buf = []

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "footer" and self._footer_depth:
            self._footer_depth -= 1
        if tag == "div" and self._search_depth:
            self._search_depth -= 1
        if tag in ("h1", "h2", "h3", "h4") and self._heading:
            if not self._heading_excluded:
                self.headings.append((self._heading[0], self._heading[1], "".join(self._heading_text).strip()))
            self._heading = None
            self._heading_excluded = False
        if tag == "a" and self._a is not None:
            self.links.append((self._a, "".join(self._a_text).strip()))
            self._a = None
        if tag == "script" and self._in_jsonld:
            self.scripts.append(("".join(self._jsonld_buf), self._script_type))
            self._in_jsonld = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._heading is not None:
            self._heading_text.append(data)
        if self._a is not None:
            self._a_text.append(data)
        if self._in_jsonld:
            self._jsonld_buf.append(data)

def resolve_internal(path):
    if not path.startswith(BASE):
        return None
    rel = path[len(BASE):]
    if rel in ("", "/"):
        return DOCS / "index.html"
    if rel.endswith("/"):
        return DOCS / rel.strip("/") / "index.html"
    return DOCS / rel.lstrip("/")

def parse_page(rel):
    text = (DOCS / rel).read_text(encoding="utf-8")
    p = DocParser()
    p.feed(text)
    p.close()
    return text, p

parsed = {}
for rel in PAGES:
    check((DOCS / rel).is_file(), f"missing page docs/{rel}")
    text, p = parse_page(rel)
    parsed[rel] = (text, p)

# Global link/anchor/image validation
all_ids = {rel: set(p.ids) for rel, (_, p) in parsed.items()}
for rel, (text, p) in parsed.items():
    label = rel
    check(p.html_attrs.get("lang") == PAGES[rel]["lang"], f"{label}: html lang mismatch {p.html_attrs.get('lang')}")
    check(len(p.ids) == len(set(p.ids)), f"{label}: duplicate ids {[i for i in p.ids if p.ids.count(i) > 1][:5]}")
    check(p.tags.count("main") == 1, f"{label}: main count {p.tags.count('main')}")
    check(p.tags.count("header") >= 1 and p.tags.count("footer") >= 1, f"{label}: missing header/footer")
    if rel not in ("404.html", "index.html"):
        check(p.tags.count("article") == 1 and p.tags.count("aside") == 1, f"{label}: missing article/aside")
    h1s = [h for h in p.headings if h[0] == "h1"]
    check(len(h1s) == 1, f"{label}: h1 count {len(h1s)}")
    # TOC links should match h2/h3 ids
    toc_match = re.search(r'<nav class="toc"[\s\S]*?</nav>', text)
    if rel not in ("404.html", "index.html"):
        check(toc_match is not None, f"{label}: missing sidebar toc")
        if toc_match:
            toc_hrefs = re.findall(r'href="#([^"]+)"', toc_match.group(0))
            toc_ids = [urllib.parse.unquote(h) for h in toc_hrefs]
            expected_ids = [h[1] for h in p.headings if h[0] in ("h2", "h3")]
            check(toc_ids == expected_ids, f"{label}: toc mismatch {len(toc_ids)} vs {len(expected_ids)}; first diff {next(((a,b) for a,b in zip(toc_ids, expected_ids) if a!=b), None)}")
    # Headings order: no skipped levels after h1
    prev = 0
    for tag, hid, htext in p.headings:
        lvl = int(tag[1])
        if prev and lvl > prev + 1:
            errors.append(f"{label}: heading level skip {prev}->{lvl} at {htext[:30]}")
        prev = lvl
    # tables wrapped
    check(text.count("<table") == text.count('<div class="table-wrap" tabindex="0">'), f"{label}: table wrap mismatch")
    check(len(re.findall(r"<th(?:\s|>)", text)) == text.count('<th scope="col">'), f"{label}: th scope mismatch")
    # meta basics
    check(p.title.strip() != "", f"{label}: empty title")
    html_tag = re.search(r"<html[^>]*>", text)
    check(html_tag is not None and "data-theme" not in html_tag.group(0), f"{label}: static data-theme blocks no-JS dark fallback")
    expected_close = "Close search" if PAGES[rel]["lang"] == "en" else "关闭搜索"
    check('id="search-close"' in text and f'aria-label="{expected_close}"' in text, f"{label}: search close label")
    title_limit = 65 if PAGES[rel]["lang"] == "en" else 60
    if rel != "404.html":
        check(len(p.title.strip()) <= title_limit, f"{label}: title length {len(p.title.strip())} > {title_limit}")
    desc = (p.metas.get("description") or [""])[0]
    check(40 <= len(desc) <= 200, f"{label}: description length {len(desc)}")
    if rel != "404.html":
        if PAGES[rel]["lang"] == "en":
            check(100 <= len(desc) <= 165, f"{label}: SEO description length {len(desc)} not in 100-165")
        else:
            check(40 <= len(desc) <= 105, f"{label}: SEO description length {len(desc)} not in 40-105")
        check(not desc.endswith(("…", "...")), f"{label}: SEO description ends with ellipsis")
        check(p.metas.get("og:description") == [desc], f"{label}: og:description != description")
        check(p.metas.get("twitter:description") == [desc], f"{label}: twitter:description != description")
    check(p.metas.get("viewport") == ["width=device-width, initial-scale=1"], f"{label}: viewport")
    check(p.metas.get("robots", [""])[0].startswith("noindex" if rel == "404.html" else "index"), f"{label}: robots {p.metas.get('robots')}")
    check(p.metas.get("og:image") == [OG], f"{label}: og:image")
    check(p.metas.get("twitter:image") == [OG], f"{label}: twitter:image")
    check(p.metas.get("og:title") == [p.title.strip()], f"{label}: og:title")
    check(p.metas.get("og:url") == [PAGES[rel]["canonical"] or SITE + "/404.html"], f"{label}: og:url {p.metas.get('og:url')}")
    canon = [l.get("href") for l in p.link_tags if l.get("rel") == "canonical"]
    if PAGES[rel]["canonical"] is None:
        check(not canon, f"{label}: 404 should not have canonical")
    else:
        check(canon == [PAGES[rel]["canonical"]], f"{label}: canonical {canon}")
    alt = {l.get("hreflang"): l.get("href") for l in p.link_tags if l.get("rel") == "alternate" and l.get("hreflang")}
    check(alt == PAGES[rel]["hreflang"], f"{label}: hreflang {alt} != {PAGES[rel]['hreflang']}")
    # JSON-LD
    check(len(p.scripts) == (0 if rel == "404.html" else 1), f"{label}: jsonld script count {len(p.scripts)}")
    for raw, _ in p.scripts:
        check("</script" not in raw.lower(), f"{label}: raw </script> in JSON-LD")
        try:
            data = json.loads(raw)
        except Exception as exc:
            errors.append(f"{label}: JSON-LD parse error {exc}")
            continue
        check(data.get("@context") == "https://schema.org", f"{label}: jsonld context")
        graph = data.get("@graph", [])
        types = [g.get("@type") for g in graph]
        required_types = ["WebSite", "WebPage", "SoftwareApplication"]
        if rel != "index.html":
            required_types.append("BreadcrumbList")
        for required in required_types:
            check(required in types, f"{label}: missing JSON-LD {required}")
        for node in graph:
            node_desc = node.get("description")
            if isinstance(node_desc, str):
                check(not node_desc.endswith(("…", "...")), f"{label}: JSON-LD {node.get('@type')} description ends with ellipsis")
                check(len(node_desc) >= 40, f"{label}: JSON-LD {node.get('@type')} description too short")
        web_page = next((g for g in graph if g.get("@type") == "WebPage"), {})
        check(web_page.get("description") == desc, f"{label}: WebPage description != meta description")
        app = next((g for g in graph if g.get("@type") == "SoftwareApplication"), {})
        check(app.get("softwareVersion") == "0.6.0", f"{label}: softwareVersion {app.get('softwareVersion')}")
        check("Windows 10" in app.get("operatingSystem", "") and "Windows 11" in app.get("operatingSystem", ""), f"{label}: operatingSystem")
        check(app.get("offers", {}).get("price") == "0", f"{label}: offers")
        check(app.get("downloadUrl") == "https://github.com/evangwt/QuickLook.Plugin.SqliteViewer/releases", f"{label}: downloadUrl")
        shots = app.get("screenshot", [])
        check(len(shots) >= 2 and all(s.startswith(SITE + "/assets/img/") for s in shots), f"{label}: screenshot")
        for s in shots:
            check((DOCS / s[len(SITE) + 1:]).is_file(), f"{label}: missing screenshot file {s}")
        bc = next((g for g in graph if g.get("@type") == "BreadcrumbList"), {})
        items = bc.get("itemListElement", [])
        if rel == "index.html":
            check(not items, f"{label}: home should not have a one-item breadcrumb")
        else:
            check(len(items) >= 2, f"{label}: breadcrumb needs at least 2 items")
            check([i.get("position") for i in items] == list(range(1, len(items) + 1)), f"{label}: breadcrumb positions")
        faq = next((g for g in graph if g.get("@type") == "FAQPage"), None)
        if rel in ("index.html", "zh/index.html", "en/index.html"):
            check(faq is not None, f"{label}: missing FAQPage")
            if faq:
                qs = faq.get("mainEntity", [])
                check(len(qs) >= (3 if rel == "index.html" else 10), f"{label}: FAQ count {len(qs)}")
                check(all(q.get("name") and q.get("acceptedAnswer", {}).get("text") for q in qs), f"{label}: empty FAQ entry")
                check(any("12" in q.get("acceptedAnswer", {}).get("text", "") for q in qs), f"{label}: FAQ answers seem incomplete")
                if rel == "en/index.html":
                    check("FAQ" in faq.get("name", "") and not re.search(r"[\u4e00-\u9fff]", faq.get("name", "")), f"{label}: FAQPage name should be English")
                else:
                    check("常见问题" in faq.get("name", ""), f"{label}: FAQPage name {faq.get('name')}")
        if rel == "en/index.html":
            for node in graph:
                if node.get("@type") in ("WebSite", "SoftwareApplication"):
                    check(not re.search(r"[\u4e00-\u9fff]", node.get("description", "")), f"{label}: {node.get('@type')} description should be English")
        if rel == "dev/index.html":
            tech = next((g for g in graph if g.get("@type") == "TechArticle"), None)
            check(tech is not None and tech.get("headline") == "构建与验证" and tech.get("inLanguage") == "zh-CN", f"{label}: TechArticle")
            if tech:
                check(tech.get("image") == OG, f"{label}: TechArticle image")
                check(bool(tech.get("datePublished")) and bool(tech.get("dateModified")), f"{label}: TechArticle dates")
                check(bool(tech.get("author", {}).get("logo")) and bool(tech.get("publisher", {}).get("logo")), f"{label}: TechArticle author/publisher logo")
        # links
    for a, text in p.links:
        href = a.get("href", "")
        if not href:
            errors.append(f"{label}: empty href on link {text[:20]}")
            continue
        if href.startswith("#"):
            frag = urllib.parse.unquote(href[1:])
            check(frag in all_ids[rel], f"{label}: broken same-page anchor #{frag} ({text[:20]})")
            continue
        if href.startswith(("http://", "https://")):
            check(a.get("target") == "_blank", f"{label}: external link without target: {href}")
            check("noopener" in (a.get("rel") or "") and "noreferrer" in (a.get("rel") or ""), f"{label}: external link without noopener noreferrer: {href}")
            if href.startswith(SITE):
                path = href[len(SITE):] or "/"
                path, _, frag = path.partition("#")
                target = resolve_internal(BASE + path if path.startswith("/") else BASE + "/" + path)
                check(target is not None and target.is_file(), f"{label}: broken own-site link {href}")
                if frag and target is not None and target.is_file():
                    trel = target.relative_to(DOCS).as_posix()
                    check(urllib.parse.unquote(frag) in all_ids.get(trel, set()), f"{label}: broken own-site anchor {href}")
            continue
        if href.startswith(("mailto:", "tel:")):
            continue
        if href.startswith(BASE):
            path, _, frag = href.partition("#")
            target = resolve_internal(path)
            check(target is not None and target.is_file(), f"{label}: broken internal link {href}")
            if frag and target is not None and target.is_file():
                trel = target.relative_to(DOCS).as_posix()
                check(urllib.parse.unquote(frag) in all_ids.get(trel, set()), f"{label}: broken internal anchor {href}")
            continue
        errors.append(f"{label}: unrewritten relative link {href}")
    for img in p.imgs:
        src = img.get("src", "")
        alt = img.get("alt", "")
        check(alt.strip() != "", f"{label}: image without alt {src}")
        if src.startswith("http://") or src.startswith("https://"):
            continue
        if src.startswith(BASE):
            target = resolve_internal(src.split("#")[0].split("?")[0])
            check(target is not None and target.is_file(), f"{label}: missing image {src}")
            if "/assets/img/" in src:
                check(bool(img.get("width")) and bool(img.get("height")), f"{label}: image missing width/height {src}")
                if img.get("fetchpriority") == "high":
                    check(img.get("loading") == "eager", f"{label}: high-priority image should be eager {src}")
            continue
        errors.append(f"{label}: unrewritten image src {src}")
    # no CRLF
    check("\r" not in text, f"{label}: CRLF present")

# 404 checks
t404, p404 = parsed["404.html"]
check("404" in p404.title and "页面未找到" in p404.title, "404 title")
check("The page you requested does not exist" in t404, "404 bilingual text")
check("error-page" in t404, "404 error-page")
check('class="skip-link"' in t404, "404 skip link")

# sitemap
sitemap = ET.parse(DOCS / "sitemap.xml")
root = sitemap.getroot()
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9", "x": "http://www.w3.org/1999/xhtml"}
urls = root.findall("s:url", ns)
check(len(urls) == 4, f"sitemap url count {len(urls)}")
for url in urls:
    loc = url.findtext("s:loc", namespaces=ns)
    page = next((rel for rel, meta in PAGES.items() if meta["canonical"] == loc), None)
    check(page is not None, f"sitemap unknown loc {loc}")
    if page:
        links = {l.get("hreflang"): l.get("href") for l in url.findall("x:link", ns)}
        check(links == PAGES[page]["hreflang"], f"sitemap alternates for {loc}: {links}")

# robots / llms / nojekyll / license
robots = (DOCS / "robots.txt").read_text(encoding="utf-8")
check(f"Sitemap: {SITE}/sitemap.xml" in robots and "Allow: /" in robots, "robots.txt")
llms = (DOCS / "llms.txt").read_text(encoding="utf-8")
check("# QuickLook.Plugin.SqliteViewer" in llms and SITE + "/zh/" in llms and SITE + "/en/" in llms and SITE + "/dev/" in llms, "llms.txt links")
check("Version: 0.6.0" in llms, "llms version")
home_desc = (parsed["index.html"][1].metas.get("description") or [""])[0]
check(home_desc and home_desc in llms, "llms summary should use the complete home description")
check("…" not in llms.split("## Documentation")[0], "llms summary should not end with ellipsis")
check((DOCS / ".nojekyll").is_file() and (DOCS / ".nojekyll").stat().st_size == 0, ".nojekyll")
check((DOCS / "LICENSE.txt").read_text(encoding="utf-8").startswith("MIT License"), "LICENSE.txt")
key_path = ROOT / "Scripts" / "indexnow-key.txt"
if key_path.is_file():
    indexnow_key = key_path.read_text(encoding="utf-8").strip()
    key_doc = DOCS / f"{indexnow_key}.txt"
    check(key_doc.is_file() and key_doc.read_text(encoding="utf-8").strip() == indexnow_key, "IndexNow key file")
for name in ("viewer-light.png", "viewer-dark.png"):
    check((DOCS / "assets/img" / name).read_bytes() == (ROOT / "img" / name).read_bytes(), f"img copy {name}")

# manifest
manifest = json.loads((DOCS / "assets/site.webmanifest").read_text(encoding="utf-8"))
check(manifest.get("start_url") == BASE + "/", f"manifest start_url {manifest.get('start_url')}")
check(manifest.get("scope") == BASE + "/", f"manifest scope {manifest.get('scope')}")
for icon in manifest.get("icons", []):
    src = icon.get("src", "")
    check(src.startswith(BASE + "/assets/"), f"manifest icon path {src}")
    check((DOCS / src[len(BASE) + 1:]).is_file(), f"manifest icon missing {src}")
check((DOCS / "assets/site.webmanifest").read_text(encoding="utf-8").strip().endswith("}"), "manifest JSON")

# source anchors in READMEs should resolve on generated pages
for source, page in (("README_CN.md", "zh/index.html"), ("README_EN.md", "en/index.html"), ("DEV_GUIDE.md", "dev/index.html")):
    src = (ROOT / source).read_text(encoding="utf-8")
    for anchor in re.findall(r"\]\(#([^)]+)\)", src):
        frag = urllib.parse.unquote(anchor)
        check(frag in all_ids[page], f"{source}: source anchor #{frag} missing in docs/{page}")

# landing page structure and search index
home_text, home_parser = parsed["index.html"]
for section_id in ("hero", "features", "screenshots", "security", "quickstart", "faq", "download"):
    check(section_id in all_ids["index.html"], f"index.html: missing section #{section_id}")
check(len(re.findall(r'class="feature-card"', home_text)) >= 6, "index.html: feature cards")
check(len(re.findall(r'class="thumb"', home_text)) >= 4, "index.html: gallery thumbnails")
check(len(re.findall(r'<details class="faq-item"', home_text)) >= 5, "index.html: FAQ items")
check(len(re.findall(r'fetchpriority="high"', home_text)) >= 1, "index.html: hero image priority")
check('id="showcase-stage"' in home_text and 'role="tabpanel"' in home_text and 'aria-controls="showcase-stage"' in home_text, "index.html: gallery tab semantics")
css_text = (DOCS / "assets" / "style.css").read_text(encoding="utf-8")
check("html:not([data-theme])" in css_text, "style.css: no-JS dark fallback rule")
search_index = json.loads((DOCS / "assets" / "search-index.json").read_text(encoding="utf-8"))
search_items = search_index.get("items", [])
check(len(search_items) >= 80, f"search-index: too few items ({len(search_items)})")
for item in search_items:
    url = item.get("url", "")
    check(bool(item.get("title")) and bool(item.get("pageLabel")), f"search-index: incomplete item {item.get('title')}")
    check(bool(item.get("snippet")), f"search-index: empty snippet for {item.get('title')}")
    if not url.startswith(BASE):
        errors.append(f"search-index: url without base {url}")
        continue
    path, _, frag = url.partition("#")
    target = resolve_internal(path)
    check(target is not None and target.is_file(), f"search-index: missing target {url}")
    if frag and target is not None and target.is_file():
        trel = target.relative_to(DOCS).as_posix()
        check(urllib.parse.unquote(frag) in all_ids.get(trel, set()), f"search-index: missing anchor {url}")

if errors:
    print(f"FAILED ({len(errors)} errors):")
    for err in errors[:80]:
        print(" -", err)
    sys.exit(1)
print("OK: HTML structure, links, anchors, images, metadata, JSON-LD, sitemap, robots, llms, source anchors all valid.")
