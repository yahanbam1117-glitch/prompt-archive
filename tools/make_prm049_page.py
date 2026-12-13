#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PRM-049 상세 페이지 생성 — PRM-048 페이지의 CSS·라이트박스·스크립트를 그대로 재사용."""
import os, re

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE_NAME = "20261214_새벽_백스테이지_레더자켓핑크크롭"
SRC = os.path.join(SITE, "20261213_아침_20대코디_스카이블루코트.html")
DST = os.path.join(SITE, BASE_NAME + ".html")

src = open(SRC, encoding="utf-8").read()

style = src[src.index("<style>"):src.index("</style>") + len("</style>")]
tail = src[src.index("<!-- 라이트박스 -->"):]

TITLE = "PRM-049 · 스트릿·힙합 · 무대 뒤 백스테이지 4컷 · 블랙 크롭 레더 자켓 &amp; 핑크 리브 크롭"
DESC = ("12월 새벽 두 시, 방송국 무대 뒤 백스테이지 복도에서 찍은 4컷. 블랙 크롭 레더 바이커 자켓을 "
        "열어 입고 마일드 핑크 리브 크롭 롱슬리브와 블랙 카고 미디 스커트를 맞춘 스트릿 무드 — "
        "비슷한 코디·무드 재현으로 만든 백스테이지 4컷입니다. 이미지 프롬프트 원문, 귀 뒤로 머리카락을 넘기는 "
        "허리 위 타이트와 가슴 위 클로즈업, 네 개의 거리 설계, Meta AI 10초 영상 프롬프트 4종(히어로 컷은 "
        "한 줄 대사·무릎 높이 로우앵글 트래킹), 15초 릴스 조립 가이드와 운용 메모를 정리했습니다.")

CUTS = [
    (1, "장비 케이스에 걸터앉은 3/4 전신",
     "무대 뒤 백스테이지 복도의 검정 장비 케이스에 비스듬히 걸터앉아 한쪽 다리를 뻗고 다른 무릎을 세운 채, 오른 손바닥을 케이스 상판에 얹고 왼손을 허벅지에 둔, 블랙 크롭 레더 자켓과 마일드 핑크 리브 크롭 롱슬리브·블랙 카고 미디 스커트·블랙 청키 부츠 차림의 20대 여성 3/4 전신 컷",
     "VIDEO 1 MAIN"),
    (2, "거울 앞에서 머리카락을 넘기는 허리 위 타이트",
     "벽면 거울 옆에서 상체를 살짝 틀고 오른손으로 귀 뒤 머리카락을 넘기며 옆으로 시선을 흘리는 같은 인물의 허리 위 타이트 컷",
     "VIDEO 2 TIGHT WAIST-UP"),
    (3, "어깨 너머 3/4 뒤돌아보기 가슴 위 클로즈업",
     "어깨를 돌려 3/4로 뒤돌아보며 렌즈를 응시하는, 양팔을 내려 손이 프레임에 없는 같은 인물의 가슴 위 클로즈업 컷",
     "VIDEO 3 TIGHT BUST"),
    (4, "장비 케이스 사이를 걸어오는 전신 히어로",
     "장비 케이스 사이 복도를 무릎 높이 로우앵글에서 걸어 다가오며 오른손을 스커트 허리 스트링 근처에 둔 같은 인물의 전신 히어로 컷",
     "VIDEO 4 HERO CUT"),
]

IMG = BASE_NAME

head = f"""<!DOCTYPE html>
<html lang="ko" data-img-local="true">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' fill='%23f7f5f1'/%3E%3Ctext x='50' y='68' font-size='54' font-family='Helvetica,Arial' font-weight='bold' text-anchor='middle' fill='%232f6f63'%3EP%3C/text%3E%3C/svg%3E">
{style}
<!-- SEO:START -->
<!-- SEO:END -->
</head>
"""

body = f"""<body>

<div class="page">

  <header class="masthead">
    <div class="brand"><a href="./index.html">Prompt <span>Archive</span></a></div>
    <div class="mast-links">
      <nav class="mast-nav" aria-label="주요 메뉴"><a class="is-active" href="./index.html">프롬프트</a><a href="./guides.html">가이드북</a><a href="./about.html">소개</a></nav>
      <div class="mast-note">무대 뒤 백스테이지 · 4 Cuts Collection</div>
    </div>
  </header>

  <main class="layout">

    <!-- ─────────── 좌: 4컷 갤러리 ─────────── -->
    <section class="visual" aria-label="4컷 갤러리">
      <figure class="hero">
        <a class="hero-frame" id="heroLink" href="./images/{IMG}_1.png" target="_blank" rel="noopener"
           data-local="./images/{IMG}_1.png">
          <span class="hero-count" id="heroCount">1 / 4</span>
          <img id="heroImage" src="./images/{IMG}_1.png"
               data-local="./images/{IMG}_1.png"
               alt="{CUTS[0][2]}">
        </a>
        <figcaption class="hero-cap">
          <span id="heroCaption"><b>컷 1 · {CUTS[0][1]}</b> · VIDEO 1 MAIN</span>
          <span>9:16</span>
        </figcaption>
      </figure>

      <div class="cutstrip" id="cutstrip" role="group" aria-label="4컷 선택">
"""
for n, cap, alt, role in CUTS:
    on = " is-on" if n == 1 else ""
    body += f"""        <button class="cut{on}" type="button" data-i="{n-1}" aria-label="컷 {n} · {cap} 보기">
          <img src="./images/thumbs/{IMG}_{n}_480.jpg" alt="컷 {n} 썸네일 · {cap}" loading="lazy">
          <span>0{n}</span>
        </button>
"""

