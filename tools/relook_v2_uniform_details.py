#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
re:look v2 — 상세 페이지 마스터 구조 일괄 통일 (멱등 · 재실행하면 0건 변경)

PRM-070(20261225_새벽_스트릿_청담블랙바이커니하이.html)의 '마스터 다이어트 구조'를
기존 상세 페이지 PRM-002~069(64편)에 그대로 적용한다.

  변환 후 구조 (PRM-070 과 동일한 시각 계층)
    1) 히어로 — 갤러리(hero-media) + 배지·제목·요약·해시태그·스펙 3줄(specchips)
    2) 광고 슬롯 detail-after-gallery
    3) 강의 포인트 01~03 (KEY POINTS — 기존 '강의·활용 포인트' 첫 3줄을 한 줄 요약으로 압축)
    4) 이미지 프롬프트 복사 블록 (기존 prompt-base/pose/template 섹션 원문 그대로)
    5) 공통 영상 2모듈 (.relook-video-modules — data-video-vars 그대로)
    6) detail-after-copy (프롬프트 블록 안, 기존 위치 그대로) · detail-bottom (기존 위치 그대로)
    7) 하단 접이식 참고 영역 — details.legacy-videos(기존) → details.legacy-notes(신규)
       legacy-notes 안에는 LIGHT NOTE(light-card), lede, specs, linkbox, 4컷 구성 표,
       코디 구성, 착용 아이템(shop), 운용 메모, 변수 교체 가이드, 강의·활용 포인트 등
       '기본 화면에서 치우는' 모든 내용이 원문 그대로 보관된다.

  원문·SEO 손실 0
    - <head> 의 SEO 블록(canonical·OG·twitter·JSON-LD·description)은 건드리지 않는다.
    - 모든 <pre>, <img>, data-video-vars, title, 슬러그는 원문 그대로 옮기기만 한다.
    - <style> 만 PRM-070 의 스타일 블록으로 교체한다 (+ 페이지별 비율 예외).
    - 구형 마크업 전용 CSS 는 assets/relook-v2.css 에 추가한다.

