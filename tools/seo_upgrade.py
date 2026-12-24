#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""prompt-archive 사이트 SEO·수익화 공통 패스.
- 모든 HTML에 canonical / robots / Open Graph / Twitter / JSON-LD / 연동 슬롯 주석을 넣는다(멱등).
- 상세 페이지 푸터에 사이트 내비(소개·개인정보·가이드·사이트맵)를 넣는다.
- robots.txt / sitemap.xml 을 만든다.
"""
import json
import os
import re
import unicodedata
from urllib.parse import quote

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://yahanbam1117-glitch.github.io/prompt-archive/"
def _rep_img():
    """대표 이미지(OG) = images/thumbs 안에서 가장 최근에 만들어진 _720.jpg."""
    d = os.path.join(SITE, "images", "thumbs")
    cands = [f for f in os.listdir(d) if f.endswith("_720.jpg")] if os.path.isdir(d) else []
    if not cands:
        return BASE
    main = [f for f in cands if f.endswith("_1_720.jpg")] or cands
    f = max(main, key=lambda x: os.path.getmtime(os.path.join(d, x)))
    return BASE + quote("images/thumbs/" + f)


REP_IMG = _rep_img()

HEAD_START = "<!-- SEO:START (자동 생성 · tools/seo_upgrade.py) -->"
HEAD_END = "<!-- SEO:END -->"
FOOT_NAV = """
    <nav class="foot-nav" aria-label="사이트 안내">
      <a href="./index.html"{here_index}>프롬프트</a>
      <a href="./trendy-shorts.html"{here_shorts}>Trendy Shorts</a>
      <a href="./guides.html"{here_guides}>가이드북</a>
      <a href="./about.html"{here_about}>소개</a>
      <a href="./privacy.html"{here_privacy}>개인정보처리방침</a>
      <a href="./sitemap.html"{here_sitemap}>사이트맵</a>
    </nav>"""


def url_for(fname):
    if fname == "index.html":
        return BASE
    return BASE + quote(fname)


def read(fname):
    with open(os.path.join(SITE, fname), encoding="utf-8") as f:
        return f.read()


def write(fname, text):
    with open(os.path.join(SITE, fname), "w", encoding="utf-8") as f:
        f.write(text)


def meta_content(s, name):
    m = re.search(r'<meta name="%s" content="(.*?)">' % name, s, re.S)
    return m.group(1) if m else ""


def title_of(s):
    m = re.search(r"<title>(.*?)</title>", s, re.S)
    return m.group(1) if m else ""


def jsonld(obj):
    return ('<script type="application/ld+json">\n'
            + json.dumps(obj, ensure_ascii=False, indent=2)
            + "\n</script>")


def slot_block():
    return """<!-- ── 연동 슬롯 ─────────────────────────────────────────────
     검색엔진·광고 코드는 아래 주석 줄을 지우고 그 자리에 붙여넣으면 됩니다.
     [SLOT:google-site-verification]  <meta name="google-site-verification" content="...">
     [SLOT:naver-site-verification]   <meta name="naver-site-verification" content="...">
     [SLOT:adsense-adsense.js]        <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-XXXXXXX"></script>
     [SLOT:adsense-unit-top]          본문 상단 광고 단위 (ins.adsbygoogle)
     [SLOT:adsense-unit-bottom]       본문 하단 광고 단위 (ins.adsbygoogle)
     ───────────────────────────────────────────────────────── -->"""


def head_block(fname, page_type, extra=None):
    s = read(fname)
    title = title_of(s)
    desc = meta_content(s, "description")
    url = url_for(fname)
    image = REP_IMG
    img_alt = "Prompt Archive 대표 이미지"
    date = None
    section = None

    if page_type == "prm":
        m = re.search(r'<img id="heroImage" src="\./([^"]+)"', s)
        if m:
            image = BASE + quote(m.group(1))
            alt = re.search(r'<img id="heroImage"[^>]*alt="([^"]*)"', s)
            if alt:
                img_alt = alt.group(1)
        d = re.search(r"(\d{4})\.(\d{2})\.(\d{2}) 등록", s)
        if not d:
            d = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", s)
        if d:
            date = "%s-%s-%s" % (d.group(1), d.group(2), d.group(3))
        m = re.search(r'<span>(\d\d대[^<]*/[^<]*)</span>', s) or re.search(
            r'<span>[^<]*</span>\s*<span>·</span>\s*<span>([^<]+)</span>', s)
        if m:
            section = m.group(1).strip()

    og_type = "article" if page_type == "prm" else "website"
    parts = [
        HEAD_START,
        '<link rel="canonical" href="%s">' % url,
        '<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1">',
        '<meta name="author" content="Prompt Archive">',
        '<meta property="og:type" content="%s">' % og_type,
        '<meta property="og:site_name" content="Prompt Archive">',
        '<meta property="og:locale" content="ko_KR">',
        '<meta property="og:title" content="%s">' % title,
        '<meta property="og:description" content="%s">' % desc,
        '<meta property="og:url" content="%s">' % url,
        '<meta property="og:image" content="%s">' % image,
        '<meta property="og:image:alt" content="%s">' % img_alt,
        '<meta name="twitter:card" content="summary_large_image">',
        '<meta name="twitter:title" content="%s">' % title,
        '<meta name="twitter:description" content="%s">' % desc,
        '<meta name="twitter:image" content="%s">' % image,
    ]
    if page_type == "prm" and date:
        parts.append('<meta property="article:published_time" content="%s">' % date)
        parts.append('<meta property="article:section" content="%s">' % (section or "AI 룩북"))

    # ── 구조화 데이터 ──
    site_node = {
        "@type": "WebSite",
        "@id": BASE + "#website",
        "name": "Prompt Archive",
        "alternateName": "AI 실사 룩북 프롬프트 아카이브",
        "url": BASE,
        "inLanguage": "ko-KR",
        "description": meta_content(read("index.html"), "description"),
        "publisher": {"@id": BASE + "#org"},
    }
    org_node = {
        "@type": "Organization",
        "@id": BASE + "#org",
        "name": "Prompt Archive",
        "url": BASE,
    }

    if page_type == "index":
        s_idx = read("index.html")
        items = []
        for i, m in enumerate(re.finditer(
                r'<a class="card" href="\./([^"]+)"', s_idx), 1):
            items.append({
                "@type": "ListItem",
                "position": i,
                "url": BASE + quote(m.group(1)),
            })
        graph = [org_node, site_node, {
            "@type": "CollectionPage",
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": BASE + "#website"},
            "about": {"@type": "Thing", "name": "AI 실사 룩북 프롬프트"},
            "primaryImageOfPage": {"@type": "ImageObject", "url": image},
            "mainEntity": {
                "@type": "ItemList",
                "name": "프롬프트 컬렉션",
                "numberOfItems": len(items),
                "itemListElement": items,
            },
        }]
    elif page_type == "guides":
        s_g = read("guides.html")
        parts_list = []
        for i, m in enumerate(re.finditer(r'<section class="guide" id="(guide-\d\d)"', s_g), 1):
            parts_list.append({"@type": "WebPage", "url": url + "#" + m.group(1)})
        graph = [org_node, site_node, {
            "@type": "CollectionPage",
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": BASE + "#website"},
            "hasPart": parts_list,
            "primaryImageOfPage": {"@type": "ImageObject", "url": image},
        }]
    elif page_type == "prm":
        graph = [org_node, site_node, {
            "@type": "Article",
            "@id": url + "#article",
            "headline": title,
            "description": desc,
            "image": [image],
            "datePublished": date,
            "dateModified": date,
            "inLanguage": "ko-KR",
            "articleSection": section or "AI 룩북",
            "author": {"@id": BASE + "#org"},
            "publisher": {"@id": BASE + "#org"},
            "isAccessibleForFree": True,
            "mainEntityOfPage": {"@type": "WebPage", "@id": url},
            "isPartOf": {"@id": BASE + "#website"},
        }, {
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "프롬프트", "item": BASE},
                {"@type": "ListItem", "position": 2, "name": section or "컬렉션"},
                {"@type": "ListItem", "position": 3, "name": title},
            ],
        }]
    elif page_type == "about":
        graph = [org_node, site_node, {
            "@type": "AboutPage",
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": BASE + "#website"},
            "mainEntity": {"@id": BASE + "#org"},
        }]
    else:
        graph = [org_node, site_node, {
            "@type": "WebPage",
            "@id": url + "#webpage",
            "url": url,
            "name": title,
            "description": desc,
            "inLanguage": "ko-KR",
            "isPartOf": {"@id": BASE + "#website"},
        }]

    doc = {"@context": "https://schema.org", "@graph": graph}
    parts.append(jsonld(doc))
    if extra:
        parts.append(extra)
    parts.append(slot_block())
    parts.append(HEAD_END)
    return "\n".join(parts)


def apply_head(fname, page_type, extra=None):
    s = read(fname)
    # 기존 블록 제거 후 재삽입 (멱등)
    s = re.sub(re.escape(HEAD_START) + r".*?" + re.escape(HEAD_END) + r"\n?", "", s, flags=re.S)
    block = head_block(fname, page_type, extra)
    if "</head>" not in s:
        raise SystemExit("no </head> in " + fname)
    s = s.replace("</head>", block + "\n</head>", 1)
    write(fname, s)


def apply_footnav(fname, page_type):
    s = read(fname)
    if 'class="foot-nav"' in s:
        return
    here = {
        "프롬프트": ' class="is-here" aria-current="page"' if page_type == "index" else "",
        "가이드북": ' class="is-here" aria-current="page"' if page_type == "guides" else "",
        "소개": ' class="is-here" aria-current="page"' if page_type == "about" else "",
        "개인정보처리방침": ' class="is-here" aria-current="page"' if page_type == "privacy" else "",
        "사이트맵": ' class="is-here" aria-current="page"' if page_type == "sitemap" else "",
    }
    nav = FOOT_NAV.format(here_index=here["프롬프트"], here_shorts="", here_guides=here["가이드북"],
                          here_about=here["소개"], here_privacy=here["개인정보처리방침"],
                          here_sitemap=here["사이트맵"])
    if page_type == "prm":
        s = re.sub(r"(<footer>)(\s*<span>)", lambda m: m.group(1) + nav + m.group(2), s, count=1)
    else:
        s = re.sub(r'(<footer class="foot">)', lambda m: m.group(1) + nav, s, count=1)
    write(fname, s)


def apply_masthead(fname):
    """상세 페이지 마스트헤드에 '소개' 링크 추가."""
    s = read(fname)
    if 'href="./about.html"' in s and 'mast-nav' in s:
        # 마스트헤드에만 없으면 추가
        m = re.search(r'<nav class="mast-nav"[^>]*>(.*?)</nav>', s, re.S)
        if m and 'about.html' not in m.group(1):
            new = m.group(0).replace("</nav>", '<a href="./about.html">소개</a></nav>')
            s = s.replace(m.group(0), new, 1)
            write(fname, s)
        return


def build_robots():
    txt = """User-agent: *
