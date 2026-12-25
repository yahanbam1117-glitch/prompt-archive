/* ============================================================
   re:look v2 — 공통 영상 프롬프트 2모듈
   ------------------------------------------------------------
   ① 15초 공통 랜덤 점프샷  (jumpcut15s)
       - PRM-070 실측 검증 구조: 고정/변동 분리 + 정박 8샷 +
         eyes arrive first + 매치컷 + 카운트 고정 + 손바닥 암전 엔딩
   ② 10초 원테이크 여친짤  (onetake10s)
       - 컷 전환 없이 시선·호흡·살짝 턴·미소 중심의 가벼운 자연 모션

   공통 본문은 이 파일 한 곳에서만 관리합니다.
   각 페이지는 <section class="relook-video-modules"
        data-video-vars='{"outfit":"...","setting":"...","prop":"...","mood":"..."}'>
   컨테이너로 의상·배경·소품·분위기 변수 4줄만 가집니다.
   (data-vars 속성도 같은 형식으로 읽습니다.)

   템플릿을 고치면 다음 배포부터 전 페이지에 동시에 반영됩니다.
   ============================================================ */
(function () {
  'use strict';

  /* ── 변수 기본값 ─────────────────────────────────────── */
  var DEFAULT_VARS = {
    outfit: 'the exact outfit from the reference image — same garments, colors, fit and accessories',
    setting: 'the same place and background as the reference image',
    prop: 'no extra handheld prop — only the pieces she is already wearing in the reference image',
    mood: 'natural, composed on-camera presence — soft eyes, easy confidence'
  };

  /* ── 랜덤 변주 풀 (시드 고정 → 페이지마다 다른 조합, 다시 뽑기 가능) ── */
  var POOL_SHOT03 = [
    'TWO FINGERS TO LENS: 35mm waist-up shot; she raises her left hand in a playful narrow V toward the lens until her fingertips soften in the foreground while one sharp eye locks onto the camera behind them. Cut directly on the forward motion.',
    'HAIR BEHIND THE EAR: 35mm waist-up shot; she slides a loose strand back behind her ear without breaking eye contact, her shoulder turning toward the lens as light rolls across her cheek. Cut on the turn.',
    'COLLAR TOUCH: 35mm waist-up shot; she lifts her right hand and rests two fingertips on the neckline at her collarbone, chin lowering a fraction, cool eyes lifting to the lens. Cut as the hand arrives.',
    'OVER-THE-SHOULDER GLANCE: 35mm waist-up shot; she turns her shoulder three-quarters away and glances back over it into the lens, hair swinging across her back, one hand resting at her hip. Cut at the peak of the turn.'
  ];

  var POOL_SHOT06 = [
    'HAIR SWAY & POSE SHIFT: still 35mm medium shot; she slides her left fingertips once behind her ear, turns her shoulders diagonally to show the tailored silhouette, briefly gives a cool composed pout, then softens into a faint confident half-smile.',
    'DIAGONAL HALF-TURN: still 35mm medium shot; she shifts her weight onto one leg and turns her body a diagonal half-turn to show the outfit line, then looks back into the lens as a faint smile arrives.',
    'SMALL STEP & SWAY: still 35mm medium shot; one small relaxed step to the side, arms loose, hair and hem swaying with the motion, eyes drifting back to the lens.',
    'SLOW BREATH & BLINK: still 35mm medium shot; she holds the frame, takes one slow breath, blinks once and lifts her chin a touch higher, a quiet half-smile at the corner of her mouth.'
  ];

  var POOL_BEAT25 = [
    'a soft loose strand slips across her cheek and she tucks it behind her ear without breaking eye contact, her head tilting a little.',
    'she turns her shoulders a quarter toward the light to show the outfit line, then rolls back to face the lens.',
    'she lifts one hand and rests her fingertips lightly on the collar at her neck, then lets the hand fall out of frame.',
    'a barely-there laugh lights her eyes; she glances down and then back up with a brighter half-smile.'
  ];

  var POOL_BEAT57 = [
    'she steps half a pace closer, chin lifting, the background dropping into a softer blur as her eyes sparkle.',
    'she rocks gently on her feet, hair swaying with the motion, mouth corners lifting as she holds the gaze.',
    'she tilts her head to one side, tucking her chin, and gives one slow lingering blink.',
    'she turns her head a fraction to the side, then turns back with a small nod and a warm private smile.'
  ];

  /* ── 마스터 템플릿 ───────────────────────────────────── */
  function buildJumpcut15s(v, picks) {
    return [
      'Create one photorealistic vertical 9:16 fashion film, exactly 15.00 seconds, 24 fps, starting in motion from the reference image. Cast the adult Korean woman in the photo as the only performer. IDENTITY AND CONTINUITY LOCK: keep her exact face shape, eyes, lips, jawline, complexion, age and hairstyle from the reference image. OUTFIT: ' + v.outfit + '. SETTING: ' + v.setting + '. PROP: ' + v.prop + '. MOOD: ' + v.mood + '. Zero background drift. Soft natural skin texture with visible pores, crisp catchlights, realistic fabric and leather sheen, grounded contact shadows. No speech, no singing, no lip sync, no flash strobe, no flicker.',
      '',
      'PRECISE SHOT-BY-SHOT TIMELINE (viewer perspective, crisp hard cuts on the beat; COUNT LOCK — exactly 8 shots at 1.750 / 3.250 / 4.750 / 6.750 / 8.250 / 10.250 / 12.500 / 14.833, never add or drop a cut):',
      '[0.000-1.750s] SHOT 01 — OPENING STANCE: 24mm low-angle full body matching the reference frame; subtle breathing, slow confident push-in, calm faint smile.',
      '[1.750-3.250s] SHOT 02 — EYES ARRIVE FIRST: clean hard cut to 50mm tight three-quarter portrait; her head starts turned slightly to the side, her eyes snap back to the lens first, then her face turns smoothly through natural rim light, loose wispy strands shifting softly.',
      '[3.250-4.750s] SHOT 03 — ' + picks.shot03,
      '[4.750-6.750s] SHOT 04 — LOW-ANGLE STRIDE & DETAIL: hard cut to ankle-height 24mm wide shot looking slightly up; she takes two crisp steps forward along the ground, heels firmly planted with crisp heel clicks, legs long and clearly separated, hair and hem swaying naturally with the stride.',
      '[6.750-8.250s] SHOT 05 — MATCH CUT MACRO: rush tightly onto the fabric and hardware texture of the outfit until it fills the frame for a split second at 7.50s; on the bass drop at 7.625s, snap back smoothly to a centered head-to-thigh 35mm framing as warm rim light blooms behind her.',
      '[8.250-10.250s] SHOT 06 — ' + picks.shot06,
      '[10.250-12.500s] SHOT 07 — 180-DEGREE PIVOT WALK: hard cut to 24mm slightly low wide shot; she walks smoothly away, hair swinging naturally, pauses, glances back over her shoulder directly into the lens with luminous eye contact.',
      '[12.500-15.000s] SHOT 08 — GOODBYE & BLACKOUT: 50mm intimate close-up, soft background bokeh behind her, slow relaxed movement. She raises her right palm toward the camera with a warm private smile; at 13.75s her hand advances toward the lens, crosses her face at 14.25s, fills the lens softly out of focus at 14.50s darkening the frame, then cuts cleanly to pure black at 14.833s and holds black. No end card.',
      '',
      'AUDIO: Original instrumental only — sleek modern K-pop electronic runway groove with tight bassline, subtle crisp hi-hats, soft camera shutter clicks on hard cuts, distant muted heel clicks during SHOT 04, deep downbeat drop at 7.625s, clean fade on black. No speech, no vocals.',
      '',
      'STRICT CONSISTENCY & QUALITY CONTROL: One adult performer. One outfit. One prop set exactly as locked. One 180-degree pivot. Prioritize facial identity, crisp eye contact, natural finger joints, the fabric match cut and the final palm blackout. Avoid face drift, extra limbs, warped hands, plastic skin smoothing, bag clipping into legs, random spins, split screens, text, logos, watermarks.'
    ].join('\n');
  }

  function buildOnetake10s(v, picks) {
    return [
      '9:16 vertical, 10.00s, 30fps, 1x real-time, silent, no text/music, no flash/strobe/flicker; keep her exact face, hair, outfit and setting from the first frame. One handheld one-take, no cuts, no zoom, no fade-out; gentle natural sway with soft focus breathing, an intimate arm\'s-length girlfriend-camera distance. OUTFIT: ' + v.outfit + '. SETTING: ' + v.setting + '. PROP: ' + v.prop + '. MOOD: ' + v.mood + '.',
      '0.0-2.5s: 35mm eye-level, close three-quarter framing; she looks just past the lens with a soft breath, then her eyes drift into the camera as a small warm smile starts.',
      '2.5-5.0s: ' + picks.beat25,
      '5.0-7.5s: ' + picks.beat57,
      '7.5-10.0s: she settles back to the lens, eyes locked, faint closed-lip smile widening a touch; one slow blink; last 0.5s still.',
      'LOCK: the same background stays behind her; zero background drift. NEGATIVE: face drift, outfit change, warped fingers, plastic skin, slow motion, flash, strobe, subtitles, logo.'
    ].join('\n');
  }

  /* ── 모듈 정의 (카드 순서 = 이 배열 순서) ──────────────── */
  var MODULES = [
    {
      id: 'jumpcut15s',
      no: '①',
      title: '15초 공통 랜덤 점프샷',
      meta: '9:16 · 15.00초 · 24fps · 8컷 점프 · 정박 타임코드 · 무대사',
      chips: ['15초', '8 SHOTS', 'EYES ARRIVE FIRST', '매치컷', '손바닥 암전'],
      points: [
        '<b>의도</b> — 고정 타임코드 8샷(0.000~15.000초)에 옷·배경·소품은 잠그고, 컷마다 앵글과 동작만 바꿔 같은 인물의 다른 장면을 이어 붙입니다. 의상·배경·소품·분위기 4줄만 갈아끼우면 어떤 회차든 그대로 재사용합니다.',
        '<b>기법</b> — 2번 컷 eyes arrive first(눈이 먼저 도착) · 7.5초 매치컷과 7.625초 드롭 · 14.833초 손바닥 암전까지, 시선이 먼저 닿고 깔끔하게 검게 닫히는 구조로 15초를 완성합니다.'
      ],
      build: function (v, rnd) {
        return buildJumpcut15s(v, {
          shot03: POOL_SHOT03[Math.floor(rnd() * POOL_SHOT03.length)],
          shot06: POOL_SHOT06[Math.floor(rnd() * POOL_SHOT06.length)]
        });
      }
    },
    {
      id: 'onetake10s',
      no: '②',
      title: '10초 원테이크 여친짤',
      meta: '9:16 · 10.00초 · 30fps · 원테이크 · 무컷 · 무대사',
      chips: ['10초', 'ONE TAKE', 'NO CUT', '여친시점', '자연 모션'],
      points: [
        '<b>의도</b> — 컷 전환 없이 시선·호흡·살짝 턴·미소만으로 10초를 버티는 원테이크입니다. 폰을 든 친구가 바짝 붙어 찍어 준 듯한 친밀한 거리감이 핵심입니다.',
        '<b>기법</b> — 카메라가 인물의 작은 움직임을 천천히 따라가고 마지막 0.5초는 정지, 무대사·무깜빡임으로 AI 티를 줄입니다. 변수 4줄만 갈아끼워 그대로 재사용합니다.'
      ],
      build: function (v, rnd) {
        return buildOnetake10s(v, {
          beat25: POOL_BEAT25[Math.floor(rnd() * POOL_BEAT25.length)],
          beat57: POOL_BEAT57[Math.floor(rnd() * POOL_BEAT57.length)]
        });
      }
    }
  ];

  /* ── 유틸 ────────────────────────────────────────────── */
  function hashStr(s) {
    var h = 2166136261 >>> 0;
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }

  function parseVars(el) {
    var raw = el.getAttribute('data-video-vars');
    if (!raw) raw = el.getAttribute('data-vars');
    var out = {};
    for (var k in DEFAULT_VARS) out[k] = DEFAULT_VARS[k];
    if (!raw) return out;
    try {
      var obj = JSON.parse(raw);
      if (obj && typeof obj === 'object') {
        for (var key in DEFAULT_VARS) {
          if (typeof obj[key] === 'string' && obj[key].trim()) out[key] = obj[key].trim();
        }
      }
    } catch (e) { /* 변수 JSON이 깨져도 기본값으로 렌더 */ }
    return out;
  }

  function pageSeed(el) {
    var m = /PRM-\d+/.exec(document.title || '');
    if (m) return m[0];
    return el.getAttribute('data-seed') || location.pathname;
  }

  function copyText(text, done, fail) {
    var fallback = function () {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.top = '-1000px';
      document.body.appendChild(ta);
      ta.select();
      try { document.execCommand('copy'); done(); }
      catch (err) { if (fail) fail(); }
      document.body.removeChild(ta);
    };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done).catch(fallback);
    } else {
      fallback();
    }
  }

  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* ── 카드 1개 렌더 ───────────────────────────────────── */
  function renderCard(container, mod, vars, seedBase, variation) {
    var rnd = mulberry32(hashStr(seedBase + '|' + mod.id + '|' + variation));
    var text = mod.build(vars, rnd);

    var card = el('article', 'rvm-card');
    card.setAttribute('data-module', mod.id);

    var head = el('div', 'rvm-head');
    var headL = el('div');
    headL.appendChild(el('h3', 'rvm-title', mod.no + ' ' + mod.title));
    headL.appendChild(el('p', 'rvm-meta', mod.meta));
    var chips = el('p', 'rvm-chips');
    mod.chips.forEach(function (c) { chips.appendChild(el('span', 'rvm-chip', c)); });
    headL.appendChild(chips);
    head.appendChild(headL);
    var len = el('span', 'rvm-len', text.length.toLocaleString('ko-KR') + '자');
    head.appendChild(len);
    card.appendChild(head);

    var pts = el('ul', 'rvm-points');
    mod.points.forEach(function (p) {
      var li = document.createElement('li');
      li.innerHTML = p; /* 내부 상수 문자열만 사용 */
      pts.appendChild(li);
    });
    card.appendChild(pts);

    var vd = document.createElement('details');
    vd.className = 'rvm-vars';
    var vs = document.createElement('summary');
    vs.textContent = '이 페이지 변수 4줄 보기';
    vd.appendChild(vs);
    var dl = document.createElement('dl');
    [['의상', vars.outfit], ['배경', vars.setting], ['소품', vars.prop], ['분위기', vars.mood]].forEach(function (pair) {
      dl.appendChild(el('dt', null, pair[0]));
      dl.appendChild(el('dd', null, pair[1]));
    });
    vd.appendChild(dl);
    card.appendChild(vd);

    var box = el('div', 'rvm-prompt');
    var pre = el('pre');
    pre.textContent = text;
    box.appendChild(pre);
    card.appendChild(box);

    var actions = el('div', 'rvm-actions');
    var btnCopy = el('button', 'rvm-btn', '프롬프트 복사');
    btnCopy.type = 'button';
    btnCopy.setAttribute('data-rvm-copy', mod.id);
    var btnShuffle = el('button', 'rvm-btn rvm-btn-ghost', '다른 변주 뽑기 ↻');
    btnShuffle.type = 'button';
    btnShuffle.setAttribute('data-rvm-shuffle', mod.id);
    var vlab = el('span', 'rvm-variation', '변주 #' + (variation + 1));
    actions.appendChild(btnCopy);
    actions.appendChild(btnShuffle);
    actions.appendChild(vlab);
    card.appendChild(actions);

    btnCopy.addEventListener('click', function () {
      var label = btnCopy.textContent;
      var done = function () {
        btnCopy.textContent = '복사됨 ✓';
        btnCopy.classList.add('is-done');
        setTimeout(function () { btnCopy.textContent = label; btnCopy.classList.remove('is-done'); }, 1600);
      };
      var fail = function () { btnCopy.textContent = '복사 실패 — 직접 선택'; setTimeout(function () { btnCopy.textContent = label; }, 1800); };
      copyText(pre.textContent, done, fail);
    });

    btnShuffle.addEventListener('click', function () {
      var next = variation + 1 + Math.floor(Math.random() * 7);
      var rnd2 = mulberry32(hashStr(seedBase + '|' + mod.id + '|' + next + '|' + Math.floor(Math.random() * 1e6)));
      var text2 = mod.build(vars, rnd2);
      pre.textContent = text2;
      len.textContent = text2.length.toLocaleString('ko-KR') + '자';
      vlab.textContent = '변주 #' + (next + 1);
      variation = next;
    });

    return card;
  }

  function renderContainer(container) {
    var vars = parseVars(container);
    var seedBase = pageSeed(container);
    var grid = container.querySelector('.rvm-grid');
    if (!grid) {
      grid = el('div', 'rvm-grid');
      container.appendChild(grid);
    }
    grid.innerHTML = '';
    var variation = hashStr(seedBase) % 4;
    MODULES.forEach(function (mod) {
      grid.appendChild(renderCard(container, mod, vars, seedBase, variation));
    });
  }

  function renderAll() {
    var list = document.querySelectorAll('.relook-video-modules');
    for (var i = 0; i < list.length; i++) {
      try { renderContainer(list[i]); } catch (e) {
        var msg = el('p', 'rvm-error', '영상 모듈을 표시하지 못했습니다. 페이지를 새로고침해 주세요.');
        if (!list[i].querySelector('.rvm-error')) list[i].appendChild(msg);
      }
    }
  }

  window.RELOOK_VIDEO = { modules: MODULES, renderAll: renderAll };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', renderAll);
  } else {
    renderAll();
  }
})();