body += f"""      </div>

      <div class="light-card">
        <p class="label" style="margin-bottom:8px">Light Note</p>
        <p><b>주광</b> 새벽 두 시, 복도 천장의 <b>쿨 화이트 형광등</b>과 카메라 <b>정면 직광 플래시</b>를 겹친 생활광. 색온도 <b>5200K</b> 근처의 중성, 노출은 반 스톱 올려 흰 벽이 회색으로 죽지 않게</p>
        <p><b>보조</b> 벽을 타고 흐르는 <b>핑크 네온 한 줄</b>이 어깨와 턱 밑에 얇은 림을 만든다. 광택 콘크리트 바닥이 그 핑크를 되받아 부츠 옆을 살린다</p>
        <p><b>노출</b> 레더가 플라스틱 광택으로 뜨지 않게 <code>matte leather with a soft sheen, no plastic gloss</code> — 핑크 리브는 <code>mild dusty pink, not neon</code>, 피부에는 핑크 틴트가 돌지 않게. 앰버 톤·밀랍 스무딩 없이 피부 결 그대로</p>
      </div>

      <p class="visual-note">썸네일을 누르면 그 컷으로 바뀌고, 이미지를 누르면 원본 크기 라이트박스가 열립니다(‹ › · ←/→ 로 컷 이동).</p>
    </section>

    <!-- ─────────── 우: 정보 + 프롬프트 + 영상 프롬프트 ─────────── -->
    <section class="detail">
      <p class="eyebrow">
        <span class="chip">PRM-049</span>
        <span>2026.12.14</span>
        <span>·</span>
        <span>스트릿·힙합 / 겨울 새벽</span>
      </p>
      <h1>무대 서기 전, 복도에서의 이십 분 · 백스테이지 4컷</h1>
      <p class="lede">새벽 두 시, <b>방송국 무대 뒤 백스테이지 복도</b>에서 아이폰으로 한 장씩 찍어 준 것 같은 <b>비하인드 4컷</b>입니다. 코디는 <b>블랙 크롭 레더 바이커 자켓</b>을 활짝 열고 그 안에 <b>마일드 핑크 리브 크롭 롱슬리브</b>, 아래로 <b>블랙 카고 미디 스커트</b>, 발에는 <b>블랙 청키 앵클부츠</b>입니다. 무대 의상 피팅과 리허설 현장, 무대 뒤 대기 공간에서 화제가 된 착장의 <b>분위기와 코디 구조만 재해석</b>한 것으로, 실제 착장과 <b>동일 상품이 아니라</b> <b>비슷한 코디 · 무드 재현</b>이며 등장인물은 실존 인물이 아닌 가상 인물입니다. 이번 회차의 축은 <b>“형광등 아래 네 거리”</b>입니다. ① 장비 케이스에 걸터앉은 <b>3/4 전신</b> ② 거울 앞에서 귀 뒤로 머리카락을 넘기는 <b>허리 위 타이트</b> ③ 어깨 너머로 돌아보는 <b>가슴 위 클로즈업</b> ④ 케이스 사이를 <b>걸어 다가오는 전신 히어로</b> — 같은 복도에서 거리와 카메라 높이만 바꾼 네 장면입니다. 세 컷 중 두 컷을 <b>인물이 화면을 꽉 채우는 타이트 프레이밍</b>으로 잡아 15초 릴스에서 표정과 손이 크게 읽히게 했고, 네 컷 모두 <b>자켓을 완전히 연 상태</b>와 <b>가슴을 덮는 핑크 리브 상의</b>를 문장으로 고정해 확장에서 여밈이 닫히지 않게 했습니다.</p>

      <ul class="tags">
        <li>#백스테이지</li>
        <li>#레더자켓코디</li>
        <li>#카고스커트</li>
        <li>#핑크니트</li>
        <li>#무대뒤</li>
        <li>#비슷한코디</li>
        <li>#무드재현</li>
        <li>#4컷</li>
        <li>#릴스스타트컷</li>
      </ul>

      <div class="specs">
        <dl>
          <dt>비율</dt><dd>9:16 세로 · 941 × 1672 px · 4컷</dd>
          <dt>구성</dt><dd>4컷 세트 — 장비 케이스에 걸터앉은 3/4 전신 · 거울 앞에서 머리카락을 넘기는 허리 위 타이트 · 어깨 너머 3/4 뒤돌아보기 가슴 위 클로즈업 · 케이스 사이를 걸어오는 로우앵글 전신 히어로</dd>
          <dt>촬영</dt><dd>아이폰 후면 28mm·35mm·50mm·24mm 상당 · 1인 핸드헬드 · 새벽 2시 복도 (타이트 두 컷은 35mm 가슴 높이, 50mm 턱 높이)</dd>
          <dt>조명</dt><dd>쿨 화이트 형광등 + 벽면 핑크 네온 스트립 + 정면 직광 플래시 · 5200K 중성 · 화보 스트로브 없음</dd>
          <dt>질감</dt><dd>미세 필름 그레인 · 자연 모공 유지(왁스 광택 없음) · 매트 레더의 잔결, 리브 골지의 세로선, 카고 원단의 무지 결, 청키 부츠의 광택</dd>
          <dt>손 처리</dt><dd>컷 1은 케이스 상판에 얹은 오른 손바닥 + 허벅지 위 왼손 · 컷 2는 귀 뒤로 머리카락을 넘기는 오른손(다섯 손가락 분리) + 자켓 밑단의 왼손 · 컷 3은 양팔을 내려 손이 프레임에 없음 · 컷 4는 스커트 허리 스트링 근처의 오른손 + 자연스러운 스윙의 왼손(주머니 아님) · 전 컷 부츠 착용, 맨발 없음</dd>
          <dt>코디</dt><dd>블랙 신세틱 레더 크롭 바이커 자켓(열어 입음) · 마일드 핑크 리브드 크롭 롱슬리브 · 블랙 카고 밴딩 미디 스커트 · 블랙 레더 청키 앵클부츠 — 상세는 아래 코디 구성</dd>
          <dt>영상 활용</dt><dd>각 컷을 Meta AI 첫 프레임으로 → 9:16 · 10초 · 1x 실시간 · 컷 전환 없는 한 장면 (4번만 대사·로우앵글 트래킹)</dd>
          <dt>연령대</dt><dd>20대 초반 인상 · 프롬프트 20~21세</dd>
        </dl>
      </div>

      <div class="linkbox">
        <p><b>이 세트는 GUIDE 09(동일 인물 고정·릴스 스타트컷), GUIDE 07(포즈·손 처리), GUIDE 06(소재·슬림 핏)을 그대로 씁니다</b>
          기준 컷을 <code>--edit</code> 베이스로 2~4번을 확장하는 순서, <b>머리카락을 만지는 손을 살리는 법</b>, 검정 레더가 넓게 깔릴 때 원단 결을 잃지 않게 잡는 법이 각각 GUIDE 09·07·06에 있습니다.</p>
        <a class="go-link" href="./guides.html#guide-07">GUIDE 07 · 포즈·손 처리 →</a>
      </div>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">4 Cuts</p>
            <h2>4컷 구성과 영상 역할</h2>
            <p class="sub">자세·화각·카메라 높이·시선을 네 축으로 분리 · 2·3번은 인물이 화면을 꽉 채우는 타이트 프레이밍 · 자켓은 네 컷 모두 앞여밈을 열고 양 소매 착용</p>
          </div>
        </div>
        <div class="table-wrap">
          <table class="vtable">
            <caption>컷별 포즈 · 프레이밍 · 영상 역할</caption>
            <thead><tr><th>컷</th><th>포즈</th><th>프레이밍</th><th>영상 역할</th></tr></thead>
            <tbody>
              <tr><th>1</th><td>장비 케이스에 비스듬히 걸터앉아 한쪽 다리 뻗고 다른 무릎 세움 · 오른 손바닥은 케이스 상판, 왼손은 허벅지 · 정면 응시 · 옅은 미소 · <b>자켓 열고 양 소매 착용</b> · 부츠 두 짝 바닥 밀착</td><td>머리끝 ~ 부츠 · 허리 높이 28mm · 3/4 전신</td><td>VIDEO 1 — MAIN</td></tr>
              <tr><th>2</th><td>벽면 거울 옆에서 상체를 30도 틀고 <b>오른손으로 귀 뒤 머리카락을 넘김</b> · 왼손은 자켓 밑단 · 시선은 정면이 아니라 옆으로 · 옅은 미소 · 핑크 리브 상의 가슴 라인까지 프레임에</td><td><b>허리~힙 위 타이트</b> · 가슴 높이 35mm</td><td>VIDEO 2 — TIGHT · WAIST-UP</td></tr>
              <tr><th>3</th><td>어깨를 35도 돌려 <b>3/4 뒤돌아보기</b> · 정면 응시 · <b>양팔을 내려 손이 프레임에서 완전히 빠짐</b> · 하이 포니테일 옆선과 목선 강조 · 입을 다문 차분한 표정</td><td><b>가슴 위 클로즈업</b> · 정수리 ~ 가슴 · 턱 높이 50mm</td><td>VIDEO 3 — TIGHT · BUST</td></tr>
              <tr><th>4</th><td>케이스 사이 복도를 걸어 렌즈로 다가오는 정면 · 오른손은 스커트 허리 스트링 근처, 왼손은 자연스러운 스윙(주머니 아님) · 턱을 살짝 들고 <b>입을 살짝 벌린 미소</b>(립싱크용) · 두 부츠가 프레임 안에서 분리</td><td>정수리 ~ 부츠 · 무릎 높이 24mm <b>로우앵글</b></td><td>VIDEO 4 — HERO CUT</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Coordination</p>
            <h2>코디 구성 — 검정 두 겹 사이의 핑크 한 줄</h2>
            <p class="sub">비슷한 코디 · 무드 재현 · 특정 상품의 동일 제품이 아닙니다</p>
          </div>
        </div>
        <div class="table-wrap">
          <table class="vtable">
            <caption>부위 · 표현 · 이미지에서 읽히는 조건</caption>
            <thead><tr><th>부위</th><th>표현</th><th>이미지에서 읽히는 조건</th></tr></thead>
            <tbody>
              <tr><th>아우터</th><td>블랙 신세틱 레더 크롭 바이커 자켓</td><td>허리 위에서 끝나는 크롭 기장 · 노치 라펠 접힘 · <b>앞 실버 지퍼를 완전히 열고 양 소매 착용</b> · 매트한 무지 레더(스터드·프린트·엠보싱 없음)</td></tr>
              <tr><th>이너</th><td>마일드 핑크 리브드 크롭 롱슬리브</td><td>부드러운 라운드 넥 · <b>가슴을 끝까지 덮음</b> · 세로 골지가 읽히는 슬림 핏 · 배꼽 위에서 끝나는 크롭</td></tr>
              <tr><th>하의</th><td>블랙 카고 밴딩 미디 스커트</td><td>하이웨스트 <b>와이드 평면 밴딩</b> · 옆 플랩 포켓 · 종아리 중간까지 곧게 떨어지는 미디 기장 · 무지 우븐 원단</td></tr>
              <tr><th>신발</th><td>블랙 레더 청키 앵클부츠</td><td>스퀘어 토 · 스택 블록힐 · 두 짝 분리 · 바닥에 평평하게 · 발끝 서기 없음 · 맨발 없음</td></tr>
              <tr><th>헤어</th><td>하이 포니테일</td><td>모자·헤어 액세서리 없음 · 정수리에서 단단히 묶고 관자·목덜미 잔머리 · 소두·8등신 비율이 드러남</td></tr>
            </tbody>
          </table>
        </div>
        <div class="prompt-box" style="margin-top:10px">
          <pre id="product-note">이미지에는 브랜드 로고·레터링을 넣지 않았습니다.
자켓의 실버 지퍼와 라펠 스냅은 바이커 자켓의 구조를 따른 것이지만, 생성 과정에서 지퍼 이빨과 하드웨어가 단순화되어 구조를 100% 옮긴 것은 아닙니다(비슷한 코디 · 무드 재현).
가격·판매처·상품 링크는 공개 페이지에 붙이지 않습니다. 이 회차의 참고 아이템 정보는 운영용 기록에만 정리해 두었습니다.
1번 컷을 기준 컷으로 확정했고, 2~4번은 그 기준 컷을 --edit 베이스로 확장했습니다. 확장 프롬프트에는 'the leather jacket stays fully open at the front with both sleeves on', 'smooth plain leather with no studs, no print, no embossed pattern', 'the pink ribbed top covers her chest all the way to the neckline', 'the cargo skirt keeps its side flap pockets and wide elastic waistband' 네 문장을 KEEP IDENTICAL 블록 안에 넣었습니다. 2번은 3차, 3번은 2차, 4번은 1차 채택(3번 1차는 등-칼라 이음선이 반투명 판처럼 보여 폐기).</pre>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Image Prompt</p>
            <h2>이미지 프롬프트 — 장면 기본 블록 + 포즈 한 줄</h2>
            <p class="sub">1번 컷을 기준으로 확정하고, 2~4번은 그 컷을 <code>--edit</code> 베이스로 확장했습니다 · 아래는 그때의 기본 블록 하나 + 컷별 포즈 한 줄 구조 그대로</p>
          </div>
          <button class="btn" type="button" data-copy="prompt-base">기본 블록 복사</button>
        </div>
        <div class="prompt-box">
          <pre id="prompt-base">Raw candid iPhone behind-the-scenes photo, vertical 9:16 portrait, single standalone frame, no collage, no grid, no split screen, of a 20-21 year old Korean woman in a brightly lit backstage corridor of a Korean TV music show at 2 a.m. Clean slim V-line face, K-pop visual-center tier clear defined features, small head with an eight-head ratio and long legs, long neck, narrow waist, full natural bust, slender arms and legs. Hair pulled up tightly from the face into a high ponytail at the crown with soft wispy strands at the temples and nape, no hat, no hair accessory. She wears a plain black synthetic-leather cropped biker jacket ending above the waist, notched lapels folded open, one clean silver zipper at the front worn fully open with both sleeves still on her arms, matte leather with no studs, no print, no embossed pattern, no logo; under it a mild dusty pink ribbed cropped long-sleeve top with a soft round neckline that fully covers her chest, slim fit, ending just above the navel; a black cargo midi skirt with a wide flat elastic waistband sitting high at the natural waist, flat side flap pockets, a straight fall to mid-calf; black leather chunky square-toe ankle boots with stacked block heels, both boots separate and resting flat on the floor, no bare feet. The space: a plain white-painted plaster wall, a polished grey concrete floor, black road cases with silver aluminum edges, a rolling garment rack of dark clothes, coiled cables on the floor, cool white fluorescent tubes overhead plus a soft pink neon strip washing the wall, direct frontal flash on the subject, no logo, no readable text, no signage. Real skin texture with visible micro-pores and subsurface scattering, no amber or yellow AI cast, no plastic or wax skin smoothing, subtle film grain, slight handheld motion blur, no 3D render look.</pre>
          <button class="btn ghost" type="button" data-copy="prompt-poses">포즈 4줄 복사</button>
          <pre id="prompt-poses">[POSE 1 - 장비 케이스에 걸터앉은 3/4 전신, 자켓 열고 착용]
Pose: 28mm lens at her waist height, three-quarter full-body framing from the top of her head down to the soles of both boots with a strip of concrete below them. She sits at a slight angle on a black wheeled flight case, her torso turned about thirty degrees toward the camera, her left leg extended forward with the boot heel flat on the floor, her right knee bent with that boot flat on the floor, her right palm lying flat and open on the smooth lid of the case beside her hip, her left hand resting loosely on her left thigh with relaxed fingers. Chin level, eyes straight into the lens, a faint closed-mouth smile. Both boots separate and flat on the floor.

[POSE 2 - 거울 앞에서 머리카락을 넘기는 허리 위 타이트]
Pose: 35mm lens at her chest height, close to her, a tight waist-up frame from just above the top of her head down to the elastic waistband of the skirt. She stands in front of a tall dressing-room mirror leaning on the wall at the far left edge of the frame, the mirror blurred and out of focus with no reflection of her face. Her torso is turned about thirty degrees toward the mirror, her head turns back three-quarter toward the lens with her eyes glancing to the side, not straight into the camera. Her right hand is lifted beside her ear, the back of her fingers just touching the hair above her right ear as she tucks a strand behind it, thumb and four fingers clearly separated with clean nails visible; her left arm hangs down, her left hand lightly brushing the jacket hem at her hip with five fingers visible. Chin level, calm natural expression, faint closed-mouth smile.

[POSE 3 - 어깨 너머 3/4 뒤돌아보기 가슴 위 클로즈업]
Pose: 50mm lens at her chin height, close to her face, a chest-up frame from just above the top of her head down to the middle of her chest. Her shoulders are turned about thirty-five degrees away from the lens and her head turns back over her shoulder in a three-quarter look, so the clean side line of the high ponytail and the long line of her neck are emphasized. She looks straight into the lens with calm confident eyes, chin slightly lowered, lips softly closed, faint smile. Both arms hang down and both hands are completely out of frame so no hand, no finger and no wrist is anywhere in the picture.

[POSE 4 - 복도를 걸어오는 로우앵글 히어로]
Pose: 24mm lens at her knee height near the floor tilting up at her, full body from the top of her head down to the floor under both boots, the polished concrete filling the bottom of the frame. She is mid-stride walking toward the lens between the rows of black road cases, the front foot planted flat on the floor with the block heel resting on the ground, the rear leg extended behind her with that boot toe touching the floor, the skirt hem swinging slightly in the opposite direction of her stride. Her right hand rests lightly near the drawstring of the cargo skirt at her hip, her left arm swings down at her side with the hand just brushing the jacket hem at her thigh, neither hand in a pocket, five fingers visible. Chin slightly lifted, lips slightly parted in a small open smile, eyes into the lens. Both boots fully inside the frame with the soles clearly visible on the floor.</pre>
          <p class="sub" style="margin-top:10px">포즈 4줄만 복사해 기본 블록 아래에 붙이면 컷이 바뀝니다. 2~4번을 <code>--edit</code>으로 확장할 때는 “같은 얼굴·같은 공간·같은 옷은 그대로 두고 프레이밍과 포즈만 바꾼다”는 문장을 앞에 붙이고, <b>자켓 지퍼가 닫혀 핑크 상의 가슴 라인이 사라지지 않았는지</b>, 레더에 없던 스터드·엠보싱이 생기지 않았는지, 카고 스커트의 밴딩·포켓이 유지되는지, 타이트 컷에서 <b>얼굴이 커 보이며 광각으로 왜곡되지 않았는지</b>, 로우앵글에서 <b>두 부츠가 바닥에 수평으로 닿아 있는지</b> 확대해 확인합니다.</p>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Meta AI · 10s Video</p>
            <h2>Meta AI 10초 영상 프롬프트 4종</h2>
            <p class="sub">9:16 · 10초 · <b>1x 실시간 속도 · 클린 소스(BGM·자막 없음)</b> · 한 편 = 한 장면 연속(컷 전환 없음) · <b>4번만 한 줄 대사(립싱크) + 로우앵글 업워드 스윕 → 백워드 돌리 트래킹</b>, 1~3번은 무대사 · 각 컷 이미지를 첫 프레임으로 업로드한 뒤 그대로 붙여넣기 · 맨 끝 일관성 잠금 문구는 지우지 않습니다</p>
          </div>
          <button class="btn" type="button" data-copy="video-all">4종 전체 복사</button>
        </div>
"""

