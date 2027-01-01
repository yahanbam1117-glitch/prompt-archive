/**
 * re:look 의상 자동 분석 API — Cloudflare Pages Function
 * POST /api/analyze-outfit
 *
 * 요청 JSON:
 *   { image: "<base64 data 또는 dataURL>", mimeType?: "image/jpeg",
 *     colorHints?: [{ name_ko, name_en, hex }] }
 *
 * 응답 JSON (성공):
 *   { ok: true, ko, en, items_ko: [...], summary_ko, model }
 * 응답 JSON (실패):
 *   { ok: false, code, message }
 *
 * 환경변수:
 *   GEMINI_API_KEY  (필수)  — Cloudflare Pages 프로젝트 Settings > Environment variables
 *   GEMINI_MODEL    (선택)  — 기본값 "gemini-2.5-flash"
 *
 * 보안:
 *   - 같은 도메인(re-look.pages.dev · *.re-look.pages.dev · localhost · 127.0.0.1)만 CORS 허용
 *   - 이미지는 base64 디코딩 추정 4MB 이하, jpeg/png/webp/gif만 허용
 *   - API 키·내부 스택트레이스는 어떤 응답에도 넣지 않는다
 *   - 이미지는 Gemini API로 일회성 전달만 하고 어디에도 저장하지 않는다
 */

const ALLOWED_ORIGINS = [
  /^https:\/\/re-look\.pages\.dev$/i,
  /^https:\/\/[a-z0-9-]+\.re-look\.pages\.dev$/i,
  /^http:\/\/localhost(:\d{1,5})?$/i,
  /^http:\/\/127\.0\.0\.1(:\d{1,5})?$/i
];

const ALLOWED_MIME = ['image/jpeg', 'image/png', 'image/webp', 'image/gif'];
const MAX_DECODED_BYTES = 4 * 1024 * 1024;
const MAX_BASE64_CHARS = Math.ceil(MAX_DECODED_BYTES / 3) * 4;
const DEFAULT_MODEL = 'gemini-3.5-flash-lite';
// 기본/지정 모델이 제공 종료(NOT_FOUND)되면 이 순서로 대체 모델을 시도한다.
const FALLBACK_MODELS = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-flash-lite-latest'];
const GEMINI_TIMEOUT_MS = 25000;

function isAllowedOrigin(origin) {
  if (!origin) return false;
  for (let i = 0; i < ALLOWED_ORIGINS.length; i++) {
    if (ALLOWED_ORIGINS[i].test(origin)) return true;
  }
  return false;
}

function baseHeaders(origin) {
  const headers = {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'Vary': 'Origin',
    'X-Content-Type-Options': 'nosniff'
  };
  if (origin && isAllowedOrigin(origin)) {
    headers['Access-Control-Allow-Origin'] = origin;
    headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS';
    headers['Access-Control-Allow-Headers'] = 'Content-Type';
  }
  return headers;
}

function jsonOk(body, status, origin) {
  return new Response(JSON.stringify(body), { status: status || 200, headers: baseHeaders(origin) });
}

function jsonFail(code, message, status, origin, extra) {
  const body = { ok: false, code: code, message: message };
  if (extra && typeof extra === 'object') {
    Object.keys(extra).forEach(function (k) { body[k] = extra[k]; });
  }
  return new Response(JSON.stringify(body), { status: status || 400, headers: baseHeaders(origin) });
}

/** Origin 헤더가 없으면 직접 호출(curl 등)로 보고 허용한다. 브라우저에서 온 요청은 허용 목록만 통과. */
function checkOrigin(request) {
  const origin = request.headers.get('Origin') || '';
  if (!origin) return { ok: true, origin: '', direct: true };
  if (isAllowedOrigin(origin)) return { ok: true, origin: origin, direct: false };
  return { ok: false, origin: origin, direct: false };
}

function cleanText(value, maxLen) {
  if (typeof value !== 'string') return '';
  return value.replace(/\s+/g, ' ').trim().slice(0, maxLen || 600);
}

function parseModelJson(text) {
  let t = String(text == null ? '' : text).trim();
  if (!t) return null;
  t = t.replace(/^```(?:json)?\s*/i, '').replace(/```\s*$/i, '').trim();
  try { return JSON.parse(t); } catch (e) {}
  const start = t.indexOf('{');
  const end = t.lastIndexOf('}');
  if (start !== -1 && end > start) {
    try { return JSON.parse(t.slice(start, end + 1)); } catch (e) {}
  }
  return null;
}