Allow: /

# 검색엔진 사이트맵
Sitemap: %ssitemap.xml
""" % BASE
    write("robots.txt", txt)


def build_sitemap():
    urls = ["index.html", "guides.html", "about.html", "privacy.html", "sitemap.html"]
    detail = sorted(f for f in os.listdir(SITE)
                    if re.match(r"^\d{8}_.*\.html$", f))
    entries = []
    for f in urls:
        s = read(f)
        lastmod = None
        m = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", s)
        if m:
            lastmod = "%s-%s-%s" % (m.group(1), m.group(2), m.group(3))
        if not lastmod:
            lastmod = "2026-12-03"
        prio = "1.0" if f == "index.html" else ("0.9" if f == "guides.html" else "0.5")
        entries.append((url_for(f), lastmod, prio))
    for f in detail:
        s = read(f)
        m = re.search(r"(\d{4})\.(\d{2})\.(\d{2}) 등록", s) or re.search(
            r"(\d{4})\.(\d{2})\.(\d{2})", s)
        lastmod = "%s-%s-%s" % (m.group(1), m.group(2), m.group(3)) if m else "2026-12-03"
        m2 = re.search(r'<img id="heroImage"[^>]*>', s)
        entries.append((url_for(f), lastmod, "0.8"))
    for f in sorted(os.listdir(SITE)):
        if f == "trendy-shorts.html" or re.match(r"^trendy-short-.*\.html$", f):
            s = read(f)
            m = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", s)
            lastmod = "%s-%s-%s" % m.groups() if m else "2026-12-24"
            entries.append((url_for(f), lastmod, "0.9" if f == "trendy-shorts.html" else "0.7"))
    body = "\n".join(
        "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <priority>%s</priority>\n  </url>"
        % (u, d, p) for u, d, p in entries)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
           + body + "\n</urlset>\n")
    write("sitemap.xml", xml)
    return len(entries)


def main():
    detail = sorted(f for f in os.listdir(SITE) if re.match(r"^\d{8}_.*\.html$", f))
    apply_head("index.html", "index")
    apply_head("guides.html", "guides")
    apply_head("about.html", "about")
    apply_head("privacy.html", "privacy")
    apply_head("sitemap.html", "sitemap")
    for f in detail:
        apply_head(f, "prm")
    apply_footnav("index.html", "index")
    apply_footnav("guides.html", "guides")
    apply_footnav("about.html", "about")
    apply_footnav("privacy.html", "privacy")
    apply_footnav("sitemap.html", "sitemap")
    for f in detail:
        apply_footnav(f, "prm")
        apply_masthead(f)
    build_robots()
    n = build_sitemap()
    print("html pages:", len(detail) + 5, "sitemap urls:", n)


if __name__ == "__main__":
    main()
