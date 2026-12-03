#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""index.html · guides.html을 읽어 사이트맵 두 종을 다시 만든다.
- sitemap.html : 사람이 보는 전체 목록(카테고리별 · 가이드 · 사이트 안내)
- sitemap.xml  : 검색엔진용 URL 목록
새 PRM 페이지를 추가한 뒤 `python3 tools/build_sitemap.py` 한 번이면 둘 다 갱신된다.
"""
import html as H
import os
import re
from urllib.parse import quote

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://yahanbam1117-glitch.github.io/prompt-archive/"
ORDER = ["오피스룩", "20대코디", "스트릿·힙합", "룩북", "프레피룩", "홈웨어", "야외셀카", "수영복"]
AGE = {"early20": "20대 초반", "mid20": "20대 중반", "late20": "20대 후반~30대"}


def read(f):
    return open(os.path.join(SITE, f), encoding="utf-8").read()


def url_for(f):
    return BASE if f == "index.html" else BASE + quote(f)


def text(s):
    return H.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def collect():
    s = read("index.html")
    items = []
    for href, cat, age, inner in re.findall(
            r'<a class="card" href="\./([^"]+)"\s*\n?\s*data-cat="([^"]*)" data-age="([^"]*)" data-key="[^"]*">(.*?)</a>',
            s, re.S):
        prm = re.search(r'<span class="prm">(PRM-\d+)</span>', inner)
        title = re.search(r"<h2>(.*?)</h2>", inner, re.S)
        kick = re.search(r'<p class="card-kicker">(.*?)</p>', inner, re.S)
        cut = re.search(r'<span class="cut-badge">(.*?)</span>', inner, re.S)
        items.append({
            "href": H.unescape(href),
            "prm": prm.group(1) if prm else "",
            "title": text(title.group(1)) if title else "",
            "kicker": text(kick.group(1)) if kick else "",
            "cut": text(cut.group(1)) if cut else "",
            "age": AGE.get(age, ""),
            "cat": H.unescape(cat),
        })

    guides = []
    g = read("guides.html")
    for m in re.finditer(
            r'<section class="guide" id="guide-(\d\d)"[^>]*>.*?<h2>(.*?)</h2>\s*<p class="guide-sub">(.*?)</p>',
            g, re.S):
        guides.append({"n": m.group(1), "title": text(m.group(2)), "sub": text(m.group(3))})
    return items, guides


def build_html(items, guides):
    cats = {}
    for it in items:
        cats.setdefault(it["cat"], []).append(it)
    cats_order = [c for c in ORDER if c in cats] + [c for c in cats if c not in ORDER]

    sections = []
    for i, c in enumerate(cats_order, 1):
        rows = []
        for it in cats[c]:
            meta = " · ".join(x for x in [it["kicker"], it["cut"], it["age"]] if x)
            rows.append(
                '        <li class="row">\n'
                '          <span class="rid">%s</span>\n'
                '          <a class="rtitle" href="./%s">%s</a>\n'
                '          <span class="rmeta">%s</span>\n'
                '        </li>' % (it["prm"], it["href"], it["title"], meta))
        sections.append(
            '    <section class="cat" id="cat-%d">\n'
            '      <h3><span>%s</span><em>%d편</em></h3>\n'
            '      <ul class="rows">\n%s\n      </ul>\n    </section>'
            % (i, c, len(cats[c]), "\n".join(rows)))

    guide_rows = []
    for gu in guides:
        sub = gu["sub"] if len(gu["sub"]) <= 70 else gu["sub"][:70] + "…"
        guide_rows.append(
            '        <li class="row grow">\n'
            '          <span class="rid">GUIDE %s</span>\n'
            '          <a class="rtitle" href="./guides.html#guide-%s">%s</a>\n'
            '          <span class="rmeta">%s</span>\n'
            '        </li>' % (gu["n"], gu["n"], gu["title"], sub))

    last = items[-1]["prm"].split("-")[1] if items else "000"
    tpl = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sitemap_template.html"),
               encoding="utf-8").read()
    out = (tpl
           .replace("{{COUNT}}", str(len(items)))
           .replace("{{LAST}}", last)
           .replace("{{GUIDES}}", str(len(guides)))
           .replace("{{SECTIONS}}", "\n".join(sections))
           .replace("{{GUIDES_ROWS}}", "\n".join(guide_rows)))
    open(os.path.join(SITE, "sitemap.html"), "w", encoding="utf-8").write(out)


def build_xml(items, guides):
    entries = []
    for f in ["index.html", "guides.html", "about.html", "privacy.html", "sitemap.html"]:
        s = read(f)
        m = re.search(r"(\d{4})\.(\d{2})\.(\d{2})", s)
        lastmod = "%s-%s-%s" % m.groups() if m else "2026-12-03"
        prio = "1.0" if f == "index.html" else ("0.9" if f == "guides.html" else "0.5")
        entries.append((url_for(f), lastmod, prio))
    for it in items:
        s = read(it["href"])
        m = re.search(r"(\d{4})\.(\d{2})\.(\d{2}) 등록", s) or re.search(r"(\d{4})\.(\d{2})\.(\d{2})", s)
        lastmod = "%s-%s-%s" % m.groups() if m else "2026-12-03"
        entries.append((url_for(it["href"]), lastmod, "0.8"))
    body = "\n".join(
        "  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>\n    <priority>%s</priority>\n  </url>"
        % e for e in entries)
    xml = ('<?xml version="1.0" encoding="UTF-8"?>\n'
           '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + body + "\n</urlset>\n")
    open(os.path.join(SITE, "sitemap.xml"), "w", encoding="utf-8").write(xml)


def main():
    items, guides = collect()
    build_html(items, guides)
    build_xml(items, guides)
    print("sitemap: %d prompts, %d guides" % (len(items), len(guides)))


if __name__ == "__main__":
    main()
