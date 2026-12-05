#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""상세 페이지 '착용 아이템 바로 보기' 카드 + Product 구조화 데이터.
- 실제 판매 상품 링크가 확인된 페이지만 대상.
- data-affiliate 속성으로 제휴 링크 교체 지점을 표시한다.
실행: python3 tools/shop_cards.py
"""
import json
import os
import re

SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

CSS_START = "  /* SHOP:START */"
CSS_END = "  /* SHOP:END */"
CSS = CSS_START + """
  .shop{margin:24px 0 0; padding:16px 18px 18px; border:1px solid var(--line-strong); background:var(--card); border-radius:var(--radius)}
  .shop-label{margin:0 0 4px; font-size:10.5px; letter-spacing:.2em; text-transform:uppercase; font-weight:700; color:var(--accent)}
  .shop h2{margin:0 0 12px; font-size:16px; letter-spacing:-.015em; line-height:1.4}
  .shop-grid{display:grid; grid-template-columns:repeat(auto-fit,minmax(238px,1fr)); gap:10px; margin:0; padding:0; list-style:none}
  .shop-card{display:flex; flex-direction:column; gap:5px; padding:12px 13px 13px; border:1px solid var(--line); border-radius:2px; background:#fff}
  .shop-part{align-self:flex-start; font-size:10px; letter-spacing:.1em; font-weight:700; text-transform:uppercase; color:var(--accent); background:var(--accent-soft); padding:2px 7px; border-radius:2px}
  .shop-name{font-size:13.5px; line-height:1.45; font-weight:600; text-decoration:none; color:var(--ink)}
  .shop-name:hover{color:var(--accent); text-decoration:underline; text-underline-offset:2px}
  .shop-mall{font-size:11.5px; color:var(--ink-faint); line-height:1.5}
  .shop-price{font-size:13px; color:var(--ink-soft); margin-top:auto; padding-top:5px}
  .shop-price s{color:var(--ink-faint); margin-right:6px; font-size:12px}
  .shop-price b{color:var(--ink); font-size:15px; letter-spacing:-.01em}
  .shop-cta{display:block; margin-top:7px; text-align:center; font-size:12.5px; letter-spacing:.02em; text-decoration:none; color:#fff; background:var(--ink); padding:8px 10px; border-radius:2px; transition:.16s ease}
  .shop-cta:hover{background:var(--accent)}
  .shop-note{margin:12px 0 0; font-size:11px; line-height:1.6; color:var(--ink-faint)}
  @media (max-width:720px){
    .shop{padding:14px 14px 16px}
    .shop-grid{grid-template-columns:1fr 1fr; gap:8px}
    .shop-card{padding:10px 11px 11px}
    .shop-name{font-size:12.5px}
    .shop-price b{font-size:14px}
  }
  @media (max-width:520px){
    .shop-grid{grid-template-columns:1fr}
  }
""" + CSS_END

NOTE = ("가격·재고는 2026-12-03 확인 시점의 판매처 화면 기준이며 쿠폰·행사로 달라질 수 있습니다. "
        "현재 링크는 판매처의 일반 상품 페이지이며, 향후 쿠팡 파트너스 등 제휴 프로그램 링크로 전환되면 "
        "이 자리에 제휴 사실과 수수료 지급 여부를 표시합니다.")

# (파일, PRM, [(부위, 상품명, 판매처, 현재가표시, 정가표시or None, 가격숫자, URL)])
DATA = {
    "20261130_아침_오피스_크롭셔츠_차콜그레이미니.html": ("PRM-015", [
        ("상의", "시크 여성 화이트 세미 크롭 셔츠", "느나무드 · 네이버 스마트스토어",
         "24,000원", "27,000원", 24000,
         "https://smartstore.naver.com/neuna-mood/products/8041115837"),
        ("하의", "도톰 하이웨스트 H라인 겨울 울 미니 스커트", "느나무드 · 네이버 스마트스토어",
         "29,000원", "32,000원", 29000,
         "https://smartstore.naver.com/neuna-mood/products/13850809390"),
    ]),
    "20261201_아침_오피스_와인랩니트.html": ("PRM-019", [
        ("원피스", "엑스 랩 골지 니트 긴팔 미니원피스", "아임베이글 · 네이버 스마트스토어",
         "26,900원", None, 26900,
         "https://smartstore.naver.com/imbagel/products/3710367619"),
    ]),
    "20261202_새벽_스트릿_MLB크롭패딩.html": ("PRM-021", [
        ("아우터", "MLB 여성 셔링 후드 크롭패딩 뉴욕양키스 (BLACK)", "MLB 공식몰",
         "249,000원", "299,000원", 249000,
         "https://www.mlb-korea.com/product-detail/3FDJBD666-50BKS"),
        ("모자", "MLB 헤리티지 언스트럭쳐 볼캡 뉴욕양키스 (CREAM)", "MLB 공식몰",
         "17,100원", "36,000원", 17100,
         "https://www.mlb-korea.com/product-detail/7ACPB115N-50CRS"),
        ("하의", "무신사 스탠다드 커먼 브러쉬 와이드 데님 팬츠", "무신사",
         "39,390원", "49,900원", 39390,
         "https://www.musinsa.com/products/4644793"),
        ("신발", "아디다스 삼바 OG (Black)", "아디다스 공식 스토어",
         "104,300원", "149,000원", 104300,
         "https://www.adidas.co.kr/%EC%82%BC%EB%B0%94-og/JR0887.html"),
    ]),
    "20261202_아침_니트셋업_그레이.html": ("PRM-023", [
        ("셋업", "GGPX 페플럼 브이넥 가디건 &amp; 롱 스커트 니트 셋업 (GPDOW008D)", "CJ온스타일",
         "59,900원", "159,000원", 59900,
         "https://display.cjonstyle.com/p/item/2073191210"),
    ]),
    "20261203_새벽_스트릿_올리브집업.html": ("PRM-024", [
        ("아우터", "스투시 FADED GRAPHIC ZIP HOODIE (Washed Olive)", "스투시 코리아 공식몰",
         "245,000원", None, 245000,
         "https://kr.stussy.com/products/118553-faded-graphic-zip-hoodie-washed-olive"),
        ("하의", "칼하트 WIP Jet Cargo Pant Columbia", "칼하트윕 코리아 공식몰",
         "142,800원", "238,000원", 142800,
         "https://www.carhartt-wip.co.kr/products/177063"),
        ("신발", "나이키 에어 포스 1 '07 여성", "나이키 코리아 공식몰",
         "149,000원", None, 149000,
         "https://www.nike.com/kr/t/%EB%82%98%EC%9D%B4%ED%82%A4-%EC%97%90%EC%96%B4-%ED%8F%AC%EC%8A%A4-1-07-%EC%97%AC%EC%84%B1-%EC%8B%A0%EB%B0%9C-oC22E7Fz"),
    ]),
    "20261205_새벽_스트릿_커버낫바시티.html": ("PRM-027", [
        ("아우터", "커버낫 우먼 바시티 자켓 아이보리 (CO2601JK70IV)", "커버낫 공식몰",
         "109,000원", "159,000원", 109000,
         "https://www.covernat.co.kr/product/CO2601JK70IV"),
        ("하의", "아디다스 에센셜 3-스트라이프 라이프스타일 우븐 파라슈트 팬츠 (JE1306)", "아디다스 공식 스토어",
         "75,000원", None, 75000,
         "https://www.adidas.co.kr/%EC%97%90%EC%84%BC%EC%85%9C-3-%EC%8A%A4%ED%8A%B8%EB%9D%BC%EC%9D%B4%ED%94%84-%EB%9D%BC%EC%9D%B4%ED%94%84%EC%8A%A4%ED%83%80%EC%9D%BC-%EC%9A%B0%EB%B8%90-%ED%8C%8C%EB%9D%BC%EC%8A%88%ED%8A%B8-%ED%8C%AC%EC%B8%A0/JE1306.html"),
        ("신발", "푸마 스피드캣 OG (398846_01) PUMA Black-PUMA White", "푸마 공식몰",
         "149,000원", None, 149000,
         "https://kr.puma.com/kr/ko/pd/%EC%8A%A4%ED%94%BC%EB%93%9C%EC%BA%A3-og-%3Cbr%3Espeedcat-og/398846.html"),
        ("모자", "디스이즈네버댓 TNT NEW ERA Cuff Beanie NEYYAN Black", "디스이즈네버댓 공식몰",
         "59,000원", None, 59000,
         "https://thisisneverthat.com/products/fw26-tnt-new-era-cuff-beanie-neyyan"),
    ]),
    "20261205_아침_20대코디_네이비퀼팅블루종.html": ("PRM-029", [
        ("아우터", "루나키후 이토요리 트위드 퀼팅 블루종 (WXJ055NA) NAVY", "무신사",
         "94,610원", "159,000원", 94610,
         "https://www.musinsa.com/products/7399679"),
        ("이너", "커스텀어클락 우먼 슬림 터틀넥 골지 니트 (COWKT006) 버건디", "무신사",
         "29,160원", "49,000원", 29160,
         "https://www.musinsa.com/products/5401976"),
        ("하의", "무신사 스탠다드 우먼 헤비웨이트 하이 웨이스트 와이드 히든 밴딩 슬랙스 라이트 베이지", "무신사",
         "41,890원", "59,900원", 41890,
         "https://www.musinsa.com/products/2792610"),
        ("신발", "솔트앤초콜릿 스퀘어 토 베이직 스판 앵클부츠 (412246018) 블랙", "무신사",
         "52,960원", "89,000원", 52960,
         "https://www.musinsa.com/products/2785378"),
    ]),
    "20261206_새벽_스트릿_노스페이스눕시.html": ("PRM-030", [
        ("아우터", "노스페이스 여성 2000 눕시 자켓 (NJ1DR92B) BROWN_SUGAR", "노스페이스 공식몰",
         "349,000원", "399,000원", 349000,
         "https://www.thenorthfacekorea.co.kr/product/NJ1DR92B"),
        ("하의", "디키즈 캔버스 더블니 카고 팬츠 (Dark Brown)", "무신사",
         "119,200원", "149,000원", 119200,
         "https://www.musinsa.com/products/5419341"),
        ("신발", "아식스 젤 카야노 14 (1201A019.107) WHITE/SLATE GREY", "아식스 공식 온라인스토어",
         "189,000원", None, 189000,
         "https://www.asics.co.kr/p/AKR_112539372-107"),
    ]),
    "20261203_아침_20대코디_브라운무스탕.html": ("PRM-026", [
        ("아우터", "8 seconds 리버시블 하이넥 숏 무스탕 (356X3VCM2D)", "SSF SHOP",
         "149,900원", None, 149900,
         "https://www.ssfshop.com/8-seconds/GM0026101658931/good"),
        ("이너", "무신사 스탠다드 우먼즈 리브드 슬림 터틀넥 니트 (MWJWL9Z01-IV)", "무신사",
         "32,310원", "35,900원", 32310,
         "https://www.musinsa.com/products/1595553"),
        ("하의", "무신사 스탠다드 우먼즈 스트레이트 데님 팬츠 (MWANP0Z06-LI)", "무신사",
         "37,430원", "49,900원", 37430,
         "https://www.musinsa.com/products/2124427"),
        ("신발", "무신사 스탠다드 라운드 로우 컷 인젝션 첼시 부츠 (블랙)", "무신사",
         "69,890원", "99,900원", 69890,
         "https://www.musinsa.com/products/4161545"),
    ]),
}


def cards_html(items):
    out = []
    for part, name, mall, now, was, num, url in items:
        price = ('<s>%s</s> <b>%s</b>' % (was, now)) if was else ('<b>%s</b>' % now)
        out.append(
            '          <li class="shop-card">\n'
            '            <span class="shop-part">%s</span>\n'
            '            <a class="shop-name" href="%s" target="_blank" rel="noopener sponsored nofollow" data-affiliate="direct">%s</a>\n'
            '            <span class="shop-mall">%s</span>\n'
            '            <span class="shop-price">%s</span>\n'
            '            <a class="shop-cta" href="%s" target="_blank" rel="noopener sponsored nofollow" data-affiliate="direct">상품 보기 &rarr;</a>\n'
            '          </li>' % (part, url, name, mall, price, url))
    return "\n".join(out)


def section(prm, items, ident, heading):
    return (
        '<!-- SHOP-%(id)s:START (data-affiliate: 제휴 링크 교체 지점) -->\n'
        '      <section class="shop" id="shop-%(sid)s" aria-label="착용 아이템">\n'
        '        <p class="shop-label">Shop the look · %(prm)s</p>\n'
        '        <h2>%(heading)s</h2>\n'
        '        <ul class="shop-grid">\n%(cards)s\n        </ul>\n'
        '        <p class="shop-note">%(note)s</p>\n'
        '      </section>\n'
        '      <!-- SHOP-%(id)s:END -->'
    ) % {"id": ident, "sid": "top" if ident == "TOP" else "bottom", "prm": prm,
         "heading": heading, "cards": cards_html(items), "note": NOTE}


def product_ld(items):
    els = []
    for i, (part, name, mall, now, was, num, url) in enumerate(items, 1):
        els.append({
            "@type": "ListItem",
            "position": i,
            "item": {
                "@type": "Product",
                "name": re.sub("&amp;", "&", name),
                "description": part + " · " + mall,
                "url": url,
                "offers": {
                    "@type": "Offer",
                    "price": str(num),
                    "priceCurrency": "KRW",
                    "url": url,
                    "availability": "https://schema.org/InStock",
                },
            },
        })
    return {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": "이 컷의 착용 아이템",
        "numberOfItems": len(els),
        "itemListElement": els,
    }


def main():
    for fname, (prm, items) in DATA.items():
        path = os.path.join(SITE, fname)
        s = open(path, encoding="utf-8").read()
        # 멱등: 기존 블록 제거
        s = re.sub(r"<!-- SHOP-TOP:START.*?<!-- SHOP-TOP:END -->\n\n", "", s, flags=re.S)
        s = re.sub(r"\n\s*<!-- SHOP-BOTTOM:START.*?<!-- SHOP-BOTTOM:END -->", "", s, flags=re.S)
        s = re.sub(r"<!-- SHOP-LD:START.*?<!-- SHOP-LD:END -->\n?", "", s, flags=re.S)
        s = re.sub(re.escape(CSS_START) + r".*?" + re.escape(CSS_END) + r"\n?", "", s, flags=re.S)

        top = section(prm, items, "TOP", "🛍️ 착용 아이템 바로 보기")
        bottom = section(prm, items, "BOTTOM", "🛍️ 이 컷의 착용 아이템")

        # 1) CSS
        if "</style>" not in s:
            raise SystemExit("no </style>: " + fname)
        s = s.replace("</style>", CSS + "</style>", 1)

        # 2) 상단: 스펙 표 바로 뒤
        anchor = "</dl>\n      </div>\n"
        if anchor not in s:
            raise SystemExit("no specs anchor: " + fname)
        s = s.replace(anchor, anchor + "\n" + top + "\n", 1)

        # 3) 하단: 본문(.detail) 마지막 블록 뒤
        tail = "\n    </section>\n  </main>"
        if tail not in s:
            raise SystemExit("no main anchor: " + fname)
        s = s.replace(tail, "\n" + bottom + tail, 1)

        # 4) Product 구조화 데이터
        ld = ("""<!-- SHOP-LD:START -->
<script type="application/ld+json">
%s
</script>
<!-- SHOP-LD:END -->""" % json.dumps(product_ld(items), ensure_ascii=False, indent=2))
        s = s.replace("<!-- SEO:END -->", "<!-- SEO:END -->\n" + ld, 1)
        open(path, "w", encoding="utf-8").write(s)
        print("ok", fname, len(items), "items")


if __name__ == "__main__":
    main()
