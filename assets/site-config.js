/* ============================================================
   re:look v2 — 공통 설정 (광고 슬롯 중앙 제어 · 메인 목록 설정)
   ------------------------------------------------------------
   광고를 켤 때는 ads.enabled = true 로 바꾸고,
   슬롯 이름별로 애드센스 광고 단위 ID(숫자) 또는 HTML 코드를 채웁니다.
     - ads.provider === 'adsense' 이고 client 가 채워져 있고
       slots[name] 이 숫자면 → <ins class="adsbygoogle"> 자동 삽입
     - 그 밖의 문자열이면 → 그대로 HTML 로 삽입
   enabled 가 false 이거나 슬롯 코드가 비어 있으면
   .ad-slot 은 display:none (여백·높이 0px) 그대로 남습니다.
   페이지에는 <div class="ad-slot" data-slot="슬롯이름"></div> 자리표시자만 둡니다.
   ============================================================ */
(function () {
  'use strict';

  var CONFIG = {
    ads: {
      enabled: false,
      provider: 'adsense',
      client: '',
      slots: {
        'home-top': '',
        'home-infeed': '',
        'home-bottom': '',
        'detail-after-gallery': '',
        'detail-after-copy': '',
        'detail-bottom': '',
        'library-top': '',
        'library-list': '',
        'library-bottom': ''
      }
    },
    index: { pageSize: 12, mode: 'loadmore' },

    /* ── 라이브러리 멤버십 스위치 (설계만 · 현재 비활성) ────────────────
       지금은 전체 무료 공개 단계라 enabled: false 그대로 둡니다.
       나중에 유료화를 켤 때는
         1) enabled: true
         2) checkoutUrl 에 결제/구독 페이지 주소를 채우고
         3) 라이브러리 항목 JSON 의 tier 를 "free" / "pro" 로 나눈 뒤
            freePreviewCount 개까지만 무료 열람, 이후는 tier === "pro" 잠금
       으로 동작합니다. 지금은 어떤 결제창·가격표도 노출하지 않습니다. */
    membership: {
      enabled: false,
      checkoutUrl: '',
      freePreviewCount: 20,
      badgeLabel: '무료 실전 도구 · 모든 기능 무료',
      planName: 'Library Pro',
      /* 항목 데이터의 tier 값 규칙: "free" = 무료 공개, "pro" = 유료화 시 잠금 대상.
         enabled: false 인 동안에는 tier 와 관계없이 전 항목이 무료로 열립니다. */
      tierRules: {
        free: '전체 무료 공개 (현재 기본값)',
        pro: '유료화 시 freePreviewCount 다음 항목부터 잠금 · 전체 열람'
      }
    }
  };

  window.RELOOK_CONFIG = CONFIG;

  var BASE_CSS = '.ad-slot{display:none;margin:0;padding:0}' +
    '.ad-slot--active{display:block;margin:24px auto;text-align:center}';

  function ensureBaseStyle() {
    if (document.getElementById('relook-ad-base')) return;
    var st = document.createElement('style');
    st.id = 'relook-ad-base';
    st.textContent = BASE_CSS;
    (document.head || document.documentElement).appendChild(st);
  }

  var adsenseLoaded = false;
  function loadAdsenseScript() {
    if (adsenseLoaded || !CONFIG.ads.client) return;
    adsenseLoaded = true;
    var s = document.createElement('script');
    s.async = true;
    s.setAttribute('data-ad-client', CONFIG.ads.client);
    s.src = 'https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=' + encodeURIComponent(CONFIG.ads.client);
    s.crossOrigin = 'anonymous';
    document.head.appendChild(s);
  }

  function fillSlot(el, name, code) {
    var ads = CONFIG.ads;
    if (el.getAttribute('data-ad-filled') === '1') return;
    if (ads.provider === 'adsense' && /^\d+$/.test(code) && ads.client) {
      loadAdsenseScript();
      var ins = document.createElement('ins');
      ins.className = 'adsbygoogle';
      ins.style.display = 'block';
      ins.setAttribute('data-ad-client', ads.client);
      ins.setAttribute('data-ad-slot', code);
      ins.setAttribute('data-ad-format', 'auto');
      ins.setAttribute('data-full-width-responsive', 'true');
      el.appendChild(ins);
      try { (window.adsbygoogle = window.adsbygoogle || []).push({}); } catch (e) {}
    } else {
      el.innerHTML = code;
    }
    el.setAttribute('data-ad-filled', '1');
    el.setAttribute('data-ad-slot-name', name);
  }

  function sync() {
    ensureBaseStyle();
    var enabled = !!(CONFIG.ads && CONFIG.ads.enabled);
    var slots = document.querySelectorAll('.ad-slot[data-slot]');
    for (var i = 0; i < slots.length; i++) {
      var el = slots[i];
      var name = el.getAttribute('data-slot') || '';
      var code = (CONFIG.ads.slots && CONFIG.ads.slots[name]) || '';
      var on = enabled && !!String(code).trim();
      if (!on) {
        el.classList.remove('ad-slot--active');
        continue;
      }
      fillSlot(el, name, String(code).trim());
      el.classList.add('ad-slot--active');
    }
  }

  window.RELOOK_ADS = { config: CONFIG, sync: sync };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', sync);
  } else {
    sync();
  }
  window.addEventListener('load', sync);

  /* 메인 목록처럼 나중에 .ad-slot 을 동적으로 넣는 페이지 대응 */
  if (window.MutationObserver) {
    try {
      new MutationObserver(function () { sync(); })
        .observe(document.documentElement, { childList: true, subtree: true });
    } catch (e) {}
  }
})();