function buildColorHintText(colorHints) {
  if (!Array.isArray(colorHints) || !colorHints.length) return '';
  const lines = [];
  colorHints.slice(0, 5).forEach(function (c) {
    if (!c || typeof c !== 'object') return;
    const hex = cleanText(c.hex, 9);
    if (!/^#[0-9a-fA-F]{6}$/.test(hex)) return;
    const ko = cleanText(c.name_ko, 24);
    const en = cleanText(c.name_en, 32);
    lines.push('- ' + hex + (ko ? ' ' + ko : '') + (en ? ' (' + en + ')' : ''));
  });
  if (!lines.length) return '';
  return '\nReference colors sampled from the photo (approximate, use only as a hint):\n' + lines.join('\n') + '\n';
}

const SYSTEM_PROMPT = [
  'You are a fashion stylist and prompt engineer for photorealistic AI image generation.',
  'Read the attached photo and describe ONLY the outfit — clothing, fabric, fit, silhouette, details, shoes, bags, accessories and color combination.',
  'Never describe or mention the person, face, hair, body shape, identity, background, pose, camera, or lighting.',
  'Return strict JSON only. Do not include any text before or after the JSON.'
].join(' ');

function buildUserPrompt(colorHintText) {
  return [
    'Analyze the outfit in this photo and return JSON with exactly these keys:',
    '{"ko": "1-2 sentence Korean outfit prompt", "en": "English outfit prompt as comma-separated descriptive tags", "items_ko": ["상의: ...", "하의: ..."], "summary_ko": "short Korean title (20 characters or fewer)"}',
    '',
    'Rules:',
    '- "ko": natural Korean, 1-2 sentences, ready to paste into an image-generation prompt. Cover outerwear, top, bottom or dress, fabric/texture, fit/silhouette, details, shoes, bag, accessories and the overall color combination.',
    '- "en": comma-separated English descriptive tags covering the same points (outerwear, top, bottom or dress, fabric, fit, details, shoes, bag, accessories, color palette). Do not write full sentences.',
    '- "items_ko": one entry per visible garment or accessory, in the form "분류: 묘사" (for example "아우터: ...", "상의: ...", "하의: ...", "원피스: ...", "신발: ...", "가방: ...", "액세서리: ..."). Include only what is actually visible.',
    '- "summary_ko": short Korean title of 20 characters or fewer, for example "아이보리 니트·카멜 코트".',
    '- Describe clothing only. Never mention the person, face, hair, body, background, pose, or lighting.',
    '- Do not guess brand names or logos or text. If a logo or text is visible, describe it as "no logos".',
    '- If part of the outfit is unclear, describe it generally and do not invent specific details.'
  ].join('\n') + '\n' + colorHintText;
}

function failMissingKey(origin) {
  return jsonFail('missing_api_key', 'API 키가 아직 설정되지 않았습니다.', 503, origin);
}

/**
 * OPTIONS /api/analyze-outfit — CORS preflight
 */
export async function onRequestOptions(context) {
  const request = context && context.request;
  const origin = (request && request.headers.get('Origin')) || '';
  const headers = { 'Cache-Control': 'no-store', 'Vary': 'Origin' };
  if (origin) {
    if (!isAllowedOrigin(origin)) {
      return new Response(null, { status: 403, headers: headers });
    }
    headers['Access-Control-Allow-Origin'] = origin;
  }
  headers['Access-Control-Allow-Methods'] = 'POST, OPTIONS';
  headers['Access-Control-Allow-Headers'] = 'Content-Type';
  headers['Access-Control-Max-Age'] = '86400';
  return new Response(null, { status: 204, headers: headers });
}

/**
 * POST /api/analyze-outfit
 */
export async function onRequestPost(context) {
  const request = context && context.request;
  const env = (context && context.env) || {};
  const originCheck = checkOrigin(request);
  const origin = originCheck.ok ? originCheck.origin : '';

  if (!originCheck.ok) {
    return jsonFail('forbidden_origin', '허용된 도메인에서만 호출할 수 있습니다.', 403, '');
  }

  // Origin 헤더가 없는 직접 요청은 허용하되, 브라우저 요청은 위 허용 목록으로 남용을 막는다.

  const apiKey = typeof env.GEMINI_API_KEY === 'string' ? env.GEMINI_API_KEY.trim() : '';
  if (!apiKey) return failMissingKey(origin);

  let raw;
  try {
    raw = await request.json();
  } catch (e) {
    return jsonFail('invalid_json', '요청 본문을 읽을 수 없습니다.', 400, origin);
  }
  if (!raw || typeof raw !== 'object') {
    return jsonFail('invalid_json', '요청 본문을 읽을 수 없습니다.', 400, origin);
  }

  const imageRaw = raw.image;
  if (typeof imageRaw !== 'string' || !imageRaw.trim()) {
    return jsonFail('invalid_image', '이미지 데이터가 비어 있습니다.', 400, origin);
  }

  let b64 = imageRaw.trim();
  let dataUrlMime = '';
  const m = /^data:([^;,]+);base64,([\s\S]*)$/i.exec(b64);
  if (m) {
    dataUrlMime = m[1].trim().toLowerCase();
    b64 = m[2];
  }
  b64 = b64.replace(/\s+/g, '');

  const mimeType = String(raw.mimeType || dataUrlMime || '').trim().toLowerCase();
  if (ALLOWED_MIME.indexOf(mimeType) === -1) {
    return jsonFail('unsupported_mime', 'JPG·PNG·WebP·GIF 이미지만 분석할 수 있습니다.', 415, origin);
  }
  if (!b64 || !/^[A-Za-z0-9+/]+={0,2}$/.test(b64)) {
    return jsonFail('invalid_image', '이미지 데이터를 읽을 수 없습니다.', 400, origin);
  }
  if (b64.length > MAX_BASE64_CHARS) {
    return jsonFail('image_too_large', '이미지는 4MB 이하로 보내 주세요.', 413, origin);
  }
  const pad = b64.endsWith('==') ? 2 : (b64.endsWith('=') ? 1 : 0);
  const decodedBytes = Math.floor(b64.length * 3 / 4) - pad;
  if (decodedBytes > MAX_DECODED_BYTES) {
    return jsonFail('image_too_large', '이미지는 4MB 이하로 보내 주세요.', 413, origin);
  }
  if (decodedBytes < 64) {
    return jsonFail('invalid_image', '이미지 데이터가 너무 작습니다.', 400, origin);
  }

  const userPromptText = buildUserPrompt(buildColorHintText(raw.colorHints));
  const preferredModel = (typeof env.GEMINI_MODEL === 'string' && env.GEMINI_MODEL.trim()) || DEFAULT_MODEL;
  const models = [preferredModel];
  FALLBACK_MODELS.forEach(function (m) { if (models.indexOf(m) === -1) models.push(m); });

  let upstreamRes = null;
  let upstreamText = '';
  let usedModel = preferredModel;

  for (let mi = 0; mi < models.length; mi++) {
    const model = models[mi];
    const endpoint = 'https://generativelanguage.googleapis.com/v1beta/models/' +
      encodeURIComponent(model) + ':generateContent?key=' + encodeURIComponent(apiKey);

    const generationConfig = {
      temperature: 0.3,
      maxOutputTokens: 512,
      responseMimeType: 'application/json'
    };
    // gemini-2.5 계열은 thinking 토큰이 maxOutputTokens를 잡아먹지 않도록 thinking을 끈다.
    if (/2\.5/.test(model)) generationConfig.thinkingConfig = { thinkingBudget: 0 };

    const geminiBody = {
      systemInstruction: { parts: [{ text: SYSTEM_PROMPT }] },
      contents: [{
        role: 'user',
        parts: [
          { text: userPromptText },
          { inlineData: { mimeType: mimeType, data: b64 } }
        ]
      }],
      generationConfig: generationConfig
    };

    const controller = typeof AbortController !== 'undefined' ? new AbortController() : null;
    const timer = controller ? setTimeout(function () { controller.abort(); }, GEMINI_TIMEOUT_MS) : null;

    try {
      upstreamRes = await fetch(endpoint, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(geminiBody),
        signal: controller ? controller.signal : undefined
      });
    } catch (e) {
      if (timer) clearTimeout(timer);
      const aborted = e && (e.name === 'AbortError' || e.name === 'TimeoutError');
      return jsonFail(
        aborted ? 'timeout' : 'upstream_unreachable',
        aborted ? '의상 분석이 오래 걸려 중단했습니다. 잠시 후 다시 시도해 주세요.' : '의상 분석 서비스에 연결하지 못했습니다. 잠시 후 다시 시도해 주세요.',
        504,
        origin
      );
    }
    if (timer) clearTimeout(timer);

    try { upstreamText = await upstreamRes.text(); } catch (e) { upstreamText = ''; }
    if (upstreamRes.ok) { usedModel = model; break; }

    // 이 모델이 제공 종료(404 NOT_FOUND)면 다음 대체 모델로 넘어간다.
    let notFound = upstreamRes.status === 404;
    if (!notFound) {
      try {
        const errJson = JSON.parse(upstreamText);
        if (errJson && errJson.error && errJson.error.status === 'NOT_FOUND') notFound = true;
      } catch (e) {}
    }
    if (notFound && mi < models.length - 1) continue;
    break;
  }

  if (!upstreamRes || !upstreamRes.ok) {
    let upstreamStatus = '';
    try {
      const errJson = JSON.parse(upstreamText);
      upstreamStatus = (errJson && errJson.error && errJson.error.status) || '';
    } catch (e) {}
    const status = upstreamRes ? upstreamRes.status : 502;
    const isQuota = status === 429 || upstreamStatus === 'RESOURCE_EXHAUSTED';
    if (isQuota) {
      return jsonFail('rate_limited', 'AI 분석 요청이 잠시 몰렸습니다. 잠시 후 다시 시도해 주세요.', 429, origin);
    }
    if (status === 400 || status === 401 || status === 403) {
      // 키 값이나 업스트림 원문은 절대 응답에 넣지 않는다.
      return jsonFail('upstream_auth_error', '의상 분석 API 설정을 확인해 주세요.', 502, origin);
    }
    return jsonFail('upstream_error', '의상 분석 서비스가 응답하지 않았습니다. 잠시 후 다시 시도해 주세요.', 502, origin);
  }

  let upstreamJson;
  try { upstreamJson = JSON.parse(upstreamText); } catch (e) {
    return jsonFail('upstream_error', '의상 분석 서비스 응답을 읽지 못했습니다.', 502, origin);
  }

  const candidate = upstreamJson && upstreamJson.candidates && upstreamJson.candidates[0];
  const finishReason = (candidate && candidate.finishReason) || '';
  if (!candidate) {
    return jsonFail('no_result', '사진에서 의상을 찾지 못했습니다. 다른 사진으로 시도해 주세요.', 422, origin);
  }
  if (finishReason && finishReason !== 'STOP' && finishReason !== 'MAX_TOKENS') {
    return jsonFail('blocked', '사진 속 의상을 분석하지 못했습니다. 다른 사진으로 시도해 주세요.', 422, origin);
  }

  const parts = (candidate.content && candidate.content.parts) || [];
  const modelText = parts.map(function (p) { return (p && typeof p.text === 'string') ? p.text : ''; }).join('').trim();
  if (!modelText) {
    return jsonFail('empty_result', '분석 결과가 비어 있습니다. 다시 시도해 주세요.', 502, origin);
  }

  const parsed = parseModelJson(modelText);
  if (!parsed || typeof parsed !== 'object') {
    return jsonFail('parse_error', '분석 결과를 정리하지 못했습니다. 다시 시도해 주세요.', 502, origin);
  }

  let ko = cleanText(parsed.ko, 700);
  let en = cleanText(parsed.en, 900);
  let items = [];
  if (Array.isArray(parsed.items_ko)) {
    items = parsed.items_ko.map(function (it) { return cleanText(it, 90); })
      .filter(function (it) { return !!it; })
      .slice(0, 10);
  }
  const summary = cleanText(parsed.summary_ko, 40);

  if (!ko && !en) {
    return jsonFail('parse_error', '분석 결과를 정리하지 못했습니다. 다시 시도해 주세요.', 502, origin);
  }
  if (!ko) ko = en;
  if (!en) en = ko;

  return jsonOk({
    ok: true,
    ko: ko,
    en: en,
    items_ko: items,
    summary_ko: summary,
    model: usedModel
  }, 200, origin);
}

/**
 * 그 밖의 메서드(GET 등) — 405
 */
export async function onRequest(context) {
  const request = context && context.request;
  const method = (request && request.method) || 'GET';
  if (method === 'OPTIONS') return onRequestOptions(context);
  if (method === 'POST') return onRequestPost(context);
  const origin = (request && request.headers.get('Origin')) || '';
  const allowedOrigin = isAllowedOrigin(origin) ? origin : '';
  return jsonFail('method_not_allowed', 'POST로 호출해 주세요.', 405, allowedOrigin);
}
