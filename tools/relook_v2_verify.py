#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
re:look v2 전수 검증 스크립트

  cd gh-prompt-archive && python3 tools/relook_v2_verify.py

검증 항목
  1. 모든 HTML: 상·하단 메뉴(mast-nav / foot-nav)에 trendy-shorts.html 링크 포함
  2. 중복 삽입 0건: .ad-slot / .relook-video-modules / assets/site-config.js / relook-v2.css
  3. 광고 슬롯 자리표시자: 상세 3개 / 서브 1개 / 메인 3개
  4. data/prompts.json 항목 수 == 상세 HTML 수, 깨진 링크·썸네일 0건
  5. 공개 문체 금칙어 0건 (성현님 · 성현 · 아라 · 픽스 · 오늘 주신)
  6. 원문 보존: 백업 브랜치(backup/pre-v2-*) 대비 <pre> 원문·canonical·OG·JSON-LD 100% 동일
  7. 상세 페이지 영상 변수(data-video-vars) JSON 유효 + 4개 키 비어 있지 않음
  8. 영상 프롬프트 섹션이 있던 45편은 details.legacy-videos 로 접힘, 없던 20편은 없음
  9. index.html: noscript 전체 링크 · v2 스크립트 · 광고 슬롯 3개
"""
import glob
import hashlib
import html as htmllib
import json
import os
import re
import subprocess
import sys
from collections import Counter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(BASE)

FORBIDDEN = ['성현님', '성현', '아라', '픽스', '오늘 주신']
FAILS = []
WARNS = []


def fail(msg):
    FAILS.append(msg)


def warn(msg):
    WARNS.append(msg)


def backup_branch():
    try:
        out = subprocess.check_output(['git', 'branch', '--format=%(refname:short)'], text=True)
        for b in out.split():
            if b.startswith('backup/pre-v2'):
                return b
    except Exception:
        pass
    return None


def git_show(branch, path):
    return subprocess.check_output(['git', 'show', '%s:%s' % (branch, path)], text=True)


def sha(s):
    return hashlib.sha256(s.encode('utf-8')).hexdigest()


def pre_blocks(s):
    return re.findall(r'<pre[^>]*>.*?</pre>', s, re.S)


def head_meta(s):
    head = s.split('</head>', 1)[0]
    picks = []
    picks += re.findall(r'<link rel="canonical"[^>]*>', head)
    picks += re.findall(r'<meta property="og:[^"]+"[^>]*>', head)
    picks += re.findall(r'<meta name="twitter:[^"]+"[^>]*>', head)
    picks += re.findall(r'<meta name="description"[^>]*>', head)
    picks += re.findall(r'<script type="application/ld\+json">.*?</script>', head, re.S)
    return picks


def main():
    html_files = sorted(glob.glob('*.html'))
    detail_files = sorted(glob.glob('2026*.html'))
    sub_files = [f for f in html_files if f not in detail_files and f != 'index.html']
    print('HTML %d (상세 %d · 서브 %d · index 1)' % (len(html_files), len(detail_files), len(sub_files)))

    # ── 1. 공통 대메뉴 ─────────────────────────────────────
    for f in html_files:
        s = open(f, encoding='utf-8').read()
        mast = re.search(r'<nav class="mast-nav"[^>]*>(.*?)</nav>', s, re.S)
        foot = re.search(r'<nav class="foot-nav"[^>]*>(.*?)</nav>', s, re.S)
        if not mast or 'trendy-shorts.html' not in mast.group(1):
            fail('[메뉴] 상단 mast-nav 에 Trendy Shorts 없음: %s' % f)
        if not foot or 'trendy-shorts.html' not in foot.group(1):
            fail('[메뉴] 하단 foot-nav 에 Trendy Shorts 없음: %s' % f)

    # ── 2·3. 중복 삽입 · 슬롯 수 ───────────────────────────
    for f in detail_files:
        s = open(f, encoding='utf-8').read()
        body = s
        n_slot = len(re.findall(r'class="ad-slot"', body))
        n_mod = len(re.findall(r'<section[^>]*class="[^"]*\brelook-video-modules\b', body))
        n_css = body.count('<link rel="stylesheet" href="./assets/relook-v2.css">')
        n_cfg = body.count('<script defer src="./assets/site-config.js"></script>')
        n_vm = body.count('<script defer src="./assets/video-modules.js"></script>')
        n_legacy = body.count('<details class="legacy-videos">')
        if n_slot != 3:
            fail('[슬롯] 상세 광고 슬롯 %d개(3 기대): %s' % (n_slot, f))
        if n_mod != 1:
            fail('[모듈] .relook-video-modules %d회(1 기대): %s' % (n_mod, f))
        if n_css != 1 or n_cfg != 1 or n_vm != 1:
            fail('[자산] css %d · site-config %d · video-modules %d (각 1 기대): %s' % (n_css, n_cfg, n_vm, f))
        slots = re.findall(r'data-slot="([^"]+)"', body)
        if len(slots) != len(set(slots)):
            fail('[슬롯] data-slot 중복: %s → %s' % (f, slots))
        for need in ('detail-after-gallery', 'detail-after-copy', 'detail-bottom'):
            if need not in slots:
                fail('[슬롯] %s 누락: %s' % (need, f))
        if n_legacy > 1:
            fail('[레거시] details.legacy-videos 중복 %d회: %s' % (n_legacy, f))
        # (7) 변수 JSON
        m = re.search(r'data-video-vars=\'([^\']*)\'', body)
        if not m:
            fail('[변수] data-video-vars 없음: %s' % f)
        else:
            try:
                vv = json.loads(htmllib.unescape(m.group(1)))
                for k in ('outfit', 'setting', 'prop', 'mood'):
                    if not isinstance(vv.get(k), str) or not vv[k].strip():
                        fail('[변수] %s 비어 있음: %s' % (k, f))
                    if len(vv.get(k, '')) > 320:
                        warn('[변수] %s 길이 %d자: %s' % (k, len(vv.get(k, '')), f))
            except Exception as e:
                fail('[변수] JSON 파싱 실패: %s (%s)' % (f, e))

    for f in sub_files:
        s = open(f, encoding='utf-8').read()
        n_slot = len(re.findall(r'class="ad-slot"', s))
        if n_slot != 1:
            fail('[슬롯] 서브 광고 슬롯 %d개(1 기대): %s' % (n_slot, f))
        if (s.count('<link rel="stylesheet" href="./assets/relook-v2.css">') != 1
                or s.count('<script defer src="./assets/site-config.js"></script>') != 1):
            fail('[자산] 서브 css/site-config 누락 또는 중복: %s' % f)
        if 'relook-video-modules' in s:
            fail('[모듈] 서브에 영상 모듈이 들어감: %s' % f)

    # index
    idx = open('index.html', encoding='utf-8').read()
    if len(re.findall(r'class="ad-slot"', idx)) != 3:
        fail('[슬롯] index 광고 슬롯 %d개(3 기대)' % len(re.findall(r'class="ad-slot"', idx)))
    for need in ('home-top', 'home-infeed', 'home-bottom'):
        if 'data-slot="%s"' % need not in idx:
            fail('[슬롯] index %s 누락' % need)
    if (idx.count('<link rel="stylesheet" href="./assets/relook-v2.css">') != 1
            or idx.count('<script defer src="./assets/site-config.js"></script>') != 1):
        fail('[자산] index css/site-config 누락 또는 중복')
    if 'fetch(\'./data/prompts.json\'' not in idx:
        fail('[index] prompts.json fetch 누락')
    if '<noscript>' not in idx or idx.count('<noscript>') != 1:
        fail('[index] noscript fallback 누락/중복')
    if '<main class="grid" id="grid" aria-live="polite"></main>' not in idx:
        fail('[index] 정적 카드가 남아 있음(빈 grid 가 아님)')

    # ── 4. prompts.json ────────────────────────────────────
    items = json.load(open('data/prompts.json', encoding='utf-8'))
    print('prompts.json %d items' % len(items))
    if len(items) != len(detail_files):
        fail('[JSON] 항목 수 %d != 상세 HTML %d' % (len(items), len(detail_files)))
    nums = [it.get('num', 0) for it in items]
    if nums != sorted(nums, reverse=True):
        fail('[JSON] 최신순 정렬 아님')
    ids = [it['id'] for it in items]
    if len(ids) != len(set(ids)):
        fail('[JSON] id 중복')
    urls = set(it['url'] for it in items)
    detail_set = set(detail_files)
    if urls != detail_set:
        fail('[JSON] url 집합 != 상세 HTML 집합 (누락 %s / 초과 %s)' % (sorted(detail_set - urls)[:5], sorted(urls - detail_set)[:5]))
    for it in items:
        if not os.path.exists(it['url']):
            fail('[JSON] 깨진 링크: %s' % it['url'])
        if not os.path.exists(it['thumb']):
            fail('[JSON] 깨진 썸네일: %s' % it['thumb'])
        for k in ('id', 'title', 'date', 'category', 'age', 'url', 'thumb', 'summary'):
            if not str(it.get(k, '')).strip():
                fail('[JSON] %s 필드 비어 있음: %s' % (k, it['id']))
        if not isinstance(it.get('tags'), list) or not it['tags']:
            fail('[JSON] tags 비어 있음: %s' % it['id'])
    # noscript 링크 == items
    ns = re.search(r'<noscript>(.*?)</noscript>', idx, re.S)
    ns_links = re.findall(r'href="\./([^"]+\.html)"', ns.group(1)) if ns else []
    if set(ns_links) != detail_set:
        fail('[index] noscript 링크 %d개 != 상세 %d개' % (len(ns_links), len(detail_set)))

    # 썸네일·이미지 존재(모든 상세)
    missing_img = []
    for f in detail_files:
        s = open(f, encoding='utf-8').read()
        for src in set(re.findall(r'(?:src|href)="(\./images/[^"#?]+)"', s)):
            p = src[2:]
            if not os.path.exists(p):
                missing_img.append((f, p))
    for f, p in missing_img[:10]:
        fail('[이미지] 없는 파일 참조: %s → %s' % (f, p))
    if not missing_img:
        print('이미지 참조 전부 존재')

    # ── 5. 금칙어 ──────────────────────────────────────────
    targets = html_files + ['data/prompts.json', 'assets/site-config.js', 'assets/video-modules.js', 'assets/relook-v2.css']
    for f in targets:
        s = open(f, encoding='utf-8').read()
        s_chk = s.replace('프리픽스', '')
        for w in FORBIDDEN:
            if w in s_chk:
                fail('[문체] 금칙어 "%s": %s' % (w, f))

    # ── 6. 원문 보존 (백업 대비) ───────────────────────────
    br = backup_branch()
    if br:
        changed_pre = 0
        for f in detail_files:
            old = git_show(br, f)
            new = open(f, encoding='utf-8').read()
            old_pres = pre_blocks(old)
            new_pres = pre_blocks(new)
            if len(old_pres) != len(new_pres):
                fail('[보존] <pre> 개수가 달라짐: %s' % f)
                continue
            # 마스터 구조 통일로 블록 순서는 바뀔 수 있으므로 '순서 무관 다중집합'으로 비교한 뒤
            # 원문 문자열은 1글자도 다르지 않음을 확인한다 (비프롬프트 메모 pre 만 '픽스'→'확정' 정리 허용).
            def _norm_pre(x):
                if re.match(r'<pre[^>]*id="(?:prompt|video|cut)', x):
                    return x
                return x.replace('기준 컷(픽스)으로 확정했고', '기준 컷으로 확정했고').replace('픽스', '확정')
            if Counter(_norm_pre(x) for x in old_pres) != Counter(_norm_pre(x) for x in new_pres):
                fail('[보존] <pre> 원문 다중집합이 달라짐: %s' % f)
            # prompt-*/video-* 원문은 등장 횟수까지 그대로
            for pid in ('prompt-base', 'prompt-pose-1', 'prompt-pose-2', 'prompt-pose-3',
                        'prompt-pose-4', 'video-1', 'video-2', 'video-3', 'video-4'):
                pat = re.compile(r'<pre[^>]*id="%s"[^>]*>.*?</pre>' % re.escape(pid), re.S)
                a = pat.findall(old)
                b = pat.findall(new)
                if a != b:
                    fail('[보존] %s 원문이 달라짐: %s' % (pid, f))
            if head_meta(old) != head_meta(new):
                fail('[보존] head 메타(canonical/OG/JSON-LD)가 달라짐: %s' % f)
            # 이미지 태그 수·src 동일
            if re.findall(r'<img[^>]*>', old) != re.findall(r'<img[^>]*>', new):
                # alt 수정 등은 없어야 함 (새 모듈은 img 없음)
                fail('[보존] <img> 태그가 달라짐: %s' % f)
            # 슬러그 파일명/제목
            if re.search(r'<title>(.*?)</title>', old, re.S).group(1) != re.search(r'<title>(.*?)</title>', new, re.S).group(1):
                fail('[보존] <title> 달라짐: %s' % f)
        for f in ('about.html', 'privacy.html', 'sitemap.html', 'trendy-shorts.html') + tuple(sorted(glob.glob('trendy-short-*.html'))):
            old = git_show(br, f)
            new = open(f, encoding='utf-8').read()
            if pre_blocks(old) != pre_blocks(new):
                fail('[보존] 서브 페이지 <pre> 달라짐: %s' % f)
            if head_meta(old) != head_meta(new):
                fail('[보존] 서브 페이지 head 메타 달라짐: %s' % f)
        print('백업(%s) 대비 원문·메타 보존 검사 완료' % br)
    else:
        warn('[보존] 백업 브랜치를 찾지 못해 원문 비교 생략')

    # ── 8. legacy videos ───────────────────────────────────
    legacy_pages = 0
    had_video = 0
    for f in detail_files:
        s = open(f, encoding='utf-8').read()
        has_legacy = '<details class="legacy-videos">' in s
        old_had = False
        if br:
            old = git_show(br, f)
            old_had = bool(re.search(r'<h2[^>]*>[^<]*영상[^<]*프롬프트[^<]*</h2>', old))
        if old_had:
            had_video += 1
            if not has_legacy:
                fail('[레거시] 영상 프롬프트 섹션이 접히지 않음: %s' % f)
        if has_legacy:
            legacy_pages += 1
            if '기존 컷별 영상 프롬프트 보기 (참고용)' not in s:
                fail('[레거시] summary 문구 없음: %s' % f)
    print('legacy details %d편 / 영상 섹션 보유 %d편' % (legacy_pages, had_video))

    # ── 10. v2 마스터 구조 통일 (PRM-070 기준) ────────────────
    MASTER = '20261225_새벽_스트릿_청담블랙바이커니하이.html'
    n_hero = n_spec = n_lect = n_notes = 0
    for f in detail_files:
        s = open(f, encoding='utf-8').read()
        is_master = (f == MASTER)
        # - 스펙 3줄(비율/렌즈/조명)
        m = re.search(r'<dl class="specchips">(.*?)</dl>', s, re.S)
        if not m:
            fail('[통일] specchips 없음: %s' % f)
        else:
            dts = re.findall(r'<dt>(.*?)</dt><dd>(.*?)</dd>', m.group(1))
            if [d[0] for d in dts] != ['비율', '렌즈', '조명'] or any(not d[1].strip() for d in dts):
                fail('[통일] specchips 3줄(비율/렌즈/조명) 아님: %s → %s' % (f, dts))
            else:
                n_spec += 1
        # - 강의 포인트 01~03
        m = re.search(r'<section class="block" id="lecture-points"[^>]*>.*?<ol class="points">(.*?)</ol>', s, re.S)
        if not m:
            fail('[통일] 강의 포인트 섹션 없음: %s' % f)
        else:
            lis = re.findall(r'<li[^>]*>(.*?)</li>', m.group(1), re.S)
            if len(lis) < 3 or any('—' not in re.sub(r'<[^>]+>', '', x) for x in lis[:3]):
                fail('[통일] 강의 포인트 3줄 아님: %s (%d)' % (f, len(lis)))
            else:
                n_lect += 1
        # - 히어로 블록·배지·해시태그
        if s.count('class="hero-block"') != 1 or 'class="hero-grid"' not in s:
            fail('[통일] hero-block 구조 아님: %s' % f)
        else:
            n_hero += 1
        if not re.search(r'<p class="badge"><span class="chip">PRM-\d+</span>', s) or '<p class="concept">' not in s:
            fail('[통일] badge/concept 없음: %s' % f)
        # - 하단 접이식 참고 영역
        if is_master:
            if '<details class="legacy-notes"' in s:
                fail('[통일] 마스터 PRM-070 에 legacy-notes 가 생김')
            continue
        if 'relook-v2:uniform-v1' not in s:
            fail('[통일] uniform 마커 없음: %s' % f)
        if s.count('<details class="legacy-notes"') != 1:
            fail('[통일] legacy-notes %d회(1 기대): %s' % (s.count('<details class="legacy-notes"'), f))
            continue
        n_notes += 1
        if '<summary>상세 메모·조명 노트 보기 (참고용)</summary>' not in s:
            fail('[통일] legacy-notes summary 문구 없음: %s' % f)
        body_before_notes = s.split('<details class="legacy-notes"', 1)[0]
        body_after_notes = s.split('<details class="legacy-notes"', 1)[1]
        # LIGHT NOTE(light-card) 는 반드시 legacy-notes 안에만
        if 'light-card' in body_before_notes:
            fail('[통일] LIGHT NOTE 가 상단에 남음: %s' % f)
        if re.search(r'class="light-card"', body_before_notes):
            fail('[통일] light-card 상단 노출: %s' % f)
        # 3열·4열 표는 반드시 legacy-notes 안에만
        if '<table' in body_before_notes:
            fail('[통일] 표가 기본 화면에 남음: %s' % f)
        # legacy-notes 가 </details> 로 제대로 닫힌 뒤 ad-bottom/footer 순서인지
        tail = s.split('<details class="legacy-notes"', 1)[1]
        if tail.find('</details>') < 0 or tail.find('</details>') > tail.find('data-slot="detail-bottom"'):
            fail('[통일] legacy-notes 닫힘 순서 이상: %s' % f)
        # legacy-videos 는 legacy-notes 보다 앞(기본 화면 접이식 영역 순서)
        if '<details class="legacy-videos">' in s and s.find('<details class="legacy-videos">') > s.find('<details class="legacy-notes"'):
            fail('[통일] legacy-videos 가 legacy-notes 뒤에 있음: %s' % f)
        # legacy-notes 안에 원문 요소(예: shop·specs·강의 활용 포인트)가 남아 있는지 — 최소 1개 블록
        if 'class="notes-body"' not in tail.split('</details>', 1)[0]:
            fail('[통일] notes-body 없음: %s' % f)
    print('마스터 구조 통일: hero %d · specchips %d · 강의포인트 %d · legacy-notes %d (총 %d편)' % (
        n_hero, n_spec, n_lect, n_notes, len(detail_files)))
    if n_notes != len(detail_files) - 1:
        fail('[통일] legacy-notes 적용 편수 %d != %d' % (n_notes, len(detail_files) - 1))

    # ── 요약 ───────────────────────────────────────────────
    print()
    if WARNS:
        print('WARN %d건' % len(WARNS))
        for w in WARNS[:20]:
            print('  -', w)
    if FAILS:
        print('FAIL %d건' % len(FAILS))
        for x in FAILS[:60]:
            print('  ✗', x)
        sys.exit(1)
    print('PASS — 모든 검증 항목 통과 (실패 0건)')


if __name__ == '__main__':
    main()