사용:  cd gh-prompt-archive && python3 tools/relook_v2_uniform_details.py [--dry-run]
"""
import glob
import html as htmllib
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

MASTER = '20261225_새벽_스트릿_청담블랙바이커니하이.html'
MARK = 'relook-v2:uniform-v1'

# 이미지 프롬프트로 남기는 <pre> id (이 id 를 품은 section.block 만 프롬프트 블록으로 유지)
PROMPT_IDS = {
    'prompt-base', 'prompt-pose-1', 'prompt-pose-2', 'prompt-pose-3', 'prompt-pose-4',
    'prompt-template', 'prompt-template-kr', 'prompt-kr', 'prompt-safe', 'prompt-light',
    'prompt-look', 'prompt-fabric', 'prompt-phone', 'prompt-reel', 'prompt-poses',
}

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta',
        'param', 'source', 'track', 'wbr'}

TAG_RE = re.compile(r'<(?:[^>"\']+|"[^"]*"|\'[^\']*\')*>', re.S)

# 페이지별 보정 (기존 specs 에 촬영/조명 값이 없어 프롬프트 원문에서 뽑은 값)
LENS_OVERRIDE = {
    'PRM-002': '스마트폰 셀카 (화각 미기재)',
    'PRM-003': '스마트폰 인물모드 (화각 미기재)',
    'PRM-004': 'f/2.0 · 화각 미기재',
}
LIGHT_OVERRIDE = {
    'PRM-002': 'natural sunlight through green tree leaves',
    'PRM-003': 'warm-lit 실내 + smartphone HDR lighting',
    'PRM-004': 'hard upward key light · high-key 노출',
}
# 히어로 이미지 비율이 9:16 이 아닌 페이지 (PRM-070 마스터 CSS 의 .hero-frame 기본값 보정)
RATIO_CSS_OVERRIDE = {
    'PRM-012': '.hero-frame{aspect-ratio:2/3}',
}


# ──────────────────────────────────────────────────────────────
# 유틸
# ──────────────────────────────────────────────────────────────
def clean(x):
    return re.sub(r'\s+', ' ', x or '').strip()


def strip_inline(h):
    """태그를 공백 없이 제거 (인라인 <b>…</b> 경계에서 단어가 붙지 않게)."""
    return clean(htmllib.unescape(re.sub(r'<[^>]+>', '', h or '')))


def esc(t):
    return htmllib.escape(t or '', quote=False)


def shorten(text, limit):
    text = clean(text)
    if len(text) <= limit:
        return text.rstrip(' ,;')
    cut = text[:limit]
    idx = max(cut.rfind('. '), cut.rfind('; '))
    if idx >= limit * 0.55:
        return cut[:idx + 1].rstrip()
    idx = cut.rfind(', ')
    if idx >= limit * 0.5:
        return cut[:idx].rstrip(' ,;') + '…'
    idx = cut.rfind(' ')
    return cut[:idx].rstrip(' ,;') + '…'


def match_element(s, start):
    """start 의 '<tag …>' 에 대응하는 닫는 태그까지의 끝 인덱스."""
    m = re.match(r'<([a-zA-Z0-9]+)', s[start:])
    if not m:
        return None
    tag = m.group(1).lower()
    if tag in VOID:
        t = TAG_RE.match(s, start)
        return t.end() if t else None
    pat = re.compile(r'<(/?)\s*' + re.escape(tag)
                     + r'\b(?:[^>"\']+|"[^"]*"|\'[^\']*\')*>', re.I | re.S)
    depth = 0
    for mm in pat.finditer(s, start):
        if mm.group(1) == '/':
            depth -= 1
            if depth == 0:
                return mm.end()
        else:
            if mm.group(0).rstrip().endswith('/>'):
                continue
            depth += 1
    return None


def find_section(s, cls_token, start=0):
    """class 에 cls_token 이 있는 첫 <section> 의 (start, end)."""
    for m in re.finditer(r'<section\b(?:[^>"\']+|"[^"]*"|\'[^\']*\')*>', s):
        if m.start() < start:
            continue
        head = m.group(0)
        cm = re.search(r'class="([^"]*)"', head)
        if cm and cls_token in cm.group(1).split():
            return m.start(), match_element(s, m.start())
    return None


def open_tag_of(chunk):
    m = re.match(r'<([a-zA-Z0-9]+)', chunk)
    tag = m.group(1).lower() if m else ''
    t = TAG_RE.match(chunk)
    head = t.group(0) if t else ''
    cm = re.search(r'class="([^"]*)"', head)
    cls = cm.group(1).split() if cm else []
    idm = re.search(r'\sid="([^"]*)"', head)
    dsm = re.search(r'data-slot="([^"]*)"', head)
    return tag, cls, (idm.group(1) if idm else ''), (dsm.group(1) if dsm else '')


def split_chunks(inner):
    """최상위 자식들을 (kind, text) 로 분해 — kind: comment | element | text"""
    chunks = []
    pos, n = 0, len(inner)
    while pos < n:
        m = re.compile(r'\s+').match(inner, pos)
        if m:
            pos = m.end()
            continue
        if inner.startswith('<!--', pos):
            e = inner.find('-->', pos) + 3
            chunks.append(('comment', inner[pos:e]))
            pos = e
            continue
        if inner[pos] == '<' and re.match(r'<[a-zA-Z0-9]', inner[pos:pos + 2]):
            e = match_element(inner, pos)
            if e:
                chunks.append(('element', inner[pos:e]))
                pos = e
                continue
        nxt = inner.find('<', pos + 1)
        nxt = n if nxt < 0 else nxt
        chunks.append(('text', inner[pos:nxt]))
        pos = nxt
    return chunks


# ──────────────────────────────────────────────────────────────
# 값 추출
# ──────────────────────────────────────────────────────────────
def parse_specs(specs_html):
    out = {}
    for k, v in re.findall(r'<dt[^>]*>(.*?)</dt>\s*<dd[^>]*>(.*?)</dd>', specs_html, re.S):
        out[strip_inline(k)] = strip_inline(v)
    return out


def parse_eyebrow(eyebrow_html):
    m = re.search(r'<span class="chip">(.*?)</span>', eyebrow_html, re.S)
    chip = strip_inline(m.group(1)) if m else ''
    spans = [strip_inline(x) for x in re.findall(r'<span[^>]*>(.*?)</span>', eyebrow_html, re.S)]
    date, extras = '', []
    for x in spans[1:]:
        if not x or x == '·':
            continue
        if not date and re.match(r'^\d{4}\.\d{2}\.\d{2}$', x):
            date = x
            continue
        extras.append(x)
    return chip, date, extras


def build_concept(lede_html, limit=130):
    text = strip_inline(lede_html)
    parts = [p.strip() for p in re.split(r'(?<=[.!?])\s+(?=[가-힣A-Za-z0-9“"\'\(])', text) if p.strip()]
    out = ''
    for p in parts:
        out = (out + ' ' + p).strip() if out else p
        if len(out) >= 45:
            break
    return shorten(out, limit)


def build_ratio(dts, page_html):
    v = dts.get('비율', '')
    rm = re.search(r'(\d+:\d+)', v)
    dm = re.search(r'(\d+)\s*[×xX]\s*(\d+)', v)
    if not rm:
        return (v or '9:16 (941×1672)')[:40]
    res = rm.group(1)
    if dm:
        res += ' (%s×%s)' % (dm.group(1), dm.group(2))
    cm = re.search(r'(\d+)\s*컷', v)
    if cm:
        res += ' · %s컷' % cm.group(1)
    else:
        n_cut = len(re.findall(r'<button class="cut\b', page_html))
        if n_cut >= 2:
            res += ' · %d컷' % n_cut
    return res


def build_lens(dts, prm, prompt_base):
    cj = dts.get('촬영')
    if cj:
        m = re.search(r'(\d{2,3}(?:\s*[–~-]\s*\d{1,3})?\s*mm'
                      r'(?:\s*[·,/]\s*\d{2,3}(?:\s*[–~-]\s*\d{1,3})?\s*mm)*)', cj)
        if m:
            nums = re.findall(r'\d{2,3}(?:\s*[–~-]\s*\d{1,3})?', m.group(1))
            return ' / '.join(x.replace(' ', '') for x in nums) + 'mm'
        first = cj.split('·')[0].strip()
        first = re.sub(r'\s*상당\s*$', '', first).strip()
        if first:
            return shorten(first, 42)
    if prm in LENS_OVERRIDE:
        return LENS_OVERRIDE[prm]
    m = re.search(r'(\d{2,3})\s*mm', prompt_base or '')
    if m:
        return m.group(1) + 'mm'
    return '화각 미기재'


def build_light(dts, prm, light_card_html):
    jo = dts.get('조명')
    raw = ''
    if jo:
        raw = jo
    elif light_card_html:
        ps = re.findall(r'<p[^>]*>(.*?)</p>', light_card_html, re.S)
        for p in ps:
            if '<b>' in p:
                after = re.sub(r'^.*?</b>', '', p, count=1, flags=re.S)
                raw = strip_inline(after)
                break
    if not raw and prm in LIGHT_OVERRIDE:
        raw = LIGHT_OVERRIDE[prm]
    if not raw:
        return '미기재'
    segs = [s.strip() for s in re.split(r'\s+·\s+', raw) if s.strip()]
    joined = ''
    for sg in segs:
        cand = (joined + ' · ' + sg) if joined else sg
        unbalanced = joined.count('(') > joined.count(')')
        if len(cand) > 46 and joined and not unbalanced:
            break
        joined = cand
    return shorten(joined or raw, 50)


def _strip_keep(h):
    """태그 제거 · 공백 정리. 앞뒤 공백 한 칸은 보존해 코드 조각과 붙지 않게."""
    t = htmllib.unescape(re.sub(r'<[^>]+>', '', h or ''))
    return re.sub(r'\s+', ' ', t)


def extract_first_bold(s):
    """첫 <b>…</b> (중첩 <b> 포함) 를 꺼낸다. 반환 (inner, rest)."""
    i = s.find('<b>')
    if i < 0:
        return None, s
    depth = 0
    for mm in re.finditer(r'<b>|</b>', s[i:]):
        if mm.group(0) == '<b>':
            depth += 1
        else:
            depth -= 1
            if depth == 0:
                end = i + mm.end()
                return s[i + 3:i + mm.start()], s[:i] + s[end:]
    return None, s


def _split_sentence_pieces(text):
    return re.split(r'(?<=[.!?])\s+(?=[가-힣A-Za-z0-9“"\'(\[])', text)


def condense_point(li_html, limit=140, code_max=64, plain_max=120):
    """기존 '강의·활용 포인트' li 한 줄을 PRM-070 스타일의 짧은 포인트로 압축.

    - 굵은 제목(<b>) + ' — ' + 설명.
    - 문장 단위로 나눠, 긴 프롬프트 예문(코드 64자 초과)이 붙은 문장이나
      너무 긴 문장은 건너건너고 산문 문장만 남긴다.
    - 짧은 코드(예: dusty rose, not neon)는 문장 안에 그대로 둔다.
    """
    inner_b, rest = extract_first_bold(li_html)
    lead = strip_inline(inner_b) if inner_b is not None else ''
    toks, pos = [], 0
    for cm in re.finditer(r'<code[^>]*>(.*?)</code>', rest, re.S):
        toks.append(('t', rest[pos:cm.start()]))
        toks.append(('c', strip_inline(cm.group(1))))
        pos = cm.end()
    toks.append(('t', rest[pos:]))

    sents, cur = [], []

    def push_sentence():
        if cur:
            sents.append(list(cur))
            del cur[:]

    for ti, (kind, val) in enumerate(toks):
        if kind == 'c':
            cur.append(('c', val))
            continue
        t = _strip_keep(val)
        if not t:
            continue
        # 코드 뒤에 문장부호가 오는 경우 (". 다음 문장") — 앞 문장을 닫는다
        while True:
            m = re.match(r'^\s*([.!?])(?:\s+|$)', t)
            if m and cur:
                cur.append(('t', m.group(1)))
                push_sentence()
                t = t[m.end():]
                continue
            break
        if not t:
            continue
        pieces = _split_sentence_pieces(t)
        for k, pc in enumerate(pieces):
            if k > 0:
                push_sentence()
                pc = pc.lstrip()
            cur.append(('t', pc))
        # 토큰 끝이 문장 끝이고 뒤에 토큰이 더 있으면 문장을 닫는다
        if ti < len(toks) - 1 and re.search(r'[.!?]\s*$', t):
            push_sentence()
    push_sentence()
    sents = [s for s in sents if any((k == 'c' or v.strip()) for k, v in s)]

    def plain_of(tokens):
        return re.sub(r'\s+', ' ', ''.join(v for _k, v in tokens)).strip()

    def sent_ok(tokens):
        if not tokens:
            return False
        if any(k == 'c' and len(v) > code_max for k, v in tokens):
            return False
        p = plain_of(tokens)
        if len(p) <= 10 or len(p) > plain_max:
            return False
        return True

    kept = [t for t in sents if sent_ok(t)]
    if not kept:
        first = sents[0] if sents else []
        first = [(k, ((v[:28] + '…') if len(v) > 28 else v) if k == 'c' else v) for k, v in first]
        kept = [first]

    acc = []
    for t in kept:
        cand = (acc + [('t', ' ')] + list(t)) if acc else list(t)
        if len(plain_of(cand)) > limit and acc:
            break
        acc = cand

    out = []
    for kind, val in acc:
        out.append('<code>%s</code>' % esc(val) if kind == 'c' else esc(val))
    html_out = re.sub(r'\s+', ' ', ''.join(out)).strip()
    html_out = re.sub(r'^[\s—–\-·,;:.]+', '', html_out).strip()
    if lead:
        return '<b>%s</b> — %s' % (esc(lead), html_out)
    return html_out


def find_points_items(chunks_text):
    m = re.search(r'<ol[^>]*class="[^"]*\bpoints\b[^"]*"[^>]*>(.*?)</ol>', chunks_text, re.S)
    if not m:
        return []
    return re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S)


def split_prompt_tables(chunk):
    """프롬프트 section 안의 3열 table-wrap(첫 줄 교체 예시 등)을 꺼내 legacy 로 보내고
    나머지(제목·prompt-box·pre 원문)는 그대로 둔다."""
    m = re.match(r'<section\b[^>]*>', chunk)
    if not m:
        return chunk, []
    start = m.end()
    end = chunk.rfind('</section>')
    if end < 0:
        return chunk, []
    inner = chunk[start:end]
    keep, tables = [], []
    for kind, ch in split_chunks(inner):
        if kind == 'element':
            tag, cls, _id, _ds = open_tag_of(ch)
            if tag == 'div' and 'table-wrap' in cls:
                tables.append(ch)
                continue
        keep.append(ch)
    return chunk[:start] + ''.join(keep) + chunk[end:], tables


# ──────────────────────────────────────────────────────────────
# 페이지 변환
# ──────────────────────────────────────────────────────────────
def master_style_block():
    s = open(MASTER, encoding='utf-8').read()
    m = re.search(r'<style>(.*?)</style>', s, re.S)
    return m.group(1).strip('\n')


def transform(path, master_css, dry=False):
    s = open(path, encoding='utf-8').read()
    if MARK in s:
        return False, 'skip (already uniform)'

    m_st = re.search(r'<style>.*?</style>', s, re.S)
    if not m_st:
        return False, 'NO <style>'
    head_end = s.find('</head>')
    body_zone = s[head_end:]

    pm = re.search(r'<main\b[^>]*>', s)
    if not pm:
        return False, 'NO <main>'
    main_start = pm.start()
    main_end = match_element(s, main_start)
    if not main_end:
        return False, 'NO </main>'

    hm = re.search(r'<header class="masthead">', s)
    masthead = s[hm.start():match_element(s, hm.start())] if hm else ''
    if not masthead:
        return False, 'NO masthead'

    fm = re.search(r'<footer>', s)
    footer_start = fm.start()
    footer_end = match_element(s, footer_start)
    footer = s[footer_start:footer_end]

    ab = re.search(r'<!--\s*relook-v2:ad-bottom\s*-->.*?<!--\s*/relook-v2:ad-bottom\s*-->', s, re.S)
    if not ab:
        return False, 'NO ad-bottom'
    ad_bottom = ab.group(0)
    if not (main_end <= ab.start() < footer_start):
        return False, 'ad-bottom not between main/footer'
    tail = s[footer_end:]

    main_html = s[main_start:main_end]
    # main 안의 모든 것
    inner_start = main_html.find('>') + 1
    inner_end = main_html.rfind('</main>')
    main_inner = main_html[inner_start:inner_end]

    # ── 갤러리(visual) ──────────────────────────────────────
    vs = find_section(main_inner, 'visual')
    if not vs:
        return False, 'NO section.visual'
    vseg = main_inner[vs[0]:vs[1]]
    vinner = vseg[vseg.find('>') + 1:vseg.rfind('</section>')]
    figure = cutstrip = light_card = visual_note = None
    v_extra = []
    for kind, ch in split_chunks(vinner):
        if kind == 'comment':
            continue
        if kind == 'text':
            if ch.strip():
                return False, 'stray text in visual: %r' % ch[:40]
            continue
        tag, cls, _id, _ds = open_tag_of(ch)
        if tag == 'figure' and 'hero' in cls:
            figure = ch
        elif tag == 'div' and 'cutstrip' in cls:
            cutstrip = ch
        elif tag == 'div' and 'light-card' in cls:
            light_card = ch
        elif tag == 'p' and 'visual-note' in cls:
            visual_note = ch
        else:
            v_extra.append(ch)
    if not figure:
        return False, 'NO figure.hero'

    # ── detail 이하 전체를 하나의 스트림으로 (PRM-003 은 </section> 위치가 어긋나
    #    video-modules 섹션이 detail 바깥에 있으므로 main 전체를 최상위에서 훑는다) ──
    stream = []
    has_detail = False
    for kind, ch in split_chunks(main_inner):
        if kind == 'element':
            tag, cls, _id, _ds = open_tag_of(ch)
            if tag == 'section' and 'detail' in cls:
                has_detail = True
                inner = ch[ch.find('>') + 1:ch.rfind('</section>')]
                stream.extend(split_chunks(inner))
                continue
            if tag == 'section' and 'visual' in cls:
                continue
        stream.append((kind, ch))
    if not has_detail:
        return False, 'NO section.detail'

    ad_gallery = None
    mag = re.search(r'<!--\s*relook-v2:ad-after-gallery\s*-->.*?<!--\s*/relook-v2:ad-after-gallery\s*-->',
                    main_inner, re.S)
    if mag:
        ad_gallery = mag.group(0)
    if not ad_gallery:
        return False, 'NO ad-after-gallery'

    eyebrow = h1 = lede = tags = specs = None
    prompts, video, legacy_videos, legacy = [], [], [], []
    pending = ''
    chunks = stream
    for idx, (kind, ch) in enumerate(chunks):
        if kind == 'comment' and ('──' in ch):
            continue  # 구형 레이아웃 라벨 주석 (─── 좌: 4컷 갤러리 ───)
        if kind == 'element':
            _t, _c, _i, _ds = open_tag_of(ch)
            if _t == 'div' and 'ad-slot' in _c and _ds == 'detail-after-gallery':
                continue  # ad-after-gallery 는 위에서 이미 회수
        if kind == 'text':
            if ch.strip():
                return False, 'stray text in detail: %r' % ch[:60]
            continue
        if kind == 'comment':
            if 'relook-v2:' in ch and ch.lstrip().startswith('<!-- /'):
                # 닫는 마커 코멘트는 직전 청크에 붙인다
                if legacy_videos and idx and 'legacy-videos' in ch:
                    legacy_videos[-1] = legacy_videos[-1] + '\n' + ch
                elif video and 'video-modules' in ch:
                    video[-1] = video[-1] + '\n' + ch
                elif prompts:
                    prompts[-1] = prompts[-1] + '\n' + ch
                else:
                    pending += ch
                continue
            pending += ch + '\n'
            continue

        tag, cls, cid, dslot = open_tag_of(ch)
        text = pending + ch
        pending = ''

        if tag == 'div' and 'ad-slot' in cls:
            continue  # 남은 슬롯(after-copy)은 프롬프트 블록 안에 원래 위치로 존재
        if tag == 'p' and 'eyebrow' in cls:
            eyebrow = text
            continue
        if tag == 'h1':
            h1 = text
            continue
        if tag == 'p' and 'lede' in cls:
            lede = text
            legacy.append(text)
            continue
        if tag == 'ul' and 'tags' in cls:
            tags = text
            continue
        if tag == 'div' and 'specs' in cls:
            specs = text
            legacy.append(text)
            continue
        if tag == 'div' and 'linkbox' in cls:
            legacy.append(text)
            continue
        if tag == 'section' and 'relook-video-modules' in cls:
            video.append(text)
            continue
        if tag == 'details' and 'legacy-videos' in cls:
            legacy_videos.append(text)
            continue
        if tag == 'section' and 'block' in cls:
            pres = set(re.findall(r'<pre[^>]*\sid="([^"]+)"', ch))
            if pres & PROMPT_IDS:
                prompts.append(text)
            else:
                legacy.append(text)
            continue
        # section.shop · div.series-strip · 그 밖의 메모 블록
        legacy.append(text)

    if pending.strip():
        legacy.append(pending)

    if not (eyebrow and h1 and lede and tags and specs):
        return False, 'missing hero parts: eyebrow=%s h1=%s lede=%s tags=%s specs=%s' % (
            bool(eyebrow), bool(h1), bool(lede), bool(tags), bool(specs))
    if not prompts:
        return False, 'NO prompt block'
    if len(video) != 1:
        return False, 'video-modules count %d' % len(video)

    # ── 프롬프트 블록 안의 3열 표는 legacy 로 ──────────────
    tables_out = []
    for i, pch in enumerate(prompts):
        newp, tb = split_prompt_tables(pch)
        prompts[i] = newp
        tables_out.extend(tb)

    # ── 원문 추출 ───────────────────────────────────────────
    chip, date, extras = parse_eyebrow(eyebrow)
    prm = chip
    dts = parse_specs(specs)
    prompt_base = ''
    for pch in prompts:
        mm = re.search(r'<pre[^>]*id="prompt-base"[^>]*>(.*?)</pre>', pch, re.S)
        if mm:
            prompt_base = mm.group(1)
            break

    ratio_chip = build_ratio(dts, s)
    lens_chip = build_lens(dts, prm, prompt_base)
    light_chip = build_light(dts, prm, light_card)

    concept = build_concept(lede)

    # 강의 포인트 01~03 — 기존 '강의·활용 포인트' ol.points 첫 3줄을 한 줄로 압축
    all_legacy_text = '\n'.join(legacy)
    items = find_points_items(all_legacy_text) or find_points_items('\n'.join(prompts))
    if len(items) < 3:
        return False, 'points items %d < 3' % len(items)
    keypoints = [condense_point(x) for x in items[:3]]

    # ── 새 main 조립 ───────────────────────────────────────
    hero_media_parts = [figure]
    if cutstrip:
        hero_media_parts.append(cutstrip)
    hero_media_parts += v_extra
    if visual_note:
        hero_media_parts.append(visual_note)

    badge = ('<p class="badge"><span class="chip">%s</span> <span>%s</span> '
             '<span>·</span> <span>%s</span></p>'
             % (esc(chip), esc(date), esc(' · '.join(extras))))

    specchips = ('          <dl class="specchips">\n'
                 '            <div><dt>비율</dt><dd>%s</dd></div>\n'
                 '            <div><dt>렌즈</dt><dd>%s</dd></div>\n'
                 '            <div><dt>조명</dt><dd>%s</dd></div>\n'
                 '          </dl>'
                 % (esc(ratio_chip), esc(lens_chip), esc(light_chip)))

    kp_html = '\n'.join('          <li>%s</li>' % k for k in keypoints)

    legacy_all = ((([light_card] if light_card else [])) + legacy + tables_out)

    parts = []
    parts.append('    <!-- %s — PRM-070 마스터 구조 -->' % MARK)
    parts.append('')
    parts.append('    <!-- ═══════════ 1. 히어로 — 사진 + 한눈에 요약 ═══════════ -->')
    parts.append('    <section class="hero-block" aria-label="히어로">')
    parts.append('      <div class="hero-grid">')
    parts.append('        <div class="hero-media">')
    parts.append('\n'.join(hero_media_parts))
    parts.append('        </div>')
    parts.append('')
    parts.append('        <div class="hero-info">')
    parts.append('          ' + badge)
    parts.append('          ' + h1.strip())
    parts.append('          <p class="concept">%s</p>' % esc(concept))
    parts.append(tags.strip())
    parts.append(specchips)
    parts.append('        </div>')
    parts.append('      </div>')
    parts.append('    </section>')
    parts.append('')
    parts.append('    ' + ad_gallery)
    parts.append('')
    parts.append('    <!-- ═══════════ 2. 강의 포인트 ═══════════ -->')
    parts.append('    <section class="block" id="lecture-points" aria-label="강의 포인트">')
    parts.append('      <div class="block-head">')
    parts.append('        <div>')
    parts.append('          <p class="label">Key Points</p>')
    parts.append('          <h2>강의 포인트</h2>')
    parts.append('        </div>')
    parts.append('      </div>')
    parts.append('      <div class="card points-card">')
    parts.append('        <ol class="points">')
    parts.append(kp_html)
    parts.append('        </ol>')
    parts.append('      </div>')
    parts.append('    </section>')
    parts.append('')
    parts.append('    <!-- ═══════════ 3. 이미지 프롬프트 복사 ═══════════ -->')
    parts.append('\n\n'.join(prompts))
    parts.append('')
    parts.append('    <!-- ═══════════ 4. 공통 영상 프롬프트 2모듈 ═══════════ -->')
    parts.append(video[0])
    if legacy_videos:
        parts.append('    <!-- ═══════════ 5. 기존 컷별 영상 프롬프트 (참고용 접이식) ═══════════ -->')
        parts.append('\n'.join(legacy_videos))
    parts.append('')
    parts.append('    <!-- ═══════════ 6. 상세 메모 · 조명 노트 (참고용 접이식) ═══════════ -->')
    parts.append('    <details class="legacy-notes" id="legacy-notes">')
    parts.append('      <summary>상세 메모·조명 노트 보기 (참고용)</summary>')
    parts.append('      <div class="notes-body">')
    parts.append('\n\n'.join(legacy_all))
    parts.append('      </div>')
    parts.append('    </details>')

    new_main = '\n'.join(parts)

    # ── <style> 교체 ───────────────────────────────────────
    extra_css = RATIO_CSS_OVERRIDE.get(prm, '')
    css = master_css
    if extra_css:
        css += '\n\n  /* 페이지별 보정 */\n  ' + extra_css
    new_style = '<style>\n' + css + '\n</style>'

    new_head = s[:m_st.start()] + new_style + s[m_st.end():head_end] + '</head>'

    new_body = ('<body>\n<div class="page">\n\n  ' + masthead
                + '\n\n  <main>\n' + new_main + '\n  </main>\n\n'
                + ad_bottom + '\n\n' + footer + tail)

    out = new_head + '\n' + new_body

    if not dry:
        with open(path, 'w', encoding='utf-8') as fh:
            fh.write(out)
    return True, 'ok'


def main():
    dry = '--dry-run' in sys.argv
    files = sorted(glob.glob('2026*.html'))
    files = [f for f in files if f != MASTER]
    master_css = master_style_block()
    changed = skipped = 0
    fails = []
    for f in files:
        ok, msg = transform(f, master_css, dry=dry)
        if ok:
            changed += 1
        elif msg.startswith('skip'):
            skipped += 1
        else:
            fails.append((f, msg))
    print('대상 %d편 · 변환 %d · 이미 통일 %d · 실패 %d' % (len(files), changed, skipped, len(fails)))
    for f, msg in fails:
        print('  ✗ %s — %s' % (f, msg))
    if fails:
        sys.exit(1)


if __name__ == '__main__':
    main()