LOCK = """The uploaded reference image is the definitive source for the character's identity and appearance.
Preserve the exact same recognizable face, original adult age appearance, facial proportions, body silhouette, original body volume, bust-to-waist relationship, and outfit fit throughout the entire video.
Do not replace the original face with a generic AI beauty face or a similar-looking person.
Do not make the character appear older or younger.
Do not reduce, flatten, compress, or reshape the original body during movement."""

COMMON_HEAD = ("Use the uploaded image as the first frame. Vertical 9:16, 10 seconds, one continuous shot, "
               "no cuts, no text, real-time 1x speed, clean source with no music and no subtitles.")

videos = [
    ("Video 1", "MAIN — 장비 케이스에 걸터앉은 3/4 전신, 허리 높이 느린 푸시인",
     "첫 프레임 <code>_1.png</code> · 0.0~2.5초 숨 고르기 / 2.5~6.0초 허리 높이에서 천천히 밀고 들어옮 / 6.0~8.0초 옅은 미소로 시선 고정".replace("들어옮", "들어옴"),
     f"""{COMMON_HEAD}

A brightly lit backstage corridor of a TV music show at 2 a.m., white plaster wall, polished grey concrete floor, black road cases, a garment rack of dark clothes, cool white fluorescent tubes overhead and a soft pink neon strip washing the wall. A young Korean woman in a black leather cropped biker jacket worn fully open over a mild dusty pink ribbed cropped long-sleeve top, a black cargo midi skirt with a wide elastic waistband and black leather chunky ankle boots sits on a flight case.

0.0s~2.5s: she holds the pose and breathes slowly, the pink neon sliding along the wall behind her.
2.5s~6.0s: the camera pushes in very slowly from a waist-height 28mm full-body framing toward her upper body, her boots sliding out of the bottom of the frame.
6.0s~8.0s: a faint closed-mouth smile settles, her chin stays level into the lens, and the camera eases to a stop.

Camera: one slow dolly push-in at waist height, no cut, no zoom, no orbit, 28mm look. Keep the leather jacket open the whole time so the pink ribbed top and her waistline stay visible. Direct frontal flash plus the pink neon, real skin texture, subtle grain, candid iPhone look, no CG or 3D gloss, no beauty filter, no text overlay.

{LOCK}"""),
    ("Video 2", "TIGHT · WAIST-UP — 귀 뒤로 머리카락을 넘기는 손, 가슴 높이 푸시인",
     "첫 프레임 <code>_2.png</code> · 0.0~3.0초 호흡만 / 3.0~7.0초 머리카락을 넘기고 눈이 렌즈로 / 7.0~8.0초 옅은 미소 · <b>오빗 금지</b>",
     f"""{COMMON_HEAD}

Tight waist-up shot of the same young Korean woman in the backstage corridor, one hand tucking a strand of hair behind her ear, her black leather biker jacket open over a dusty pink ribbed long-sleeve top, a blurred dressing mirror at the left edge of the frame.

0.0s~3.0s: she holds the pose, only her breath and a tiny turn of her shoulders, the neon glow steady across the plaster wall.
3.0s~7.0s: her fingers slide the strand fully behind her ear and her eyes drift back toward the lens, a loose wisp falling at her cheek.
7.0s~8.0s: a small closed-mouth smile, and the camera eases a few centimetres closer at chest height.

Camera: one slow dolly push-in at chest height, no cut, no zoom, NO ORBIT, 35mm look, shallow depth of field. Keep this a TIGHT waist-up frame the whole time with her head and upper body filling almost the entire frame. Keep the five fingers of the hand at her ear separate and clean, no extra fingers, no fused fingers, no floating hand. Keep the jacket open and the pink top covering her chest. Real skin texture, subtle grain, candid iPhone look, no CG or 3D gloss, no beauty filter, no text overlay.

{LOCK}"""),
    ("Video 3", "TIGHT · BUST — 어깨 너머 3/4, 턱 높이 아주 느린 푸시인",
     "첫 프레임 <code>_3.png</code> · 0.0~3.0초 시선 고정 / 3.0~7.0초 고개를 살짝 기울임 / 7.0~8.0초 푸시인 · <b>오빗 금지 · 손 등장 금지</b>",
     f"""{COMMON_HEAD}

Tight close-up of the same young Korean woman in the backstage corridor, her face, neck and the black leather collar filling the frame, both hands out of the screen, a pink neon strip glowing along the top edge of the plaster wall.

0.0s~3.0s: she holds the pose, only her eyes steadying and a single strand at her temple catching the flash.
3.0s~7.0s: her head tilts a touch over her shoulder, a calm quiet look settling at the corner of her lips, the garment rack behind melting into soft blur.
7.0s~8.0s: her chin stays slightly lowered, her lips stay softly closed, and the camera pushes in a few centimetres at chin height.

Camera: one very slow dolly push-in at chin height, no cut, no zoom, NO ORBIT, 50mm look, shallow depth of field, her face filling the frame almost edge to edge. Keep the face slim and young with a clear V-line jaw and no wide-angle distortion. Keep the leather collar solid and opaque, no see-through panel. No hand and no fingers ever enter the frame. Cool white fluorescent light with the pink neon rim, real skin texture with visible pores, subtle grain, candid iPhone look, no CG or 3D gloss, no beauty filter, no text overlay.

The uploaded reference image is the definitive source for the character's identity and appearance.
Preserve the exact same recognizable face, original adult age appearance, facial proportions, body silhouette, original body volume, bust-to-waist relationship, and outfit fit throughout the entire video.
Do not replace the original face with a generic AI beauty face or a similar-looking person.
Do not make the character appear older or younger."""),
    ("Video 4", "HERO CUT — 복도를 걸어오는 로우앵글, 한 줄 대사 + 백워드 돌리",
     "첫 프레임 <code>_4.png</code> · 0.0~2.5초 부츠에서 얼굴로 업워드 스윕 / 2.5~6.0초 대사 <b>“무대 서기 전, 이 몇 분이 제일 좋아.”</b> / 6.0~8.0초 백워드 돌리 후 정지",
     f"""{COMMON_HEAD}

Low-angle hero shot of the same young Korean woman walking toward the camera between rows of black road cases in the backstage corridor, one hand near the drawstring of her black cargo skirt, the other hand swinging beside her thigh, her black leather biker jacket open over the dusty pink ribbed top, a pink neon strip glowing along the wall.

0.0s~2.5s: the camera starts at knee height tilted up and sweeps upward from her boots along the swinging skirt hem and the open jacket front to her chin and eyes, the road cases rising behind her.
2.5s~6.0s: she looks into the lens and says in Korean with accurate lip-sync: "무대 서기 전, 이 몇 분이 제일 좋아." - lips slightly parted just before the line, a small easy smile, the ponytail moving a little with her step.
6.0s~8.0s: the camera dollies backwards ahead of her at the same low height while she keeps walking, then she slows and holds the stare.

Camera: one continuous low-angle backward dolly, no cut, no zoom, no orbit, 24mm look, slight handheld motion. Both black leather boots must stay flat on the floor, clearly separated with visible concrete between them, fully exposed from ankle down, no overlapping sole, no pointed toe, no floating foot, no distorted or elongated shoes. Keep the head small and the legs long. Direct frontal flash with the pink neon rim, real skin texture, subtle grain, candid iPhone look, no CG or 3D gloss, no beauty filter, no text overlay.

{LOCK}"""),
]

