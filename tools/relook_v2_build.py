#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
re:look v2 공통 인프라 빌드 (멱등 · 재실행해도 중복 삽입 0건)

  1) data/prompts.json  — index.html 카드(65편) 파싱 → 최신순 JSON 배열
  2) 상세 페이지(2026*.html) 전체 안전 업그레이드
       - relook-v2.css · site-config.js · video-modules.js 연결
       - 광고 슬롯 3개(detail-after-gallery / detail-after-copy / detail-bottom)
       - 공통 영상 2모듈 블록(.relook-video-modules + data-video-vars)
       - 기존 컷별 영상 프롬프트 섹션을 <details class="legacy-videos">로 접기(원문 보존)
  3) 서브 페이지(guides/about/privacy/sitemap/trendy-shorts/trendy-short-*) 조용한 연결
       - relook-v2.css · site-config.js · 광고 슬롯 1개(푸터 직전)
  4) index.html v2 개편
       - data/prompts.json fetch → 초기 12개 렌더 + 더 보기 + 검색·필터 연동
       - 광고 슬롯 home-top / home-infeed / home-bottom
       - noscript 전체 링크 목록(fallback)

사용:  cd gh-prompt-archive && python3 tools/relook_v2_build.py
"""
import glob
import html as htmllib
import json
import os
import re
import sys

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

FORBIDDEN = ['성현님', '성현', '아라', '픽스', '오늘 주신']


# ──────────────────────────────────────────────────────────────
# 공통 유틸
# ──────────────────────────────────────────────────────────────
def clean(x):
    return re.sub(r'\s+', ' ', x or '').strip()


def strip_tags(x):
    return clean(htmllib.unescape(re.sub(r'<[^>]+>', ' ', x or '')))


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
        return cut[:idx].rstrip(' ,;')
    idx = cut.rfind(' ')
    return cut[:idx].rstrip(' ,;') + '…'


def find_section_bounds(s, h2_idx):
    """h2_idx 를 품은 가장 가까운 <section ...> ... </section> 의 (start, end) 반환."""
    sec_start = s.rfind('<section', 0, h2_idx + 8)
    if sec_start < 0:
        return None
    tag_end = s.find('>', sec_start)
    depth = 1
    pos = tag_end + 1
    while depth > 0:
        m = re.compile(r'<section\b|</section>').search(s, pos)
        if not m:
            return None
        if m.group(0) == '</section>':
            depth -= 1
            if depth == 0:
                return (sec_start, m.end())
        else:
            depth += 1
        pos = m.end()
    return None


def find_h2(s, must_have, body_start=None, body_end=None):
    """must_have 의 모든 문자열을 포함하는 첫 <h2> 위치 목록."""
    seg_start = body_start if body_start is not None else 0
    seg_end = body_end if body_end is not None else len(s)
    res = []
    for m in re.finditer(r'<h2[^>]*>(.*?)</h2>', s[seg_start:seg_end], re.S):
        text = strip_tags(m.group(1))
        if all(k in text for k in must_have):
            res.append((seg_start + m.start(), text))
    return res


# ──────────────────────────────────────────────────────────────
# 1) index.html 카드 파싱 → data/prompts.json
# ──────────────────────────────────────────────────────────────
CARD_RE = re.compile(
    r'<a class="card" href="([^"]+)"\s+data-cat="([^"]*)" data-age="([^"]*)" data-key="([^"]*)">(.*?)</a>',
    re.S)


def parse_cards(index_html):
    cards = []
    for href, cat, age, key, inner in CARD_RE.findall(index_html):
        prm = re.search(r'<span class="prm">([^<]+)</span>', inner)
        agel = re.search(r'<span class="age-badge">([^<]+)</span>', inner)
        cut = re.search(r'<span class="cut-badge">([^<]+)</span>', inner)
        img = re.search(r'<img src="([^"]+)" alt="([^"]*)"', inner)
        kick = re.search(r'<p class="card-kicker">(.*?)</p>', inner, re.S)
        h2 = re.search(r'<h2>(.*?)</h2>', inner, re.S)
        tags = [strip_tags(t) for t in re.findall(r'<li>(.*?)</li>', inner, re.S)]
        cid = prm.group(1).strip() if prm else ''
        num = int(re.sub(r'\D', '', cid) or 0)
        url = href[2:] if href.startswith('./') else href
        date = ''
        mdate = re.match(r'(\d{4})(\d{2})(\d{2})', os.path.basename(url))
        if mdate:
            date = '%s-%s-%s' % mdate.groups()
        cards.append({
            'id': cid, 'num': num,
            'title': strip_tags(h2.group(1)) if h2 else '',
            'kicker': strip_tags(kick.group(1)) if kick else '',
            'date': date,
            'category': cat.strip(),
            'age': age.strip(),
            'ageLabel': strip_tags(agel.group(1)) if agel else '',
            'cutBadge': strip_tags(cut.group(1)) if cut else '',
            'url': url,
            'thumb': (img.group(1)[2:] if img and img.group(1).startswith('./') else (img.group(1) if img else '')),
            'alt': strip_tags(img.group(2)) if img else '',
            'tags': tags,
            'key': key.replace('픽스', '확정'),
        })
    return cards


def detail_page_summary(fname):
    s = open(fname, encoding='utf-8').read()
    lede = ''
    for cls in ('lede', 'concept'):
        m = re.search(r'<p class="%s">(.*?)</p>' % cls, s, re.S)
        if m:
            lede = clean(htmllib.unescape(re.sub(r'<[^>]+>', '', m.group(1))))
            break
    if not lede:
        og = re.search(r'<meta property="og:description" content="([^"]*)"', s)
        lede = strip_tags(og.group(1)) if og else ''
    # 첫 문장 위주로 다듬기
    first = re.split(r'(?<=[.!?])\s+', lede)
    out = first[0] if first else lede
    if len(out) < 60 and len(first) > 1:
        out = out + ' ' + first[1]
    return shorten(out, 160)


def build_prompts_json():
    index_path = os.path.join(BASE, 'index.html')
    src = open(index_path, encoding='utf-8').read()
    cards = parse_cards(src)
    existing_json = os.path.join(BASE, 'data', 'prompts.json')
    if not cards and os.path.exists(existing_json):
        # v2 index.html 재실행 — 기존 JSON 유지
        return json.load(open(existing_json, encoding='utf-8')), 'reused'
    items = []
    for c in cards:
        detail = os.path.join(BASE, c['url'])
        summary = detail_page_summary(detail) if os.path.exists(detail) else ''
        items.append({
            'id': c['id'], 'num': c['num'], 'title': c['title'], 'kicker': c['kicker'],
            'date': c['date'], 'category': c['category'], 'age': c['age'], 'ageLabel': c['ageLabel'],
            'cutBadge': c['cutBadge'], 'url': c['url'], 'thumb': c['thumb'], 'alt': c['alt'],
            'tags': c['tags'], 'summary': summary, 'key': c['key'],
        })
    items.sort(key=lambda x: (-x['num'], x['url']))
    os.makedirs(os.path.join(BASE, 'data'), exist_ok=True)
    with open(existing_json, 'w', encoding='utf-8') as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
        f.write('\n')
    return items, 'parsed %d cards' % len(cards)


# ──────────────────────────────────────────────────────────────
# 2) 영상 변수(outfit/setting/prop/mood) 추출
# ──────────────────────────────────────────────────────────────
LABEL_RE = r'(?:OUTFIT|WARDROBE|Wardrobe|Outfit|SETTING|Setting|LIGHT|LIGHTING|Light|Lighting|HAIR|Hair|PROPORTIONS|SUBJECT|SKIN AND FOCUS|CAMERA|Camera|Figure|MAKEUP|Makeup|EXPRESSION|Expression|COMPOSITION|Composition|FRAMING|Framing|BACKGROUND|Background)'

PLACE_WORDS = ['street', 'road', 'cafe', 'gallery', 'lobby', 'station', 'airport', 'parking', 'terrace',
               'corridor', 'shop', 'store', 'arcade', 'alley', 'sidewalk', 'building', 'room', 'conservatory',
               'studio', 'gym', 'bakery', 'bookshop', 'library', 'campus', 'walkway', 'hanok', 'courtyard',
               'bridge', 'overpass', 'laundromat', 'shelter', 'pavilion', 'showroom', 'hall', 'concourse',
               'pavement', 'crosswalk', 'plaza', 'forecourt', 'floor', 'wall', 'window', 'counter', 'path',
               'riverside', 'rooftop', 'aisle', 'passage', 'entrance', 'exit', 'curb', 'bus stop', 'subway',
               'market', 'tunnel', 'park', 'stair', 'balcony', 'atrium', 'street']

CLOTH_WORDS = ['jacket', 'coat', 'knit', 'skirt', 'boots', 'boot', 'cardigan', 'sweater', 'top', 'pants',
               'jeans', 'dress', 'blazer', 'vest', 'hoodie', 'sneakers', 'loafers', 'heels', 'muffler',
               'scarf', 'tights', 'stockings', 'shorts', 'tee', 'shirt', 'turtleneck', 'camisole', 'fleece',
               'padding', 'puffer', 'tweed', 'denim', 'bouclé', 'bustier', 'jumper', 'pullover', 'overalls',
               'jumpsuit', 'trousers', 'slacks', 'socks', 'pumps', 'booties', 'earrings', 'necklace', 'cuffs',
               'hem', 'collar', 'zipper', 'sleeve']

BAG_WORDS = ['shoulder bag', 'handbag', 'tote bag', 'tote', 'duffel', 'backpack', 'clutch', 'mini bag', 'bag']

MOOD_KO = [
    ('시크', 'cool and chic'), ('도도', 'aloof and poised'), ('청순', 'innocent and pure'),
    ('우아', 'elegant and upscale'), ('고급', 'upscale and refined'), ('발랄', 'bright and bubbly'),
    ('상큼', 'fresh and sweet'), ('다정', 'soft and warm'), ('부드러', 'gentle and easy'),
    ('몽환', 'dreamy'), ('장난', 'playful'), ('수줍', 'shy and sweet'), ('자신감', 'self-assured'),
    ('강렬', 'striking'), ('차분', 'calm and composed'), ('씩씩', 'spirited'), ('귀여', 'cute and lively'),
    ('싱그러', 'fresh'), ('나른', 'languid'), ('걸크러시', 'girl-crush'), ('러블리', 'lovely and sweet'),
    ('여리', 'delicate'),
]
CAT_MOOD = {
    '스트릿·힙합': 'cool street attitude — direct gaze, relaxed swagger',
    '룩북': 'soft editorial calm — easy elegance, gentle expression',
    '오피스룩': 'polished office chic — composed gaze, quiet confidence',
    '홈웨어': 'relaxed cozy warmth — soft eyes, easy smile',
    '프레피룩': 'neat preppy poise — bright eyes, sweet composure',
    '야외셀카': 'playful everyday charm — lively eyes, candid smile',
    '20대코디': 'fresh girlfriend-next-door warmth — bright eyes, gentle smile',
}

OVERRIDES = {
    'PRM-070': {
        'outfit': 'matte black cropped leather biker jacket worn open with no belt, charcoal gray square-neck cropped fine-rib knit top, black high-waisted tailored mini shorts, black suede knee-high boots with 5-6cm block heels, and a black leather mini shoulder bag with a silver chain strap resting strictly on her right shoulder outside her thigh',
        'prop': 'minimal black leather mini shoulder bag with a silver chain strap, resting strictly on her right shoulder outside her thigh — never between her legs',
    },
    'PRM-039': {
        'outfit': 'an ivory fine-ribbed cropped knit inner layer under a dusty rose pink cable-knit V-neck vest buttoned at the high hip, an ivory boa fleece collarless cardigan worn fully open over both as the outer layer, warm light beige straight wool trousers and beige suede ankle boots with a 5 cm block heel',
    },
    'PRM-012': {
        'setting': "a bright window-side corner with sheer white curtains and a soft muted blue-gray backdrop, large diffused window light from the front-right",
    },
    'PRM-014': {
        'setting': 'a quiet Anguk-dong alley on a low winter afternoon — worn stone paving, long soft shadows, dry fallen leaves and a blurred white gallery wall with a small wooden door behind her',
    },
    'PRM-005': {
        'setting': 'the Han River riverside path in Seoul at golden hour — a paved path, low metal railing, softly blurred joggers and a bridge in warm haze, orange-to-cool-blue gradient sky',
    },
    'PRM-048': {
        'setting': 'a quiet independent-bookstore lounge corner — a pale oak reading table, low wooden shelves of books, a cream plaster wall, terrazzo floor and bare winter branches beyond tall street-facing windows',
    },
    'PRM-025': {
        'prop': 'a small structured cognac leather handbag with one short arched top handle and one plain brushed gold clasp',
    },
}


def _labelled_block(t, names):
    for nm in names:
        m = re.search(r'(?:^|[\n.])?\s*\b' + nm + r'\s*:\s*', t)
        if not m:
            continue
        rest = t[m.end():]
        nxt = re.search(r'(?:^|\n|\s{2,})' + LABEL_RE + r'\s*:', rest)
        if nxt:
            rest = rest[:nxt.start()]
        else:
            blank = re.search(r'\n\s*\n', rest)
            if blank:
                rest = rest[:blank.start()]
        return clean(rest)
    return None


def _sentences(t):
    return [p for p in re.split(r'(?<=[.!?])\s+', clean(t)) if p.strip()]


def _clothes_score(s):
    low = s.lower()
    return sum(1 for w in set(CLOTH_WORDS) if w in low)


def _strip_outfit_lead(s):
    s = clean(s)
    s = re.sub(r'^(?:she is dressed in|she wears|she is wearing|dressed in|wearing|wears)\s+', '', s, flags=re.I)
    s = re.sub(r'^(?:outfit[^:]{0,70}:\s*)', '', s, flags=re.I)
    s = s.strip(' ,;')
    return (s[0].upper() + s[1:]) if s else s


def get_outfit(t):
    b = _labelled_block(t, ['OUTFIT', 'Outfit', 'WARDROBE', 'Wardrobe'])
    if b and len(b) > 40 and _clothes_score(b) >= 2:
        return _strip_outfit_lead(b)
    m = re.search(r'\bOutfit\b[^.:\n]{0,70}:\s*', t)
    if m and _clothes_score(t[m.end():m.end() + 400]) >= 2:
        rest = t[m.end():]
        blank = re.search(r'\n\s*\n', rest)
        seg = rest[:blank.start()] if blank else rest[:600]
        return _strip_outfit_lead(seg)
    for pat, minscore in [(r'(?:she is dressed in|dressed in)\s+', 1),
                          (r'(?:she wears|she is wearing|wearing|wears)\s+', 2)]:
        for m in re.finditer(pat, t, re.I):
            rest = t[m.end():]
            end = re.search(r'\.\s|\.$|\n', rest)
            seg = rest[:end.start() + 1] if end else rest[:520]
            if _clothes_score(seg) < minscore:
                continue
            tail = rest[len(seg):].lstrip()
            m2 = re.match(r'((?:Underneath|Under it|Under the|Paired with|Pairing|Topped with|Finished with|Around her neck|On her feet|Below|On her feet)[^\.]{10,220}\.)', tail, re.I)
            if m2:
                seg = seg + ' ' + m2.group(1)
            return _strip_outfit_lead(seg)
    best, bs = None, 0
    for s in _sentences(t):
        sc = _clothes_score(s)
        if sc > bs:
            bs, best = sc, s
    if best and bs >= 3:
        return _strip_outfit_lead(best)
    return None


def _bad_setting_start(s):
    return bool(re.match(
        r'^(?:the )?(?:light|lighting|morning|early|bright|soft|natural|warm|cool|dawn|daylight|sun|sunlight|golden|raw candid|raw|vertical|photorealistic|a \d\d-year)',
        s.strip(), re.I))


def get_setting(t):
    for nm in ['SETTING', 'Setting', 'BACKGROUND', 'Background']:
        b = _labelled_block(t, [nm])
        if b and len(b) > 40:
            return clean(re.sub(r'^(?:The (?:space|room|set|setting|scene) is|The (?:space|room))\s*:?\s*', '', b, flags=re.I))
    m = re.search(r'\bThe (?:set|setting|scene|space|room)(?: is)?\s*:\s*', t)
    if not m:
        m = re.search(r'\bThe (?:set|setting|scene) is\s+', t)
    if m:
        rest = t[m.end():]
        end = re.search(r'\.\s|\.$|\n', rest)
        return clean(rest[:end.start() + 1] if end else rest[:400])
    for m in re.finditer(r'\b(?:standing|stands|sitting|sits|seated|walking|walks|leaning|leans|posing|posed|waiting|waits)\s+(?:in|on|at|inside|outside|beside|near|by|in front of|against|under|along|behind)\s+(.{12,200}?)(?:,\s*(?:framed|shot|looking|with|her|holding|one|both|camera|head|chin|eyes|face|body|hands|the camera)\b|\.\s|\.$)', t):
        seg = clean(m.group(0))
        if sum(1 for w in PLACE_WORDS if w in seg.lower()) >= 1:
            return seg
    cands = []
    for m in re.finditer(r'(?:\b(?:in|on|at|inside|outside|in front of|beside|near|along|against|across from)|standing (?:in|on|at))\s+((?:a|an|the)\s+[^.,;]{3,90})', t, re.I):
        seg = clean(m.group(1))
        if _bad_setting_start(seg):
            continue
        sc = sum(1 for w in PLACE_WORDS if w in seg.lower())
        if sc >= 1:
            cands.append((sc, seg))
    if cands:
        cands.sort(key=lambda x: -x[0])
        return cands[0][1]
    best, bs = None, 0
    for s in _sentences(t):
        if _bad_setting_start(s) or 'lens' in s.lower():
            continue
        sc = sum(1 for w in PLACE_WORDS if w in s.lower())
        if sc > bs:
            bs, best = sc, s
    if best and bs >= 2:
        return clean(best)
    return None


def get_prop(outfit, t):
    src = outfit or ''
    for m in re.finditer(r'\b(' + '|'.join(BAG_WORDS) + r')\b', src, re.I):
        start = max(src.rfind(',', 0, m.start()), src.rfind('.', 0, m.start()),
                    src.rfind(';', 0, m.start()), 0)
        det = None
        for dm in re.finditer(r'\b(?:a|an|the)\s+', src[max(0, m.start() - 70):m.start()]):
            det = max(0, m.start() - 70) + dm.start()
        if det is not None and det > start:
            start = det
        end_candidates = [i for i in (src.find(',', m.end()), src.find('.', m.end()),
                                      src.find(';', m.end()), src.find('\n', m.end())) if i != -1]
        end = min(end_candidates) if end_candidates else len(src)
        seg = clean(src[start:end]).lstrip(',;. ')
        seg = re.sub(r'^(?:Accessories|Accessory)\s*:\s*', '', seg, flags=re.I)
        if 8 < len(seg) <= 130:
            return seg
    for m in re.finditer(r'\b(carries|carrying|holds|holding|grips|gripping)\s+((?:a|an|the)\s+[^.,;]{3,80})', t, re.I):
        seg = clean(m.group(2))
        if re.search(r'\b(bag|bouquet|flowers|umbrella|cup|book|magazine|phone|ticket|lantern|basket|clutch|duffel|tote)\b', seg, re.I):
            return seg
    return None


def get_mood(cat, fname, text_ko):
    bits = []
    for ko, en in MOOD_KO:
        if ko in text_ko and en not in bits:
            bits.append(en)
            if len(bits) == 2:
                break
    base = CAT_MOOD.get(cat, 'natural, composed on-camera presence')
    mood = (', '.join(bits) + ' — ' + base) if bits else base
    if '새벽' in fname:
        mood += ', late-night hush'
    elif '아침' in fname:
        mood += ', bright morning freshness'
    return mood


def extract_video_vars(fname, card):
    s = open(fname, encoding='utf-8').read()
    m = re.search(r'<pre id="prompt-base"[^>]*>(.*?)</pre>', s, re.S)
    t = htmllib.unescape(m.group(1)) if m else ''
    title = htmllib.unescape(re.search(r'<title>(.*?)</title>', s, re.S).group(1))
    lede = re.search(r'<p class="lede">(.*?)</p>', s, re.S)
    lede = htmllib.unescape(re.sub(r'<[^>]+>', '', lede.group(1))) if lede else ''
    prm = re.search(r'(PRM-\d+)', title).group(1)
    cat = card.get('category', '') if card else ''
    outfit = get_outfit(t)
    setting = get_setting(t)
    prop = get_prop(outfit, t)
    ov = OVERRIDES.get(prm, {})
    outfit = ov.get('outfit', outfit)
    setting = ov.get('setting', setting)
    prop = ov.get('prop', prop)
    mood = ov.get('mood', get_mood(cat, fname, title + ' ' + lede[:500]))

    out = shorten(outfit or '', 300)
    out = re.sub(r'^She wears\s+', '', out)
    out = out[0].upper() + out[1:] if out else out
    st = shorten(setting or '', 240)
    st = re.sub(r'\s*,\s*(framed|shot)\b.*$', '', st).rstrip(' ,;.')
    st = re.sub(r'^stands in\s+', 'standing in ', st)
    st = re.sub(r'^The space:\s*', '', st, flags=re.I)
    pp = shorten(prop or '', 130)
    if not out:
        out = 'the exact outfit from the reference image — same garments, colors, fit and accessories'
    if not st:
        st = 'the same place and background as the reference image'
    if not pp:
        pp = 'no extra handheld prop — only the pieces she is already wearing in the reference image'
    return {'outfit': out, 'setting': st, 'prop': pp, 'mood': mood}


# ──────────────────────────────────────────────────────────────
# 3) 상세 페이지 업그레이드
# ──────────────────────────────────────────────────────────────
HEAD_DETAIL = '''<!-- relook-v2:head -->
<link rel="stylesheet" href="./assets/relook-v2.css">
<script defer src="./assets/site-config.js"></script>
<script defer src="./assets/video-modules.js"></script>
<!-- /relook-v2:head -->
'''

HEAD_SUB = '''<!-- relook-v2:head -->
<link rel="stylesheet" href="./assets/relook-v2.css">
<script defer src="./assets/site-config.js"></script>
<!-- /relook-v2:head -->
'''

AD_AFTER_GALLERY = '''<!-- relook-v2:ad-after-gallery -->
<div class="ad-slot" data-slot="detail-after-gallery"></div>
<!-- /relook-v2:ad-after-gallery -->
'''

AD_AFTER_COPY = '''<!-- relook-v2:ad-after-copy -->
        <div class="ad-slot" data-slot="detail-after-copy"></div>
        <!-- /relook-v2:ad-after-copy -->'''

AD_BOTTOM = '''  <!-- relook-v2:ad-bottom -->
  <div class="ad-slot" data-slot="detail-bottom"></div>
  <!-- /relook-v2:ad-bottom -->

'''


def attr_json(obj):
    """JSON 을 작은따옴표 HTML 속성값으로 안전하게."""
    j = json.dumps(obj, ensure_ascii=False)
    j = j.replace('&', '&amp;').replace('<', '\\u003c').replace('>', '\\u003e').replace("'", '&#39;')
    return j


def modules_block(vars_obj):
    aj = attr_json(vars_obj)
    return '''<!-- relook-v2:video-modules -->
      <section class="block relook-video-modules" id="video-modules" data-video-vars='%s' data-vars='%s'>
        <div class="block-head">
          <div>
            <p class="label">Video Prompt Modules</p>
            <h2>공통 영상 프롬프트 2모듈 — 15초 공통 랜덤 점프샷 · 10초 원테이크 여친짤</h2>
            <p class="sub">의상·배경·소품·분위기 <b>변수 4줄</b>만 이 페이지 전용입니다 · 공통 본문은 <code>assets/video-modules.js</code> 한 곳에서 관리해 템플릿을 고치면 전 페이지에 동시에 반영됩니다 · 각 모듈의 <b>프롬프트 복사</b> 버튼으로 바로 붙여넣고, <b>다른 변주 뽑기</b>로 컷 변주를 다시 뽑을 수 있습니다.</p>
          </div>
        </div>
        <noscript><p class="rvm-error">영상 프롬프트 모듈은 JavaScript를 켜면 표시됩니다.</p></noscript>
      </section>
      <!-- /relook-v2:video-modules -->''' % (aj, aj)


def legacy_wrap(original_section, heading_text):
    return '''<!-- relook-v2:legacy-videos -->
      <details class="legacy-videos">
        <summary>기존 컷별 영상 프롬프트 보기 (참고용) — %s</summary>
%s
      </details>
      <!-- /relook-v2:legacy-videos -->''' % (clean(heading_text), original_section.rstrip('\n'))


def upgrade_detail(fname, card):
    s = open(fname, encoding='utf-8').read()
    orig = s
    prm = re.search(r'(PRM-\d+)', s).group(1)

    # (1) head
    if 'relook-v2:head' not in s:
        assert '</head>' in s, fname
        s = s.replace('</head>', HEAD_DETAIL + '</head>', 1)

    # (2) detail-after-gallery
    if 'relook-v2:ad-after-gallery' not in s:
        if '<section class="detail">' in s:
            s = s.replace('<section class="detail">',
                          '<section class="detail">\n      ' + AD_AFTER_GALLERY.strip('\n'), 1)
        else:
            # PRM-070 계열 — 히어로/갤러리 섹션 직후
            hm = re.search(r'<section[^>]*(?:hero-block|visual)[^>]*>', s)
            if hm:
                bounds = find_section_bounds(s, hm.start())
                if bounds:
                    pos = bounds[1]
                    s = s[:pos] + '\n\n    ' + AD_AFTER_GALLERY.strip('\n') + s[pos:]
            else:
                # 마지막 fallback: <main ...> 직후
                mm = re.search(r'<main[^>]*>', s)
                if mm:
                    s = s[:mm.end()] + '\n    ' + AD_AFTER_GALLERY.strip('\n') + s[mm.end():]

    # (3) detail-after-copy — 첫 이미지 프롬프트(prompt-base) 블록 직후
    if 'relook-v2:ad-after-copy' not in s:
        pb = s.find('id="prompt-base"')
        if pb > 0:
            pre_end = s.find('</pre>', pb)
            box_end = s.find('</div>', pre_end)
            if box_end > 0:
                pos = box_end + len('</div>')
                s = s[:pos] + '\n\n' + AD_AFTER_COPY + s[pos:]

    # (4) 영상 모듈 + 레거시 접기
    if 'relook-v2:video-modules' not in s:
        vvars = extract_video_vars(fname, card)
        block = modules_block(vvars)
        # body 범위
        bstart = s.find('<body')
        vid_h2 = find_h2(s, ['영상', '프롬프트'], bstart if bstart >= 0 else 0)
        if vid_h2:
            h2_pos, h2_text = vid_h2[0]
            bounds = find_section_bounds(s, h2_pos)
            sec_start, sec_end = bounds
            orig_sec = s[sec_start:sec_end]
            # 원래 들여쓰기 유지
            legacy = legacy_wrap(orig_sec, h2_text)
            s = s[:sec_start] + block + '\n\n      ' + legacy + s[sec_end:]
        else:
            lec_h2 = find_h2(s, ['강의'], bstart if bstart >= 0 else 0)
            if lec_h2:
                bounds = find_section_bounds(s, lec_h2[0][0])
                pos = bounds[0]
                indent = '      '
                line_start = s.rfind('\n', 0, pos) + 1
                indent = s[line_start:pos]
                s = s[:pos] + block + '\n\n' + indent + s[pos:]
            else:
                # 최후 fallback: </main> 직전
                pos = s.rfind('</main>')
                s = s[:pos] + block + '\n\n  ' + s[pos:]

    # (5) detail-bottom — 푸터 직전
    if 'relook-v2:ad-bottom' not in s:
        fm = re.search(r'<footer\b', s)
        if fm:
            s = s[:fm.start()] + AD_BOTTOM + s[fm.start():]

    # (6) 공개 문체 — 기존 5편 산문의 내부 용어 '픽스'를 '확정'으로 정리 (프롬프트 원문 제외)
    if '픽스' in s:
        s = s.replace('기준 컷(픽스)으로 확정했고', '기준 컷으로 확정했고')
        s = s.replace('픽스', '확정')

    if s != orig:
        open(fname, 'w', encoding='utf-8').write(s)
        return True
    return False


# ──────────────────────────────────────────────────────────────
# 4) 서브 페이지 조용한 연결
# ──────────────────────────────────────────────────────────────
def upgrade_other(fname, slot):
    s = open(fname, encoding='utf-8').read()
    orig = s
    if 'relook-v2:head' not in s:
        if '</head>' in s:
            s = s.replace('</head>', HEAD_SUB + '</head>', 1)
    if 'relook-v2:ad-bottom' not in s:
        fm = re.search(r'<footer\b', s)
        if fm:
            ad = '  <!-- relook-v2:ad-bottom -->\n  <div class="ad-slot" data-slot="%s"></div>\n  <!-- /relook-v2:ad-bottom -->\n\n' % slot
            s = s[:fm.start()] + ad + s[fm.start():]
    if s != orig:
        open(fname, 'w', encoding='utf-8').write(s)
        return True
    return False


# ──────────────────────────────────────────────────────────────
# 5) index.html v2
# ──────────────────────────────────────────────────────────────
INDEX_HEAD = '''<!-- relook-v2:head -->
<link rel="stylesheet" href="./assets/relook-v2.css">
<script defer src="./assets/site-config.js"></script>
<!-- /relook-v2:head -->
'''

INDEX_SCRIPT = r'''<script>
(function () {
  'use strict';
  var CFG = (window.RELOOK_CONFIG && window.RELOOK_CONFIG.index) || {};
  var PAGE_SIZE = Math.max(1, parseInt(CFG.pageSize, 10) || 12);
  var grid      = document.getElementById('grid');
  var chips     = Array.prototype.slice.call(document.querySelectorAll('#chips .chip'));
  var ageChips  = Array.prototype.slice.call(document.querySelectorAll('#agechips .chip'));
  var q         = document.getElementById('q');
  var empty     = document.getElementById('empty');
  var statusEl  = document.getElementById('listStatus');
  var loadWrap  = document.getElementById('loadmoreWrap');
  var loadBtn   = document.getElementById('loadmore');
  var loadErr   = document.getElementById('loadError');
  var adInfeed  = document.getElementById('adInfeed');
  var state = { cat: 'all', age: 'all', term: '', shown: PAGE_SIZE };
  var items = [];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function matches(it) {
    if (state.cat !== 'all' && it.category !== state.cat) return false;
    if (state.age !== 'all' && it.age !== state.age) return false;
    if (state.term) {
      var hay = [it.id, it.title, it.category, it.kicker, it.ageLabel, (it.tags || []).join(' '), it.summary, it.key].join(' ').toLowerCase();
      if (hay.indexOf(state.term) === -1) return false;
    }
    return true;
  }

  function cardHtml(it) {
    var tags = (it.tags || []).map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('');
    var cut = it.cutBadge ? '<span class="cut-badge">' + esc(it.cutBadge) + '</span>' : '';
    return '<a class="card" href="./' + esc(it.url) + '" data-cat="' + esc(it.category) + '" data-age="' + esc(it.age) + '">' +
      '<div class="thumb">' +
        '<span class="prm">' + esc(it.id) + '</span>' +
        '<span class="age-badge">' + esc(it.ageLabel) + '</span>' + cut +
        '<img src="./' + esc(it.thumb) + '" alt="' + esc(it.alt || it.title) + '" loading="lazy">' +
      '</div>' +
      '<div class="card-body">' +
        '<p class="card-kicker">' + esc(it.kicker) + '</p>' +
        '<h2>' + esc(it.title) + '</h2>' +
        '<ul class="tags">' + tags + '</ul>' +
        '<span class="go">프롬프트 보기 <i>&rarr;</i></span>' +
      '</div>' +
    '</a>';
  }

  function render() {
    var filtered = items.filter(matches);
    var shownItems = filtered.slice(0, state.shown);
    var html = '';
    shownItems.forEach(function (it, idx) {
      html += cardHtml(it);
    });
    grid.innerHTML = html;
    if (adInfeed) {
      var sixth = grid.children[6];
      if (sixth) { grid.insertBefore(adInfeed, sixth); }
      else { grid.appendChild(adInfeed); }
    }
    empty.classList.toggle('is-on', filtered.length === 0 && items.length > 0);
    var filteredNow = state.term || state.cat !== 'all' || state.age !== 'all';
    statusEl.textContent = items.length === 0 ? '' :
      (filteredNow ? '조건에 맞는 프롬프트 ' + filtered.length + '편 · 최신순' : '전체 ' + items.length + '편 · 최신순');
    loadWrap.hidden = filtered.length === 0 || state.shown >= filtered.length;
    loadBtn.textContent = '더 보기 (' + Math.min(state.shown, filtered.length) + ' / ' + filtered.length + ')';
    if (window.RELOOK_ADS && typeof window.RELOOK_ADS.sync === 'function') {
      try { window.RELOOK_ADS.sync(); } catch (e) {}
    }
  }

  function bindGroup(list, key, setValue) {
    list.forEach(function (chip) {
      chip.addEventListener('click', function () {
        setValue(chip.dataset[key]);
        list.forEach(function (c) { c.classList.toggle('is-on', c === chip); });
        state.shown = PAGE_SIZE;
        render();
      });
    });
  }

  function fillFeature(it) {
    var box = document.getElementById('feature');
    if (!box || !it) return;
    box.href = './' + it.url;
    var img = box.querySelector('#featureImg');
    if (img) { img.src = './' + it.thumb; img.alt = it.alt || it.title; }
    box.querySelector('#featureKicker').textContent = it.id + (it.kicker ? ' · ' + it.kicker : '');
    box.querySelector('#featureTitle').textContent = it.title;
    var meta = [];
    if (it.cutBadge) meta.push(it.cutBadge);
    if (it.ageLabel) meta.push(it.ageLabel);
    meta.push((it.key || '').indexOf('실제 판매 상품') >= 0 ? '프롬프트 원문 · 판매 상품 링크' : '프롬프트 원문 · 촬영 설정');
    box.querySelector('#featureMeta').textContent = meta.join(' · ');
    box.hidden = false;
  }

  function fillRange() {
    var nums = items.map(function (it) { return it.num || 0; }).filter(function (n) { return n > 0; });
    var range = document.getElementById('footRange');
    if (range && nums.length) {
      var pad = function (n) { return ('00' + n).slice(-3); };
      range.textContent = 'Prompt Archive · PRM-' + pad(Math.min.apply(null, nums)) + ' ~ PRM-' + pad(Math.max.apply(null, nums));
    }
    var sp = document.getElementById('statPrompts');
    if (sp && items.length) sp.textContent = String(items.length);
  }

  function init() {
    bindGroup(chips, 'cat', function (v) { state.cat = v; });
    bindGroup(ageChips, 'age', function (v) { state.age = v; });
    q.addEventListener('input', function () {
      state.term = (q.value || '').trim().toLowerCase();
      state.shown = PAGE_SIZE;
      render();
    });
    loadBtn.addEventListener('click', function () {
      state.shown += PAGE_SIZE;
      render();
    });

    fetch('./data/prompts.json', { cache: 'no-cache' })
      .then(function (res) { if (!res.ok) throw new Error('HTTP ' + res.status); return res.json(); })
      .then(function (data) {
        items = Array.isArray(data) ? data.slice().sort(function (a, b) { return (b.num || 0) - (a.num || 0); }) : [];
        if (!items.length) throw new Error('empty');
        fillFeature(items[0]);
        fillRange();
        render();
      })
      .catch(function () {
        loadErr.hidden = false;
        loadErr.innerHTML = '목록을 불러오지 못했습니다. 잠시 후 새로고침하거나 <a href="./sitemap.html">사이트맵</a>에서 전체 프롬프트를 확인해 주세요.';
        statusEl.textContent = '';
        loadWrap.hidden = true;
      });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
</script>'''


def build_index(items):
    path = 'index.html'
    s = open(path, encoding='utf-8').read()

    # head
    if 'relook-v2:head' not in s:
        m = re.search(r'</style>\s*(?=<!-- SEO:START)', s)
        if m:
            s = s[:m.end()] + '\n' + INDEX_HEAD + s[m.end():]
        else:
            s = s.replace('</head>', INDEX_HEAD + '</head>', 1)

    # 검색 placeholder
    s = s.replace('placeholder="제목·태그로 검색 (예: 니트, 스트릿, 20대 초반)"',
                  'placeholder="제목·카테고리·태그·번호 검색 (예: 부츠, 청담, PRM-070)"')

    # 통계 Prompts id
    s = s.replace('<div class="stat"><b>65</b><span>Prompts</span></div>',
                  '<div class="stat"><b id="statPrompts">65</b><span>Prompts</span></div>')

    # main grid 자리 교체 (최초 1회)
    if 'relook-v2:index-main' not in s:
        mstart = s.find('  <main class="grid" id="grid">')
        mend = s.find('  </main>', mstart)
        assert mstart > 0 and mend > 0, 'index main grid not found'
        parts = ['  <!-- relook-v2:index-main -->',
                 '  <div class="ad-slot" data-slot="home-top"></div>',
                 '  <div class="ad-slot" data-slot="home-infeed" id="adInfeed"></div>',
                 '',
                 '  <main class="grid" id="grid" aria-live="polite"></main>',
                 '',
                 '  <p class="list-status" id="listStatus"></p>',
                 '  <p class="empty" id="empty">조건에 맞는 컷이 없습니다. 다른 키워드나 필터로 찾아보세요.</p>',
                 '  <div class="loadmore-wrap" id="loadmoreWrap" hidden>',
                 '    <button class="loadmore-btn" id="loadmore" type="button">더 보기</button>',
                 '  </div>',
                 '  <div class="load-error" id="loadError" hidden></div>',
                 '',
                 '  <noscript>']
        parts.append('    <div class="noscript-list">')
        parts.append('      <p><b>전체 프롬프트 목록</b> — JavaScript 없이도 모든 상세 페이지로 바로 이동할 수 있습니다.</p>')
        parts.append('      <ul>')
        for it in items:
            parts.append('        <li><a href="./%s">%s · %s</a></li>' % (htmllib.escape(it['url'], quote=True), it['id'], htmllib.escape(it['title'])))
        parts.append('      </ul>')
        parts.append('    </div>')
        parts.append('  </noscript>')
        parts.append('  <!-- /relook-v2:index-main -->')
        block = '\n'.join(parts)
        s = s[:mstart] + block + s[mend + len('  </main>'):]

    # home-bottom (푸터 직전)
    if 'relook-v2:index-ad-bottom' not in s:
        fm = re.search(r'  <footer class="foot">', s)
        if fm:
            ad = '  <!-- relook-v2:index-ad-bottom -->\n  <div class="ad-slot" data-slot="home-bottom"></div>\n  <!-- /relook-v2:index-ad-bottom -->\n\n'
            s = s[:fm.start()] + ad + s[fm.start():]

    # 스크립트 교체
    sm = s.rfind('<script>')
    if sm > 0 and 'fetch(\'./data/prompts.json\'' not in s[sm:]:
        em = s.find('</script>', sm)
        s = s[:sm] + INDEX_SCRIPT + s[em + len('</script>'):]

    open(path, 'w', encoding='utf-8').write(s)


# ──────────────────────────────────────────────────────────────
# main
# ──────────────────────────────────────────────────────────────
def main():
    items, how = build_prompts_json()
    print('[prompts.json] %s · %d items' % (how, len(items)))
    by_url = {it['url']: it for it in items}

    detail_files = sorted(glob.glob('2026*.html'))
    changed = 0
    for f in detail_files:
        card = by_url.get(f, {})
        if upgrade_detail(f, card):
            changed += 1
    print('[detail] %d files processed, %d changed' % (len(detail_files), changed))

    subs = ['guides.html', 'about.html', 'privacy.html', 'sitemap.html',
            'trendy-shorts.html'] + sorted(glob.glob('trendy-short-*.html'))
    changed_sub = 0
    for f in subs:
        slot = 'home-bottom' if f == 'trendy-shorts.html' else 'detail-bottom'
        if upgrade_other(f, slot):
            changed_sub += 1
    print('[sub] %d files processed, %d changed' % (len(subs), changed_sub))

    build_index(items)
    print('[index] rebuilt (v2)')
    print('done.')


if __name__ == '__main__':
    main()