for n, (tag, head_t, meta, prompt) in enumerate(videos, 1):
    body += f"""
        <div class="vblock">
          <div class="vblock-head">
            <div>
              <p class="t"><em>{tag}</em>{head_t}</p>
              <p class="m">{meta}</p>
            </div>
            <button class="btn ghost" type="button" data-copy="video-{n}">복사</button>
          </div>
          <div class="prompt-box"><pre id="video-{n}">{prompt}</pre></div>
        </div>
"""

body += """      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Operation Memo</p>
            <h2>4편 공통 운용 메모</h2>
            <p class="sub">첫 프레임 고정 · 1x 실시간 · 클린 소스 · 릴스 편집 순서</p>
          </div>
          <button class="btn ghost" type="button" data-copy="video-notes">메모 복사</button>
        </div>
        <div class="prompt-box">
          <pre id="video-notes">[릴스 구성 — 15초]
CUT2 귀 뒤로 머리카락을 넘기는 허리 위 타이트 푸시인 (3초) → CUT3 어깨 너머 클로즈업 (3초) → CUT4 히어로 대사 + 로우앵글 트래킹 (5초) → CUT1 케이스에 걸터앉은 전신 (2.5초) → CUT4 정지 프레임 (1.5초)
첫 3초 훅은 귀 뒤로 넘기는 손과 옆으로 흐르는 시선. 무음 시청자를 위해 대사는 자막으로도 얹는다(예: "무대 서기 전, 이 몇 분이 제일 좋아.").
화면 텍스트는 마지막 1.5초의 "02:00 · 무대 뒤 복도" 정도만 남긴다.

[타이트 컷 무빙]
2번(허리 위)은 가슴 높이에서 앞으로 몇 cm 밀어 넣는 푸시인만 — 인물이 이미 프레임을 채우므로 오빗을 넣으면 얼굴이 프레임 밖으로 밀린다.
3번(가슴 위)은 턱 높이에서 아주 느린 푸시인만. 손이 화면에 없으므로 시선과 머리카락 결이 움직임을 만든다.
두 타이트 컷 모두 줌 금지, 35mm·50mm 화각 유지.

[첫 프레임]
각 컷 PNG를 그대로 첫 프레임으로 업로드한다. 얼굴·옷·공간이 이미 잠겨 있으므로 프롬프트에는 '무엇을 움직일지'만 남긴다.
4편 모두 컷 전환 금지(한 편 = 한 장면), 1x 실시간 속도, BGM·자막 없는 클린 소스로 뽑고 음원·자막은 편집에서 얹는다.
대사는 4번에만, 1~3번은 무대사.

[옷 고정]
확장에서 레더 자켓이 스스로 여며지고, 카고 스커트의 밴딩·포켓이 사라지며, 레더에 없던 스터드·엠보싱이 생기는 실패가 잦다.
'the leather jacket stays fully open at the front with both sleeves on', 'smooth plain leather with no studs, no print, no embossed pattern', 'the cargo skirt keeps its side flap pockets and wide elastic waistband', 'the pink ribbed top covers her chest all the way to the neckline'을 계속 넣는다.

[일관성 잠금]
영상 모델이 얼굴을 갈아끼우거나 체형을 줄이는 경우가 있으므로 맨 끝 잠금 문구(같은 얼굴·원래 체형 유지·더 늙거나 어려 보이게 하지 말 것)를 지우지 않는다.

[색·질감 체크]
핑크 리브 상의는 형광등 아래에서 형광 핑크로 뜨기 쉬우니 'the pink stays a mild dusty pink, not neon'을 넣는다.
검정 레더는 넓게 깔리면 판처럼 뭉개지니 'matte leather with a soft sheen, no plastic gloss, the leather keeps its fine grain'을 넣는다.
하이 포니테일은 움직일 때 정수리 볼륨이 무너지기 쉬우니 'the ponytail stays high and tight at the crown'을 함께 적는다.

[음원·자막]
새벽 복도의 낮은 앰비언트나 잔잔한 로파이 일렉트로닉. 자막은 하단 1/3, 두 줄 이내. 인스타그램 AI 생성물 라벨을 함께 표기한다.

[체크]
- 2번에서 귀 쪽 손가락이 붙거나 늘어나지 않는지
- 3번 클로즈업에 손이 프레임으로 들어오지 않는지, 레더 칼라가 반투명하게 비치지 않는지
- 4번 로우앵글에서 뒷부츠가 발끝으로 서지 않는지, 밑단에 가려지지 않는지
- 4번 걸음에서 두 부츠가 프레임 안에서 분리돼 있는지
- 대사 구간에서 입모양과 음성이 어긋나지 않는지</pre>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Key Points</p>
            <h2>이 세트를 만든 네 가지 — 형광등 복도, 레더 한 겹, 핑크 골지, 네 개의 거리</h2>
            <p class="sub">같은 옷으로 네 컷이 다른 이유를 문장 네 개로 정리</p>
          </div>
          <button class="btn ghost" type="button" data-copy="prompt-key4">4줄 복사</button>
        </div>
        <div class="prompt-box">
          <pre id="prompt-key4">1. 새벽 복도의 빛은 형광등과 네온 둘이다 - cool white fluorescent tubes overhead plus a soft pink neon strip washing the wall, direct frontal flash. 스트로브 없이 생활광만 두고, 흰 벽이 회색으로 죽지 않게 노출을 반 스톱 올린다(GUIDE 04·14).
2. 검정 레더는 '매트'를 먼저 적는다 - matte leather with a soft sheen, no plastic gloss, the leather keeps its fine grain. 검정이 크게 깔리면 원단 결이 사라져 판처럼 보이므로, 광택과 잔결을 따로 문장으로 적어야 옷이 살아난다(GUIDE 06).
3. 핑크는 한 점만, 형광은 금지 - mild dusty pink, not neon, no pink tint on her skin. 형광등 아래에서 핑크 니트는 쉽게 네온으로 뜨므로 색 이름과 금지어를 함께 적고, 배경 네온과 옷 핑크가 같은 색으로 번지지 않게 한다.
4. 네 컷은 네 개의 거리 - 28mm 3/4 전신 / 35mm 허리 위 타이트 / 50mm 가슴 위 클로즈업 / 24mm 무릎 높이 로우앵글. 같은 복도에서 거리와 카메라 높이만 바꿔도 네 장이 서로 다른 사진처럼 읽힌다.</pre>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Variables</p>
            <h2>변수 교체 가이드</h2>
            <p class="sub">같은 구조로 다른 회차를 만들 때 바꾸는 자리</p>
          </div>
        </div>
        <div class="table-wrap">
          <table class="vtable">
            <caption>바꿀 자리 · 예시</caption>
            <thead><tr><th>자리</th><th>지금 문장</th><th>바꿀 때</th></tr></thead>
            <tbody>
              <tr><th>아우터</th><td>a black synthetic-leather cropped biker jacket worn fully open</td><td>네이비 트러커 · 브라운 스웨이드 블루종 · 블랙 크롭 집업 (앞여밈 열고 양 소매 착용은 유지)</td></tr>
              <tr><th>이너</th><td>a mild dusty pink ribbed cropped long-sleeve</td><td>아이보리 골지 크롭 롱슬리브 · 블랙 리브 크롭 터틀넥 · 페일 라일락 크롭 티 (가슴을 덮는 라운드 넥은 유지)</td></tr>
              <tr><th>하의</th><td>a black cargo midi skirt with a wide elastic waistband</td><td>블랙 카고 롱 스커트 · 차콜 플리츠 미디 · 그레이 울 미디 (하이웨스트 평면 밴딩은 유지)</td></tr>
              <tr><th>신발</th><td>black leather chunky square-toe ankle boots</td><td>블랙 첼시부츠 · 다크 브라운 스웨이드 앵클부츠 — 블록힐·두 짝 분리 조건은 유지</td></tr>
              <tr><th>소품</th><td>black road cases and a rolling garment rack</td><td>스툴과 거울 · 의상 랙과 행거 · 케이블 코일 (읽히는 글자·로고 없는 조건은 유지)</td></tr>
              <tr><th>헤어</th><td>a tight high ponytail at the crown</td><td>낮은 묶음머리 · 반묶음 웨이브 · 턱선 단발 (관자·목덜미 잔머리 문장은 유지)</td></tr>
              <tr><th>공간</th><td>a backstage corridor of a TV music show at 2 a.m.</td><td>무대 뒤 대기실 · 리허설이 끝난 무대 앞 · 공연장 지하 로비 (흰 벽과 광택 바닥 하나는 남긴다)</td></tr>
              <tr><th>광</th><td>cool white fluorescent tubes plus a soft pink neon strip</td><td>단일 형광 스트립 · 엘리베이터 홀의 쿨 화이트 · 네온 간판이 섞인 복도 — 얼굴에 하드 섀도가 지지 않는 조건은 유지</td></tr>
            </tbody>
          </table>
        </div>
      </section>

      <section class="block">
        <div class="block-head">
          <div>
            <p class="label">Lecture</p>
            <h2>강의 · 활용 포인트</h2>
            <p class="sub">이 한 세트로 설명할 수 있는 것</p>
          </div>
        </div>
        <ol class="points">
          <li><b>검정 두 겹은 경계로 나눈다</b> — 자켓·스커트가 모두 검정이면 한 덩어리로 붙는다. 크롭 기장, 배꼽 노출, 평면 밴딩, 옆 플랩 포켓을 각각 문장으로 적어 <b>경계를 만든다</b>.</li>
          <li><b>손은 얼굴 옆에서도 살릴 수 있다</b> — 타이트 컷에서 손을 빼는 것만이 답은 아니다. <b>귀 뒤로 머리카락을 넘기는 손</b>은 손가락이 옆으로 서고 손톱이 정면을 향해, 다섯 개가 한 번에 세어지는 구도가 나온다(GUIDE 07).</li>
          <li><b>클로즈업에서는 손을 뺀다</b> — 50mm 턱 높이에서 손을 얹으면 손이 얼굴만 해지고 손가락이 뭉개진다. 3번은 양팔을 아래로 내려 프레임에서 완전히 빼는 쪽이 매번 이긴다.</li>
          <li><b>타이트 컷은 화각으로 얼굴을 지킨다</b> — 허리 위·가슴 위로 바짝 당길 때 24mm를 쓰면 코와 턱이 늘어나 다른 사람처럼 보인다. 35mm·50mm로 남기고 카메라를 가슴·턱 높이에 두면 얼굴이 커도 V라인과 젊은 인상이 유지된다.</li>
          <li><b>20대 얼굴은 '빼는 말'로 잠근다</b> — 확장할 때 인물이 조금씩 성숙해지기 쉬우므로 <code>NO freckles, NO age spots, NO plastic/wax skin smoothing</code>처럼 빼야 할 것을 함께 적어야 20~21세와 피부 결이 유지된다.</li>
          <li><b>걷는 히어로는 '동세'를 문장으로 쪼갠다</b> — "walking" 한 단어로는 서 있는 자세가 나온다. 앞발이 땅에 닿는 순간, 뒤로 뻗은 다리, 스커트 자락이 반대 방향으로 흔들리는 것까지 적어야 걷는 프레임이 나온다.</li>
          <li><b>영상은 4편 중 1편만 히어로</b> — 나머지 3편은 무대사·한 동작. 4번에만 대사와 로우앵글 트래킹을 몰아주면 15초 릴스의 리듬이 산다. 1x 실시간·클린 소스로 뽑아야 편집에서 속도와 소리를 자유롭게 다룰 수 있다.</li>
        </ol>
      </section>
    </section>
  </main>

  <footer>
    <nav class="foot-nav" aria-label="사이트 안내">
      <a href="./index.html">프롬프트</a>
      <a href="./guides.html">가이드북</a>
      <a href="./about.html">소개</a>
      <a href="./privacy.html">개인정보처리방침</a>
      <a href="./sitemap.html">사이트맵</a>
    </nav>
    <span>Prompt Archive · PRM-049</span>
    <span><a href="./guides.html#guide-09">GUIDE 09 동일 인물 고정으로</a> · 2026.12.14 등록</span>
  </footer>
</div>

"""

# ── tail(CUTS 배열 교체) ──
new_cuts = "  var CUTS = [\n"
for n, cap, alt, role in CUTS:
    new_cuts += ("    { file: '%s_%d.png',\n      cap: '<b>컷 %d · %s</b> · %s',\n      alt: '%s' }%s\n"
                 % (IMG, n, n, cap, role, alt, "," if n < 4 else ""))
new_cuts += "  ];"
tail = re.sub(r"  var CUTS = \[.*?\n  \];", new_cuts, tail, flags=re.S)

open(DST, "w", encoding="utf-8").write(head + body + tail)
print("wrote", DST, len(head + body + tail))
