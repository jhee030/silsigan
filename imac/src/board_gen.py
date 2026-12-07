import ast
P = ast.literal_eval(open('/home/claude/gen/parts.py').read())
HTML = r'''<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>실·시간 아이맥 화면</title>
<style>
/* VOICE: 말 적게, 담담하게
   IDEA: 흰 판 위에 날실·씨실이 짜여 있고, 씨실마다 응원이 매달림. 실은 워드마크의 ㄹ·ㄴ처럼 꼬임선이 들어간 띠
   PICTURE: 16:9 판 전체가 평직으로 엮인 실, 노란 응원이 가운데 워드마크에서 바깥으로 번져 나감
   COLOUR and TYPE: 흰 바탕, 산호 씨실, 연산호 날실, 응원 #F9F21E, 기다림 #A6F1F7, 눈 #4A4446 / 맥 기본 한글 서체
   LAYOUT: 1920×1080 고정 판을 창에 맞춰 축소·확대, 남는 곳은 연한 띠 */
:root{color-scheme:light;--bg:#FFFFFF;--band:#F2EEEE;--weft:#F5867A;--weftbg:#D8CFC4;--mark:#F5867A;--warp:#ECE8E2;--cheer:#F9F21E;--wait:#A6F1F7;--eye:#4A4446}
*{box-sizing:border-box;min-width:0}
html,body{margin:0;height:100%;background:var(--band);overflow:hidden}
body{font-family:-apple-system,"Apple SD Gothic Neo","Noto Sans KR",sans-serif;-webkit-user-select:none;user-select:none}
#fit{position:fixed;inset:0}
#stage{position:absolute;left:50%;top:50%;width:1920px;height:1080px;background:var(--bg);overflow:hidden;transform-origin:50% 50%;cursor:none}
#warpsCv,#topCv{position:absolute;left:0;top:0;display:block}
#rowsL{position:absolute;inset:0}
#fallL{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.fall{position:absolute;left:-60px;top:-30px;width:120px;height:120px;overflow:visible;will-change:transform;transform-origin:60px 30px}
.row{position:absolute;left:0;display:block;will-change:transform}
#board{position:absolute;inset:0;width:1920px;height:1080px;pointer-events:none}   /* 그림 재료(응원·기다림·매듭)와 좌표 기준만 */
/* 가운데 틀: 씨실 한 가닥이 감아 만든 테두리 안쪽 (x 432–1488, y 236–844) */
#mark{position:absolute;left:432px;top:236px;width:1056px;height:608px;display:grid;place-items:center;cursor:pointer;transition:opacity .4s ease}
#mark > *{grid-area:1/1}
#mark .ph{width:1040px;height:600px;transition:transform .35s ease}
#mark:hover .ph{transform:translateY(-6px) scale(1.02)}
#mark.off{opacity:0;pointer-events:none}
.ph svg{width:100%;height:100%;display:block}
#mark{mix-blend-mode:multiply}   /* 영상의 흰 바탕이 투명처럼 — 틀 윗변에 매달린 응원이 비쳐 보임 */
#mark .ph{will-change:transform}
#wmv{width:100%;height:100%;display:block;object-fit:fill}
#wmsvg:not([hidden]){width:100%;height:100%}
#curLayer{position:absolute;left:-150px;top:-150px;width:300px;height:300px;pointer-events:none;will-change:transform;z-index:5}
#curLayer svg{display:block;overflow:visible;position:absolute;left:0;top:0}
#ptSvg{transform-origin:150px 150px}
#pendSvg{position:absolute;left:0;top:0;width:1920px;height:1080px;pointer-events:none;overflow:visible}
#bobDiv{position:absolute;left:0;top:0;width:300px;height:300px;transform-origin:150px 150px;will-change:transform}   /* 응원 그림은 한 번 그려 두고 돌리기·옮기기만 (다시 안 그림) */
#guide{position:absolute;left:432px;top:236px;width:1056px;height:608px;padding:100px 120px 70px;color:#2a2326;
  display:grid;grid-template-columns:330px 1fr;column-gap:60px;align-content:start;
  opacity:0;transform:translateY(14px);pointer-events:none;transition:opacity .4s ease .1s,transform .4s ease .1s;cursor:default}
#guide.on{opacity:1;transform:none;pointer-events:auto}
#guide h2{font-size:56px;margin:0 0 10px;font-weight:700;letter-spacing:-.01em}
#guide .en{font-size:20px;color:#8a7d82}
#guide ol{margin:6px 0 0;padding:0;list-style:none;font-size:28px;line-height:1.6}
#guide li{margin-bottom:18px}
#guide .foot{position:absolute;left:120px;bottom:56px;font-size:19px;color:#8a7d82}
#guide button{position:absolute;right:30px;top:30px;width:52px;height:52px;border:0;background:none;font-size:32px;color:#8a7d82;cursor:pointer;border-radius:50%}
#guide button:focus-visible{outline:2px solid var(--eye)}
@media (prefers-reduced-motion:reduce){#mark,#mark .ph,#guide{transition:none}}
</style>
</head>
<body>
<div id="fit">
  <div id="stage">
    <canvas id="warpsCv"></canvas>
    <div id="rowsL" aria-label="관객들이 실에 걸어 둔 응원"></div>
    <div id="fallL"></div>
    <canvas id="topCv"></canvas>
    <svg id="board" viewBox="0 0 1920 1080" aria-hidden="true">
      <defs>
        <!-- 워드마크 ㄹ·ㄴ처럼: 띠 위에 비스듬한 꼬임선(바탕색으로 끊김) -->
        <pattern id="twist" width="3.8" height="3.8" patternUnits="userSpaceOnUse" patternTransform="rotate(28)">
          <rect x="0" y="0" width="0.7" height="3.8" fill="#FFFFFF"></rect>
        </pattern>
        <!-- 응원: 최종 워드마크 SVG의 응원·눈을 그대로, 두 손 가운데를 실에 거는 기준점으로 -->
        <g id="cheer"><g transform="scale(0.5) translate(-803 -376)">
          <path fill="var(--cheer)" fill-rule="evenodd" d="__CHEER__"></path>
          <path fill="var(--eye)" d="__CE__"></path>
        </g></g>
        <!-- 매듭: 워드마크 가운데 점(·) 매듭을 그대로, 동그란 매듭 가운데를 기준점으로 -->
        <g id="knot"><g transform="scale(0.85) translate(-485 -147)">
          <path fill="var(--weft)" fill-rule="evenodd" d="__KNOT__"></path>
        </g></g>
        <g id="wait"><g transform="scale(0.5) translate(-178 -404)">
          <path fill="var(--wait)" fill-rule="evenodd" d="__WAIT__"></path>
          <path fill="var(--eye)" d="__WE__"></path>
        </g></g>
      </defs>
    </svg>
    <div id="mark" role="button" tabindex="0" aria-label="가이드라인 열기">
      <div class="ph"><video id="wmv" muted loop playsinline autoplay aria-hidden="true"></video><div id="wmsvg" hidden>__MOTION_SVG__</div></div>
    </div>
    <section id="guide" aria-label="가이드라인">
      <button type="button" aria-label="닫기">×</button>
      <div><h2>실·시간</h2><div class="en">Sil·Sigan</div></div>
      <ol>
        <li>각자의 시간은 한 가닥의 실이 된다.</li>
        <li>말 대신, 응원을 건넨다.</li>
        <li>시작에 건네고, 끝에 맺는다.</li>
        <li>쌓인 시간은 한 장의 천이 된다.</li>
      </ol>
      <div class="foot">화면을 눌러 응원을 하나 걸어 주세요.</div>
    </section>
    <!-- 커서 응원: 일반 커서 아래에 따라다니다, 가로 실에 닿으면 손 커서로 바뀌며 실에 붙음. 한동안 안 만지면 뒤집혀 기다림 -->
    <!-- '응원했어요' 말풍선: 응원을 걸면 그 응원 옆에 뜨고, 한·영 한 쌍을 3번 보여 준 뒤 사라짐 -->
    <svg id="pendSvg" viewBox="0 0 1920 1080" aria-hidden="true" style="display:none">
      <g id="pend"><path id="pdPlate" fill="var(--cheer)"></path>
        <!-- 문구: 준희 서체 SVG (응원했어요 / cheered) -->
        <path id="pdKR" fill="var(--eye)" transform="translate(12 -7.2) scale(.5)" d="__CFKR__"></path>
        <path id="pdEN" fill="var(--eye)" transform="translate(12 -6.4) scale(.5)" d="__CFEN__" style="display:none"></path></g>
    </svg>
    <div id="curLayer" style="display:none">
      <div id="bobDiv"><svg viewBox="-150 -150 300 300" width="300" height="300" aria-hidden="true"><g id="curFlip"><use id="curUse" href="#cheer"></use></g></svg></div>
      <svg viewBox="-150 -150 300 300" width="300" height="300" aria-hidden="true">
      <!-- 안내: 새 사람이 마우스를 잡으면 커서 응원 옆에 '응원을 하나 걸어주세요 / Hang one cheer' (한·영 한 쌍 3번) -->
      <g id="ins" style="display:none"><path id="inPlate" fill="var(--cheer)"></path>
        <path id="inKR" fill="var(--eye)" transform="translate(12 -7.2) scale(.5)" d="__INKR__"></path>
        <path id="inEN" fill="var(--eye)" transform="translate(12 -6.6) scale(.5)" d="__INEN__" style="display:none"></path></g>
      <!-- 잠긴 상태에서 또 걸려고 누르면: 기다림 옆에 '이미 응원했어요 / you've cheered' (준희 서체 SVG) -->
      <g id="agn" style="display:none"><path id="agPlate" fill="var(--wait)"></path>
        <path id="agKR" fill="var(--eye)" transform="translate(12 -7.2) scale(.5)" d="__AGKR__"></path>
        <path id="agEN" fill="var(--eye)" transform="translate(12 -6.9) scale(.5)" d="__AGEN__" style="display:none"></path></g>
      <!-- 상태 표시: 커서 기다림 옆에 작게. 한글↔영어 번갈아, 점은 늘었다 줄었다. 글자는 준희 서체 SVG -->
      <g id="status" style="display:none" transform="translate(40 -28) scale(.5)">
        <path id="stPlate" fill="var(--wait)"></path>
        <path id="stKR" fill="var(--eye)" d="__STKR__"></path>
        <g id="stEN" fill="var(--eye)" style="display:none"><!-- 받은 파일이 'wating'이라 i 하나를 복제해 끼워 'waiting'으로 -->
          <path d="__STEN_WA__"></path><path d="__STEN_I__" transform="translate(-10.44 0)"></path><path d="__STEN_REST__" transform="translate(7.03 0)"></path></g>
        <g id="stDots" fill="var(--eye)"><circle r="1.86"></circle><circle r="1.86"></circle><circle r="1.86"></circle></g>
      </g>
      </svg>
      <svg id="ptSvg" viewBox="-150 -150 300 300" width="300" height="300" aria-hidden="true">
        <!-- 화살표 (끝이 0,0) -->
        <path id="ptArrow" d="M0 0 L0 17 L4 13.2 L7 19.6 L9.4 18.6 L6.5 12.3 L12 12.3 Z" fill="#000" stroke="#fff" stroke-width="1.6" stroke-linejoin="round"></path>
        <!-- 쥔 손 (단순한 주먹, 가운데가 0,0) -->
        <g id="ptFist" style="display:none" transform="translate(0 4) scale(1.3)" fill="#fff" stroke="#000" stroke-width="1.1" stroke-linejoin="round">
          <rect x="-8" y="-6" width="16" height="12" rx="4"></rect><path d="M-4 -6 V-2 M0 -6 V-2 M4 -6 V-2" fill="none"></path>
        </g>
      </svg>
    </div>
  </div>
</div>
<script>
{
// ── 테스트 판형 (Shift+1 지금 · Shift+2 얼굴색 바탕 · Shift+3 굵고 성기게 · Shift+4 둘 다). 고른 판형은 이 브라우저에 기억됨 ──
const VARIANTS = {
  base: {},
  color: {bg: '#F5867A', warp: '#FCD9CE', weftbg: '#FFF1EA', weft: '#FFFFFF', tw: '#F5867A'},
  thick: {k: 2},
  both: {bg: '#F5867A', warp: '#FCD9CE', weftbg: '#FFF1EA', weft: '#FFFFFF', tw: '#F5867A', k: 2},
  depth: {depth: true, k: 2.2, g: 1},   // 깊이: 실 열 가닥을 앞뒤로 — 새 응원은 맨 앞 실, 오래될수록 뒤로 물러남 (Shift+6)
  jogak: {jogak: true, k: 1.75, g: 1, weftbg: '#FFFFFF', weft: '#FFFFFF'},   // 조각보: 생성한 조각 천 위로 굵은 실 (Shift+5, Shift+N/B 배치 넘기기)
};
let VKEY = 'base'; try { VKEY = localStorage.getItem('silsigan-variant') || 'base'; } catch (e) {}
const V = VARIANTS[VKEY] || VARIANTS.base, TK = V.k || 1, GK = V.g || TK;   // TK: 실 굵기 배수 · GK: 간격 배수
const CUT = !!V.jogak;
const DEPTH = !!V.depth, NOWEAVE = CUT || DEPTH;   // NOWEAVE: 날실·틀·짠 면 없이 씨실만
const DEP = {n: 10, sBack: .2, yFront: 960, horizon: -40, per: 6, blur: 2.4, fade: .55, wmAfter: 1, par: {x: .035, y: .02}};   // 가닥 수 · 맨 뒤 크기 · 맨 앞 높이 · 소실 높이 · 한 가닥에 응원 수 · 맨 뒤 흐림(px) · 맨 뒤 옅음 · 워드마크보다 앞인 가닥(0~이 번호) · 시차   // 빗금·틈을 색으로 칠하지 않고 뚫음(밑의 조각 천이 보이게)
{ const st = document.documentElement.style; [['bg', '--bg'], ['warp', '--warp'], ['weftbg', '--weftbg'], ['weft', '--weft']].forEach(([k, v]) => { if (V[k]) st.setProperty(v, V[k]); }); }
const TWC = V.tw || '#FFFFFF';   // 실 꼬임 빗금 색 (바탕색과 같게)
// ── 바꿔 보기 좋은 값 ─────────────────────────────
const ROW_GAP = 76 * GK;        // 씨실 간격
const WARP_GAP = 48 * GK;       // 날실 간격
const WEFT_W = 8 * TK, WARP_W = 6 * TK;   // 실 굵기
const ROW_BOB = 0;         // 씨실이 오르내리는 폭(px). 0이면 실은 멈춰 있음
const MIN_GAP = 70;
const MAX_CHEERS = 40;     // 판에 응원으로 보이는 최대 개수. 넘거나 오늘 건 게 아니면 → 응원은 떠나고 손 자리에 매듭만 남음        // 같은 실에 걸린 응원끼리 최소 간격
const SNAP = 12;           // 커서 끝이 가로 실에 이만큼 가까우면 '걸 수 있음' (손 커서로 바뀜)
const HOLD = {x: 8, y: 24};    // 일반 커서 끝에서 응원 손까지 거리 (커서 아래쪽, 화면 px)
const SWING_MAX = 35;      // 들고 다니는 응원 흔들림 최대 각도(°)
const WAIT_AFTER = 12000;  // 마우스가 이만큼(ms) 안 움직이면 커서 응원이 기다림으로 뒤집힘
const SAY_EVERY = 2000;    // 안내·'응원했어요' 말풍선의 한↔영 바뀌는 간격(ms). 한·영 한 쌍을 SAY_PAIRS번 보여 주고 사라짐
const SAY_PAIRS = 3;
const AGAIN_W = {kr: 202.32 * .5, en: 202.14 * .5};   // 잠긴 상태에서 누르면 뜨는 문구 '이미 응원했어요/you've cheered' 너비 (한·영 한 쌍 1번)
const UNLOCK_AFTER = 45000;   // 응원을 건 뒤 마우스가 이만큼(ms) 가만히 있으면(가이드 읽는 시간은 빼고) 다음 사람 차례
const DONE_W = {kr: 138.05 * .5, en: 106.3 * .5}, INS_W = {kr: 295.93 * .5, en: 208.97 * .5};   // 문구(준희 서체 SVG) 너비
const LANG_EVERY = 4000;   // '기다리는 중' ↔ 'waiting' 바뀌는 간격(ms)
const DOT_EVERY = 400;     // 점 하나 늘고 주는 간격(ms)
// ─────────────────────────────────────────────────
const W = 1920, H = 1080;
// 틀: 씨실 두 줄(위·아래)과 날실 두 줄(양옆)이 빈 자리를 둘러싸고, 네 모서리 교차점은 매듭
const F = {x0: 432, x1: 1488, y0: 236, y1: 844};
const FRAME_TURN = __FRAME_TURN__ * TK;   // 틀 날실을 감고 도는 U가 날실 밖(짠 면 쪽)으로 나오는 폭
const PANEL = {pitch: __PANEL_PITCH__, w: __PANEL_W__, color: '__PANEL_COLOR__', base: '#FFFFFF'};   // 틀 안 촘촘한 씨실: 간격 · 굵기 · 색
const KEY = 'silsigan-board-v6' + (VKEY === 'base' ? '' : '-' + VKEY);   // [줄, x, 건 시각, 매듭] 목록
const NS = 'http://www.w3.org/2000/svg';
const $ = id => document.getElementById(id);
const stage = $('stage'), mark = $('mark'), guide = $('guide');
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
const C = {bg: css('--bg'), weft: css('--weft'), weftBg: css('--weftbg'), warp: css('--warp'), cheer: css('--cheer'), eye: css('--eye'), wait: css('--wait')};

let S = 1;   // 화면 배율(실제 픽셀/판 단위)
let stageScale = 1;
function fit() {
  const s = Math.min(innerWidth / W, innerHeight / H);
  stageScale = s;
  stage.style.transform = `translate(-50%, -50%) scale(${s})`;
  const k = Math.min(3, s * (devicePixelRatio || 1));
  if (Math.abs(k - S) > .01 || !sprite) { S = k; buildCanvas(); }
}

// ── 실 배치 ─────────────────────────────
// 천의 양 끝(식서): 가장 바깥 날실. 씨실은 여기서 꺾여 다음 줄로 이어짐
const SEL_START = '__SEL_START__';   // 맨 윗줄 실 시작: top(화면 위에서 들어옴) · tuck(꼬리 접어 넣기) · fray(풀림) · hang(늘어짐)
const SEL = {l: 48, r: W - 48, d: 22 * Math.sqrt(TK)};   // d: 바깥 날실을 감고 나가는 폭
const warpX = []; for (let x = SEL.l; x <= SEL.r; x += WARP_GAP) warpX.push(x);   // 960(가운데)이 날실 자리
const rows = [];
if (DEPTH) for (let k = 0; k < DEP.n; k++) {   // 앞(0)에서 뒤로: 크기는 일정 비율로 줄고, 높이는 소실 높이 쪽으로
  const sc = Math.pow(DEP.sBack, k / (DEP.n - 1)), y = Math.round(DEP.horizon + (DEP.yFront - DEP.horizon) * sc);
  rows.push({y, s: sc, z: k / (DEP.n - 1), k, phase: Math.random() * 6.28, frame: false, bottom: false, cut: false, amp: 0, per: 4, ph2: 0, off: 0});
}
else for (let y = 84; y <= H - 60; y += ROW_GAP) {
  const frame = y === F.y0, bottom = y === F.y1;
  rows.push({y, phase: Math.random() * 6.28, frame, bottom, cut: y > F.y0 && y < F.y1,
    amp: frame || bottom ? 0 : ROW_BOB, per: 3.2 + Math.random() * 1.8, ph2: Math.random() * 6.28, off: 0});
}
function shape(r, x) {   // 줄마다 고정된 물결 모양 (틀 위·아래 줄은 틀 쪽으로 갈수록 팽팽하게)
  let a = 1;
  if (r.frame || r.bottom) a = x >= F.x0 && x <= F.x1 ? 0 : Math.min(1, (x < F.x0 ? F.x0 - x : x - F.x1) / 240);
  return a * (Math.sin(x / 95 + r.phase) * 4 + Math.sin(x / 260 + r.phase * 1.7) * 3);
}
const waveY = (r, x) => r.y + r.off + shape(r, x);   // 지금 화면에서의 실 높이
rows.forEach(r => { r.el = document.createElement('canvas'); r.el.className = 'row'; r.el.style.top = (r.y - 60) + 'px'; $('rowsL').appendChild(r.el); });
if (DEPTH) {   // 뒤 가닥일수록 흐리게, 워드마크보다 앞 가닥은 워드마크 위로 (그 위 가이드·커서는 더 위)
  rows.slice().reverse().forEach(r => { $('rowsL').appendChild(r.el); if (r.z > .01) r.el.style.filter = `blur(${(r.z * DEP.blur).toFixed(2)}px)`; r.el.style.zIndex = r.k <= DEP.wmAfter ? 6 : 1; });
  const mk = $('mark'); mk.style.zIndex = 5; let after = false;
  [...$('stage').children].forEach(el => { if (el === mk) { after = true; return; } if (after) el.style.zIndex = 40; });
}
function parallax() {   // 트랙패드를 움직이면 뒤 가닥일수록 반대로 조금 더 움직여 층이 생김 (맨 앞 가닥은 고정 — 거는 자리 그대로)
  if (!DEPTH || !P) return;
  rows.forEach(r => { if (!r.k) return; r.el.style.transform = `translate(${(-(P.x - W / 2) * DEP.par.x * r.z).toFixed(1)}px, ${(-(P.y - H / 2) * DEP.par.y * r.z).toFixed(1)}px)`; });
}
// 이 x에서 이 줄에 응원을 걸 수 있나 (틀 안·모서리 매듭 근처는 안 됨)
function rowOpen(r, x) {
  if (DEPTH) return r.k === 0 && x > 90 && x < W - 90;   // 새 응원은 늘 맨 앞 실에만
  if (x < SEL.l + 90 || x > SEL.r - 90) return false;   // 끝에서 꺾이는 자리는 우그러지지 않게
  if (r.cut && x > F.x0 - 34 && x < F.x1 + 34) return false;
  if ((r.frame || r.bottom) && (Math.abs(x - F.x0) < 50 || Math.abs(x - F.x1) < 50)) return false;
  return true;
}

// ── 그리기: 화면 전체를 매번 다시 그리지 않음 ─────────────────────────────
// 날실(고정)·틀(고정)은 한 장씩 한 번만 그리고, 씨실은 줄마다 따로 한 장 — 줄은 통째로 살짝 오르내리기만 해서(GPU가 옮김)
// 매 프레임 그림을 다시 그릴 일이 거의 없음. 응원이 새로 걸리거나 흔들릴 때만 그 줄 한 장을 다시 그림.
const STRIP = {top: 60, h: 140};   // 씨실 한 줄 그림의 범위: 실 위 60, 아래 80(응원이 매달리는 높이까지)
let twistPat = null;
const cheerBody = new Path2D(`__CHEER__`), cheerEyes = new Path2D(`__CE__`), knotP = new Path2D(`__KNOT__`), knotSubs = `__KNOT__`.split('M').filter(t => t.trim()).map(t => new Path2D('M' + t));
let sprite = null;
// 꼬임 결: 워드마크 루프와 같은 비율 (실 굵기 W 기준 간격 .463W, 비스듬히 .85W 나아감, 선 굵기 .067W)
const TWR = {pitch: 5.5 / 11.88, lean: .85, inset: .38, w: .8 / 11.88};
function mkTwist(c) {   // 날실용 꼬임 무늬 (패턴)
  const Wd = WARP_W, adv = TWR.lean * Wd, h = TWR.inset * Wd, len = Math.hypot(adv, 2 * h);
  const gap = TWR.pitch * Wd * (2 * h) / len, ang = Math.atan2(2 * h, adv) * 180 / Math.PI;   // 줄 사이 간격 · 기울기
  const t = document.createElement('canvas'), n = Math.max(3, Math.round(gap * S * 2));
  t.width = n; t.height = n; const g = t.getContext('2d');
  g.fillStyle = TWC; g.fillRect(0, 0, Math.max(1, TWR.w * Wd * S), n);
  const p = c.createPattern(t, 'repeat');
  if (p.setTransform) p.setTransform(new DOMMatrix().rotate(ang).scale(gap / n * 2 / 2));
  return p;
}
function strand(c, d, color, w, halo) {   // 실 한 가닥 = 바탕색 틈 + 색 띠 + 꼬임선
  if (halo) { c.lineCap = 'butt'; c.strokeStyle = C.bg; c.lineWidth = w + 5; c.stroke(d); }
  c.lineCap = 'round'; c.strokeStyle = color; c.lineWidth = w; c.stroke(d);
  c.lineCap = 'butt'; c.strokeStyle = twistPat; c.lineWidth = w; c.stroke(d);
}
function hatchStroke(c, p, w) {   // 꼬임 빗금: 보통은 바탕색 선, 조각보 판에선 뚫어서 밑의 천이 보이게
  c.save(); c.lineCap = 'butt'; c.lineWidth = w;
  if (CUT) { c.globalCompositeOperation = 'destination-out'; c.strokeStyle = '#000'; } else c.strokeStyle = TWC;
  c.stroke(p); c.restore();
}
// ── 조각보: 판을 사각형으로 나눠 조각을 만들고(가운데는 워드마크 조각), 조각마다 색·결 방향을 정함 ──
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
let SEED = 1; try { SEED = +localStorage.getItem('silsigan-jogak-seed') || 1; } catch (e) {}
const JOGAK = {
  pal: ['#F5867A', '#EE86A4', '#86BEDD', '#93C8A4', '#CFE9F5'],   // 임시 5색 (책갈피 몸체 색으로 바꿀 자리)
  light: '#F6F1E8', lightP: .14,   // 밝은 생지 조각 (가운데 워드마크 조각과 같은 색)이 섞이는 비율
  minW: 240, minH: 152,            // 이보다 작으면 더 안 나눔
  stop: .16, stopDep: .08,         // 나누기를 멈출 확률 (깊어질수록 커짐)
  seam: 3, grain: 3.2, grainW: 1.3, shade: .07,   // 조각 사이 틈 · 결 간격 · 결 굵기 · 결 진하기
  stitch: 17, stitchA: .4,         // 감침질 간격 · 진하기
};
function mixHex(a, b, t) { const p = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)); const A = p(a), B = p(b); return '#' + A.map((v, i) => Math.round(v + (B[i] - v) * t).toString(16).padStart(2, '0')).join(''); }
function makePatches() {
  const rnd = mulberry32(SEED * 7919), out = [];
  const snapX = v => Math.round(v / 48) * 48, snapY = v => 122 + Math.round((v - 122) / 76) * 76;   // 세로 이음은 날실 자리, 가로 이음은 씨실 사이
  const split = (x0, y0, x1, y1, dep) => {
    const w = x1 - x0, h = y1 - y0, canV = w >= JOGAK.minW, canH = h >= JOGAK.minH;
    const leaf = () => { out.push({x0, y0, x1, y1}); };
    if ((!canV && !canH) || (dep > 0 && rnd() < JOGAK.stop + dep * JOGAK.stopDep)) return leaf();
    const vert = canV && (!canH || (w / h > 1.5 ? true : h / w > 1.2 ? false : rnd() < .5));
    if (vert) { const sx = snapX(x0 + w * (.28 + .44 * rnd())); if (sx < x0 + 96 || sx > x1 - 96) return leaf(); split(x0, y0, sx, y1, dep + 1); split(sx, y0, x1, y1, dep + 1); }
    else { const sy = snapY(y0 + h * (.28 + .44 * rnd())); if (sy < y0 + 60 || sy > y1 - 60) return leaf(); split(x0, y0, x1, sy, dep + 1); split(x0, sy, x1, y1, dep + 1); }
  };
  // 바람개비처럼 네 덩어리로 둘러싸서 가운데 조각 둘레에 긴 이음선이 생기지 않게
  split(0, 0, F.x0, F.y1, 0); split(F.x0, 0, W, F.y0, 0); split(F.x1, F.y0, W, H, 0); split(0, F.y1, F.x1, H, 0);
  const center = {x0: F.x0, y0: F.y0, x1: F.x1, y1: F.y1, color: JOGAK.light, dir: 'h', center: true};
  const touch = (a, b) => (Math.abs(a.x1 - b.x0) < 1 || Math.abs(b.x1 - a.x0) < 1) && Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0) > 1
                       || (Math.abs(a.y1 - b.y0) < 1 || Math.abs(b.y1 - a.y0) < 1) && Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 1;
  const all = [center];
  out.forEach(p => {
    const near = new Set(all.filter(q => touch(p, q)).map(q => q.color));
    let opts = JOGAK.pal.filter(c => !near.has(c)); if (!opts.length) opts = JOGAK.pal;
    p.color = !near.has(JOGAK.light) && rnd() < JOGAK.lightP ? JOGAK.light : opts[Math.floor(rnd() * opts.length)];
    p.dir = rnd() < .5 ? 'h' : 'v'; all.push(p);
  });
  return all;
}
function drawPatches(c) {
  const g = JOGAK.seam / 2, st = new Path2D();
  makePatches().forEach(p => {
    const x0 = p.x0 + (p.x0 > 0 ? g : 0), y0 = p.y0 + (p.y0 > 0 ? g : 0), x1 = p.x1 - (p.x1 < W ? g : 0), y1 = p.y1 - (p.y1 < H ? g : 0);
    c.fillStyle = p.color; c.fillRect(x0, y0, x1 - x0, y1 - y0);
    const gd = new Path2D();
    if (p.dir === 'h') for (let y = y0 + JOGAK.grain / 2; y < y1; y += JOGAK.grain) { gd.moveTo(x0, y); gd.lineTo(x1, y); }
    else for (let x = x0 + JOGAK.grain / 2; x < x1; x += JOGAK.grain) { gd.moveTo(x, y0); gd.lineTo(x, y1); }
    c.save(); c.beginPath(); c.rect(x0, y0, x1 - x0, y1 - y0); c.clip();
    c.lineCap = 'butt'; c.strokeStyle = mixHex(p.color, '#654E56', JOGAK.shade); c.lineWidth = JOGAK.grainW; c.stroke(gd); c.restore();
    // 감침질: 위·왼쪽 이음에만 (모든 이음이 어느 조각의 위나 왼쪽 변이라 한 번씩만 그려짐)
    if (p.y0 > 0) for (let x = p.x0 + JOGAK.stitch / 2; x < p.x1; x += JOGAK.stitch) { st.moveTo(x - 2.2, p.y0 - 3.5); st.lineTo(x + 2.2, p.y0 + 3.5); }
    if (p.x0 > 0) for (let y = p.y0 + JOGAK.stitch / 2; y < p.y1; y += JOGAK.stitch) { st.moveTo(p.x0 - 3.5, y - 2.2); st.lineTo(p.x0 + 3.5, y + 2.2); }
  });
  c.save(); c.globalAlpha = JOGAK.stitchA; c.lineCap = 'round'; c.strokeStyle = '#654E56'; c.lineWidth = 1.4; c.stroke(st); c.restore();
}
// 씨실 꼬임선: 비스듬한 짧은 흰 선 (워드마크와 같은 3.8 간격, 28°)
const TW_DX = TWR.pitch * WEFT_W, TW_ADV = TWR.lean * WEFT_W, TW_H = TWR.inset * WEFT_W;
function setupCanvas(cvEl, w, h, oy) {
  cvEl.width = Math.round(w * S); cvEl.height = Math.round(h * S);
  cvEl.style.width = w + 'px'; cvEl.style.height = h + 'px';
  const c = cvEl.getContext('2d'); c.setTransform(S, 0, 0, S, 0, -oy * S); return c;
}
const overs = [];   // 날실이 씨실 위로 지나가는 곳(평직, 한 칸씩 번갈아)
if (!NOWEAVE) rows.forEach((r, ri) => warpX.forEach((x, k) => {   // 조각보 판엔 날실이 없어서 교차도 없음
  if ((k + ri) % 2) return;
  if ((r.cut || r.frame || r.bottom) && x > F.x0 - 10 && x < F.x1 + 10) return;
  if ((r.frame || r.bottom) && (x === SEL.l || x === SEL.r)) return;   // 산호 줄 끝은 바깥 날실 위로 지나가서 풀림
  if (SEL_START === 'knot' && (x === SEL.l || x === SEL.r) && (ri === 0 || ri === rows.length - 1)) return;   // 매듭으로 묶인 끝
  overs.push([ri, x]);
}));
function buildCanvas() {
  // 날실 (고정)
  const wc = setupCanvas($('warpsCv'), W, H, 0);
  twistPat = mkTwist(wc);
  wc.fillStyle = C.bg; wc.fillRect(0, 0, W, H);
  if (CUT) drawPatches(wc);
  const d = new Path2D();
  warpX.forEach(x => {
    if (x >= F.x0 && x <= F.x1) { d.moveTo(x, -10); d.lineTo(x, F.y0); d.moveTo(x, F.y1); d.lineTo(x, H + 10); }   // 틀 안은 비움
    else { d.moveTo(x, -10); d.lineTo(x, H + 10); }
  });
  if (!NOWEAVE) strand(wc, d, C.warp, WARP_W, false);   // 조각보 판엔 날실 없음 — 조각 천이 바탕
  // 틀 안: 씨실을 아주 촘촘히 다져 날실을 덮은 면 (태피스트리처럼) — 구멍이 아니라 짜인 면
  if (!NOWEAVE) {
    wc.fillStyle = PANEL.base; wc.fillRect(F.x0, F.y0, F.x1 - F.x0, F.y1 - F.y0);
    const pd = new Path2D();
    for (let y = F.y0 + PANEL.pitch / 2; y < F.y1; y += PANEL.pitch) { pd.moveTo(F.x0, y); pd.lineTo(F.x1, y); }
    wc.lineCap = 'butt'; wc.strokeStyle = PANEL.color; wc.lineWidth = PANEL.w; wc.stroke(pd);
    drawSelvedge(wc);
  }
  // 틀 (고정): 양옆 날실은 틀 구간에서 씨실 위로 → 잘린 씨실이 밑으로 들어간 것처럼, 모서리엔 매듭
  const tc = setupCanvas($('topCv'), W, H, 0);
  const sd = new Path2D(); [F.x0, F.x1].forEach(x => { sd.moveTo(x, F.y0); sd.lineTo(x, F.y1); });
  if (CUT) drawSelvedge(tc); else if (!DEPTH) strand(tc, sd, C.warp, WARP_W, true);
  // 교차 순서: 틀 양옆 날실도 바깥 날실처럼 한 줄씩 번갈아 — 홀수 줄은 씨실(끝과 U)이 날실 위로, 짝수 줄은 날실이 위로
  if (!NOWEAVE) {
    const clip = new Path2D(), fd = new Path2D(), ft = new Path2D();
    rows.forEach((r, ri) => {
      if (!r.cut) return;
      // 바깥 날실과 같은 평직 차례: 짝수 차례면 날실이 위
      [F.x0, F.x1].forEach(x => { if ((Math.round((x - SEL.l) / WARP_GAP) + ri) % 2 === 0) return; clip.rect(x - 16 * TK, r.y + shape(r, x) - 15 * TK, 32 * TK, 30 * TK); });
      const yl = x => r.y + shape(r, x);
      fd.moveTo(F.x0 - 16 * TK, yl(F.x0 - 16 * TK)); fd.lineTo(F.x0, yl(F.x0)); fd.moveTo(F.x1, yl(F.x1)); fd.lineTo(F.x1 + 16 * TK, yl(F.x1 + 16 * TK));
      twistRow(ft, r, F.x0 - 18 * TK, F.x0 - 2, WEFT_W); twistRow(ft, r, F.x1 + 2, F.x1 + 18 * TK, WEFT_W);
    });
    FRAME_PATHS.forEach(p => { fd.moveTo(...p[0]); p.slice(1).forEach(q => fd.lineTo(...q)); twistAlong(ft, p); });
    tc.save(); tc.clip(clip);
    tc.lineJoin = 'round'; tc.lineCap = 'butt'; tc.strokeStyle = C.bg; tc.lineWidth = WEFT_W + 5; tc.stroke(fd);
    tc.lineCap = 'round'; tc.strokeStyle = C.weftBg; tc.lineWidth = WEFT_W; tc.stroke(fd);
    tc.lineCap = 'butt'; tc.strokeStyle = TWC; tc.lineWidth = TWR.w * WEFT_W; tc.stroke(ft);
    tc.restore();
  }
  tc.fillStyle = C.weft;
  if (!NOWEAVE) [[F.x0, F.y0, 0], [F.x1, F.y0, 90], [F.x1, F.y1, 180], [F.x0, F.y1, 270]].forEach(([x, y, a]) => {
    tc.save(); tc.translate(x, y); tc.rotate(a * Math.PI / 180); tc.scale(.85 * TK, .85 * TK); tc.translate(-485, -147);
    tc.fill(knotP, 'evenodd'); tc.restore();
  });
  // 식서 매듭: 원본처럼 눈 구멍·빗금 틈으로 흰 바탕이 보이게 먼저 바탕색으로 실루엣을 깔고 그 위에 매듭
  SEL_KNOTS.forEach(([x, y, a, mx]) => {
    tc.save(); tc.translate(x, y); tc.rotate(a * Math.PI / 180); tc.scale(.85 * TK * (mx || 1), .85 * TK); tc.translate(-485, -147);
    tc.fillStyle = C.bg; tc.strokeStyle = C.bg; tc.lineWidth = 2.4; tc.lineJoin = 'round';
    if (CUT) { tc.globalCompositeOperation = 'destination-out'; tc.fillStyle = tc.strokeStyle = '#000'; }
    knotSubs.forEach(q => tc.fill(q)); tc.stroke(knotP); tc.globalCompositeOperation = 'source-over';
    tc.fillStyle = C.weftBg; tc.fill(knotP, 'evenodd'); tc.restore();
  });
  // 응원 그림 한 장 (실제 픽셀 크기로)
  sprite = document.createElement('canvas');
  sprite.width = Math.ceil(72 * S); sprite.height = Math.ceil(66 * S);
  const sc = sprite.getContext('2d'); sc.setTransform(S * .5, 0, 0, S * .5, 36 * S, 14 * S); sc.translate(-803, -376);
  sc.fillStyle = C.cheer; sc.fill(cheerBody, 'evenodd'); sc.fillStyle = C.eye; sc.fill(cheerEyes);
  // 씨실 줄마다 한 장
  rows.forEach(r => { r.c = setupCanvas(r.el, W, STRIP.h, r.y - STRIP.top); r.dirty = true; });
}
// ── 천 양 끝: 베이지 씨실은 한 가닥이 끝에서 U자로 꺾여 다음 줄로 (산호 줄은 건너뛰고 바깥으로 지나감)
// 맨 윗줄은 화면 위에서 들어오고 맨 아랫줄은 화면 아래로 나감. 산호 두 줄은 따로 넣은 실이라 끝이 워드마크처럼 풀려 있음
function turnPts(x, y1, y2, side, R = SEL.d) {   // side -1 왼쪽, +1 오른쪽. 날실을 감싸는 둥근 U (위·아래 모서리만 둥글게), R: 날실 밖으로 나가는 폭
  const xo = x + side * R, pts = [], dir = Math.sign(y2 - y1), n = 10;
  for (let i = 0; i <= n; i++) { const a = i / n * Math.PI / 2; pts.push([x + side * R * Math.sin(a), y1 + dir * R * (1 - Math.cos(a))]); }
  const yb = y2 - dir * R;
  if (Math.abs(y2 - y1) > 2 * R) pts.push([xo, yb]);
  if (Math.abs(y2 - y1) >= 2 * R) for (let i = 1; i <= n; i++) { const a = i / n * Math.PI / 2; pts.push([xo - side * R * (1 - Math.cos(a)), yb + dir * R * Math.sin(a)]); }
  return pts;
}
function twistAlong(d, pts) {   // 굽은 실에도 같은 결의 꼬임선 (진행 방향 기준으로 비스듬히)
  const seg = []; let L = 0;
  for (let i = 1; i < pts.length; i++) { const l = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push([L, l, i]); L += l; }
  const at = s => { for (const [a, l, i] of seg) if (s <= a + l || i === pts.length - 1) { const u = l ? Math.min(1, (s - a) / l) : 0, p = pts[i - 1], q = pts[i];
    return {x: p[0] + (q[0] - p[0]) * u, y: p[1] + (q[1] - p[1]) * u, tx: (q[0] - p[0]) / (l || 1), ty: (q[1] - p[1]) / (l || 1)}; } };
  for (let s = TW_DX / 2; s + TW_ADV <= L; s += TW_DX) {
    const p = at(s), q = at(s + TW_ADV);
    if (Math.abs(p.tx - q.tx) > .02 || Math.abs(p.ty - q.ty) > .02) continue;   // 곡선으로 꺾이는 자리엔 빗금 없음 (워드마크 규칙)
    d.moveTo(p.x + p.ty * TW_H, p.y - p.tx * TW_H); d.lineTo(q.x - q.ty * TW_H, q.y + q.tx * TW_H);
  }
}
const SEL_KNOTS = [];   // 식서에 묶은 매듭 [x, y, 돌림각]
const FRAME_PATHS = [];   // 틀 날실을 감는 U (틀 층에서 교차 순서를 다시 그릴 때 씀)
function drawSelvedge(c) {
  SEL_KNOTS.length = 0; FRAME_PATHS.length = 0;
  const endY = (r, x) => r.y + shape(r, x);
  const beige = rows.filter(r => !r.frame && !r.bottom), paths = [];
  for (let i = 0; i + 1 < beige.length; i++) {
    const side = i % 2 ? 1 : -1, x = side < 0 ? SEL.l : SEL.r;
    const pts = turnPts(x, endY(beige[i], x), endY(beige[i + 1], x), side);
    pts.push([x, endY(beige[i + 1], x)]); paths.push(pts);
  }
  // 틀 양옆: 잘린 줄은 틀 날실을 감고 다음 줄로 (바깥 끝에서 안 이어진 쪽 덩어리만). 짝 없이 남는 끝은 틀 날실에 매듭
  const cutI = beige.map((r, i) => r.cut ? i : -1).filter(i => i >= 0);
  cutI.forEach(i => {
    if (!beige[i + 1] || !beige[i + 1].cut) return;
    const fx = i % 2 ? F.x0 : F.x1, side = i % 2 ? 1 : -1;   // 바깥 끝이 왼쪽(짝수)이면 안쪽은 오른쪽 덩어리를 이음
    const pts = turnPts(fx, endY(beige[i], fx), endY(beige[i + 1], fx), side, FRAME_TURN);
    pts.push([fx, endY(beige[i + 1], fx)]); paths.push(pts); FRAME_PATHS.push(pts);
  });
  if (cutI.length) {
    const i0 = cutI[0], i1 = cutI[cutI.length - 1];
    const x0 = i0 % 2 ? F.x1 : F.x0, x1 = (i1 - 1) % 2 ? F.x1 : F.x0;
    SEL_KNOTS.push([x0, endY(beige[i0], x0), 0, x0 === F.x1 ? -1 : 1], [x1, endY(beige[i1], x1), 0, x1 === F.x1 ? -1 : 1]);
  }
  // 실이 화면 위에서 들어와서 맨 윗줄로, 맨 아랫줄에서 화면 밖으로
  const sideTop = 1, a = beige[0], xa = SEL.r, ya = endY(a, xa);   // 첫 꺾임이 왼쪽이니 윗줄의 오른쪽 끝이 비어 있음
  const tails = [];   // 실 끝 (끝이 둥글거나 날실 밑으로 들어감)
  const KT = '__KNOT_TAIL__';   // 매듭 꼬리 방향: out(천 바깥쪽으로 늘어짐) · orig(원본 방향 그대로, 오른쪽 끝에선 안쪽으로)
  if (SEL_START === 'knot') SEL_KNOTS.push([xa, ya, 0, KT === 'out' ? -1 : 1]);   // 바깥 날실에 묶고 시작 (틀 모서리와 같은 매듭)
  else if (SEL_START === 'top') { const t0 = turnPts(xa, ya, -40, sideTop); t0.unshift([xa, ya]); paths.push(t0); }
  else if (SEL_START === 'tuck') {   // 바깥 날실을 작게 감고 바로 아래로 되돌아와 두 칸 뒤 날실 밑으로 숨음
    const g = 11, rx = 13, pts = [];
    for (let i = 0; i <= 14; i++) { const t = -Math.PI / 2 + i / 14 * Math.PI; pts.push([xa + rx * Math.cos(t), ya + g / 2 + g / 2 * Math.sin(t)]); }
    pts.push([xa - 2 * WARP_GAP + WARP_W / 2 + 3, ya + g]); tails.push(pts);
  } else if (SEL_START === 'fray') {   // 산호 줄처럼 바깥 날실 밖으로 나와 세 갈래로 풀림
    tails.push([[xa, ya], [xa + FRAY_IN, ya]]);
    const fd = new Path2D(), x0 = xa + FRAY_IN - 2;
    FRAY.forEach(([dy, len, ang]) => { const yy = ya + dy * WEFT_W; fd.moveTo(x0, yy); fd.lineTo(x0 + len * Math.cos(ang), yy + len * Math.sin(ang)); });
    c.lineCap = 'round'; c.strokeStyle = C.weftBg; c.lineWidth = FRAY_W; c.stroke(fd);
  } else if (SEL_START === 'hang') {   // 꼬리가 바깥 날실을 넘어 아래로 늘어짐
    const R = 14, pts = [[xa, ya]];
    for (let i = 1; i <= 10; i++) { const t = i / 10 * Math.PI / 2; pts.push([xa + R * Math.sin(t), ya + R * (1 - Math.cos(t))]); }
    pts.push([xa + R + 2, ya + R + 30]); tails.push(pts);
  }
  const z = beige[beige.length - 1], sideBot = (beige.length - 2) % 2 ? -1 : 1, xz = sideBot < 0 ? SEL.l : SEL.r;
  if (SEL_START === 'knot') SEL_KNOTS.push([xz, endY(z, xz), 0, KT === 'out' && sideBot > 0 ? -1 : 1]);   // 끝도 바깥 날실에 묶어서 마무리
  else { const t1 = turnPts(xz, endY(z, xz), H + 40, sideBot); paths.push(t1); }
  const d = new Path2D(), tw = new Path2D();
  paths.forEach(p => { d.moveTo(...p[0]); p.slice(1).forEach(q => d.lineTo(...q)); twistAlong(tw, p); });
  c.lineJoin = 'round'; c.lineCap = 'round'; c.strokeStyle = C.weftBg; c.lineWidth = WEFT_W; c.stroke(d);
  const td = new Path2D(); tails.forEach(p => { td.moveTo(...p[0]); p.slice(1).forEach(q => td.lineTo(...q)); twistAlong(tw, p); });
  c.lineCap = SEL_START === 'tuck' ? 'butt' : 'round'; c.stroke(td);
  hatchStroke(c, tw, TWR.w * WEFT_W);
  // 산호 두 줄: 끝이 세 갈래로 풀림 (워드마크 실 끝과 같은 규칙)
  const fd = new Path2D();
  rows.filter(r => r.frame || r.bottom).forEach(r => [[SEL.l, -1], [SEL.r, 1]].forEach(([x, sd]) => {
    const y = endY(r, x), x0 = x + sd * (FRAY_IN - 2);
    FRAY.forEach(([dy, len, ang]) => { const yy = y + dy * WEFT_W; fd.moveTo(x0, yy); fd.lineTo(x0 + sd * len * Math.cos(ang), yy + len * Math.sin(ang)); });
  }));
  c.lineCap = 'round'; c.strokeStyle = C.weft; c.lineWidth = FRAY_W; c.stroke(fd);
}
const FRAY = [[-.3, 11 * TK, -.1], [.04, 15 * TK, .03], [.32, 9 * TK, .14]], FRAY_W = 2.6 * TK, FRAY_IN = 9 * TK;   // FRAY_IN: 바깥 날실 밖으로 실이 나와서 풀리기 시작하는 거리   // 풀린 가닥: [높이(실 굵기 비율), 길이, 벌어짐]

// 손을 놓는 순간 쥐고 있던 자리의 실이 살짝 튕김 (아래로 당겨졌다가 몇 번 출렁이고 멈춤)
const TWANG = {amp: 5, ms: 520, width: 20};
let twangNow = 0;
function twang(r, x) {
  if (!r.tw) return 0;
  let o = 0;
  for (const [xh, t0] of r.tw) {
    const k = twangNow - t0; if (k < 0 || k > TWANG.ms) continue;
    o += TWANG.amp * Math.exp(-k / 160) * Math.cos(k / 42) * Math.exp(-(((x - xh) / TWANG.width) ** 2));
  }
  return o;
}
// 응원이 걸린 자리: 두 손이 실을 아래로 움켜쥐어 당김 — 두 손 사이는 팽팽하게, 바깥은 곧게 비스듬히 (매듭이 남아도 그대로)
// 모든 꺾임은 부드러운 곡선으로: 넓게 처지는 부분(코사인 어깨) + 손 자리에서 쏙 끌려 들어가는 부분 + 손 옆 잔주름
const KINK = {sag: 7, reach: 60, pinch: 4.5, pw: 9, wr: 1.3, wl: 4.2, wd: 16};
function kink(r, x) {
  if (!r.holds) return 0;
  let sag = 0, pin = 0;
  for (const [xl, xr, g] of r.holds) {
    if (x < xl - KINK.reach - 30 || x > xr + KINK.reach + 30) continue;
    const dd = x < xl ? xl - x : x > xr ? x - xr : 0;
    const v = KINK.sag * g * (dd >= KINK.reach ? 0 : .5 * (1 + Math.cos(Math.PI * dd / KINK.reach)));
    if (v > sag) sag = v;
    for (const xh of [xl, xr]) {
      const u = x - xh;
      pin += g * (KINK.pinch * Math.exp(-((u / KINK.pw) ** 2))                                  // 손으로 쥔 자리: 실이 쏙 끌려 내려감
        + KINK.wr * Math.exp(-Math.abs(u) / KINK.wd) * Math.sin(u / KINK.wl) * Math.min(1, Math.abs(u) / 6));   // 쥔 손 양옆 잔주름 (우그러짐)
    }
  }
  return sag + pin;
}
const nearHold = (r, x) => r.holds && r.holds.some(([xl, xr]) => x > xl - KINK.reach - 10 && x < xr + KINK.reach + 10);
const yAt = (r, x) => r.y + shape(r, x) + twang(r, x) + kink(r, x);
function lineRow(d, r, a, b) {   // 손 자리·튕기는 곳은 촘촘하게 찍어서 꺾여 보이지 않게
  const tw = r.tw && r.tw.length;
  d.moveTo(a, yAt(r, a));
  for (let x = a; x < b;) { x = Math.min(b, x + (tw || nearHold(r, x) ? 2.5 : 10)); d.lineTo(x, yAt(r, x)); }
}
function twistRow(d, r, a, b, w) {   // 한쪽 가장자리에서 조금 앞쪽 반대 가장자리로 가는 짧은 사선 (워드마크 실과 같은 결)
  for (let x = Math.ceil(a / TW_DX) * TW_DX; x + TW_ADV <= b; x += TW_DX) {
    const y0 = yAt(r, x), y1 = yAt(r, x + TW_ADV);
    d.moveTo(x, y0 - TW_H); d.lineTo(x + TW_ADV, y1 + TW_H);
  }
}
// ── 손 자리 매듭 (워드마크 응원·기다림 루프의 매듭과 같은 모양): 응원 색 끈이 실을 한 바퀴 감고 꼬리 두 가닥 ──
// 실 방향 기준 좌표 (x = 실 방향, y = 아래). 앞 '/'는 실 위로(실에 틈), 뒤 '\'는 실 밑으로
const KL = {A: [-5, 12], B: [4, -11], C: [-4, -12.5], D: [5, 12], arc: [[7, -17], [-7, -17]]};
const KS = .8 * TK, KW = 5.6 * KS, KGAP = 12 * KS, HAND_DX = 23.5;   // 크기(실 굵기 비율에 맞춤) · 끈 굵기 · 실에 생기는 틈 · 응원 가운데에서 손까지
function knotPts(cx, cy, ang, g = 1) {   // g: 맺히는 정도 (0→1)
  const ca = Math.cos(ang), sa = Math.sin(ang), ks = KS * g;
  const T = p => [cx + (p[0] * ca - p[1] * sa) * ks, cy + (p[0] * sa + p[1] * ca) * ks];
  const A = T(KL.A), B = T(KL.B), Cc = T(KL.C), D = T(KL.D);
  const ext = (p, q) => { const dx = p[0] - q[0], dy = p[1] - q[1], l = Math.hypot(dx, dy); return [p[0] + dx / l * 8 * ks, p[1] + dy / l * 8 * ks]; };
  return {A, B, C: Cc, D, a0: T(KL.arc[0]), a1: T(KL.arc[1]), tA: ext(A, B), tB: ext(D, Cc)};
}
function rowSlope(r, x) { return Math.atan2(yAt(r, x + 1) - yAt(r, x - 1), 2); }
const KNOT_GROW = 260;   // 손 놓는 순간부터 매듭이 다 맺히기까지(ms) — 그다음 응원이 떨어짐
const easeBack = u => { const c1 = 1.7; return 1 + (c1 + 1) * (u - 1) ** 3 + c1 * (u - 1) ** 2; };
function knotsOf(r, h) {
  const k = h.leaveT ? twangNow - h.leaveT : 1e9, g = k >= KNOT_GROW ? 1 : Math.max(0, easeBack(k / KNOT_GROW));
  return [-HAND_DX, HAND_DX].map(dx => { const x = h.x + dx; return knotPts(x, yAt(r, x), rowSlope(r, x), g); });
}
let knotColor = C.weft;
function drawKnotBack(c, k) {   // 뒤 '\' (실 밑으로 지나감 → 실보다 먼저)
  c.lineCap = 'round'; c.strokeStyle = knotColor; c.lineWidth = KW;
  c.beginPath(); c.moveTo(...k.C); c.lineTo(...k.D); c.stroke();
}
function drawKnotFront(c, k) {   // 앞 '/' (실에 틈) + 위 고리 + 꼬리 두 가닥
  c.save(); c.lineCap = 'butt'; c.strokeStyle = C.bg; c.lineWidth = KGAP;
  if (CUT) { c.globalCompositeOperation = 'destination-out'; c.strokeStyle = '#000'; }
  c.beginPath(); c.moveTo(...k.A); c.lineTo(...k.B); c.stroke(); c.restore();
  c.lineCap = 'round'; c.strokeStyle = knotColor; c.lineWidth = KW;
  c.beginPath(); c.moveTo(...k.tA); c.lineTo(...k.A); c.lineTo(...k.B);
  c.bezierCurveTo(...k.a0, ...k.a1, ...k.C); c.stroke();
  c.beginPath(); c.moveTo(...k.D); c.lineTo(...k.tB); c.stroke();
}

function holdsOf(ri, tn) {   // 이 줄에서 실을 쥐고 있는 손들 (걸리는 순간엔 당겨지며 살짝 출렁)
  return hung.filter(h => h.ri === ri).map(h => {
    const k = h.hangT ? tn - h.hangT : 1e9, g = k > 700 ? 1 : 1 - Math.exp(-k / 130) * Math.cos(k / 40);   // 걸리는 순간 확 당겨졌다 출렁
    return [h.x - HAND_DX, h.x + HAND_DX, g];
  });
}
function drawRow(r, ri) {
  const c = r.c;
  r.holds = holdsOf(ri, performance.now());
  c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, r.el.width, r.el.height); c.restore();
  const d = new Path2D(), tw = new Path2D();
  c.save();
  if (DEPTH) {   // 뒤 가닥은 화면 가운데를 기준으로 작게 — 실은 화면 밖까지, 응원·매듭도 같이 작아짐
    c.translate(W / 2, r.y); c.scale(r.s, r.s); c.translate(-W / 2, -r.y);
    const a = W / 2 - (W / 2 + 40) / r.s, b = W / 2 + (W / 2 + 40) / r.s;
    lineRow(d, r, a, b); twistRow(tw, r, a, b, WEFT_W);
  }
  else if (r.cut) { lineRow(d, r, SEL.l, F.x0); lineRow(d, r, F.x1, SEL.r); twistRow(tw, r, SEL.l, F.x0 - 2, WEFT_W); twistRow(tw, r, F.x1 + 2, SEL.r, WEFT_W); }
  else { const e = r.frame || r.bottom ? FRAY_IN : 0; lineRow(d, r, SEL.l - e, SEL.r + e); twistRow(tw, r, SEL.l - e, SEL.r + e, WEFT_W); }
  if (!CUT) { c.lineCap = 'butt'; c.strokeStyle = C.bg; c.lineWidth = WEFT_W + 5; c.stroke(d); }
  knotColor = C.cheer;   // 매듭은 응원 색 — 다녀간 응원의 흔적
  const ks = hung.filter(h => h.ri === ri && h.knot).flatMap(h => knotsOf(r, h));   // 응원이 떠난 자리의 매듭
  ks.forEach(k => drawKnotBack(c, k));
  c.lineJoin = 'round'; c.lineCap = r.frame || r.bottom ? 'butt' : 'round'; c.strokeStyle = DEPTH ? mixHex(C.weftBg, C.bg, r.z * DEP.fade) : r.frame || r.bottom ? C.weft : C.weftBg; c.lineWidth = WEFT_W; c.stroke(d);   // 틀 위·아래 씨실만 산호, 나머지는 날실 톤보다 한 단계 진한 베이지
  hatchStroke(c, tw, TWR.w * WEFT_W);
  const od = new Path2D();
  overs.forEach(([oi, x]) => { if (oi !== ri) return; const y = yAt(r, x); od.moveTo(x, y - WEFT_W / 2 - 5); od.lineTo(x, y + WEFT_W / 2 + 5); });
  strand(c, od, C.warp, WARP_W, true);
  ks.forEach(k => drawKnotFront(c, k));
  const tn = performance.now();
  for (const h of hung) {
    if (h.ri !== ri) continue;
    if (h.knot && !(h.leaveT && tn - h.leaveT < KNOT_GROW)) continue;   // 매듭이 다 맺히면 응원은 떨어져 나감 (떨어지는 건 따로 그림)
    const hy = (yAt(r, h.x - HAND_DX) + yAt(r, h.x + HAND_DX)) / 2 - 2;   // 손이 실을 쥔 높이
    c.save(); c.translate(h.x + (h.dx || 0), hy + (h.dy || 0)); c.rotate(h.a * Math.PI / 180);
    c.drawImage(sprite, -36, -14, sprite.width / S, sprite.height / S); c.restore();
  }
  c.restore();
  r.dirty = false;
}

// ── 걸린 응원 ─────────────────────────────
let hung = [];
function addCheer(ri, x, fresh, dx = 0, dy = 0, ts = Date.now()) {   // dx·dy: 커서 응원 자리에서 실까지 남은 거리 → 짧게 올라붙음
  hung.push({ri, x, ts, a: 0, swing: fresh ? 0 : (Math.random() - .5) * 4, sv: fresh ? 150 : 0, dx, dy, hangT: fresh ? performance.now() : 0});
  rows[ri].dirty = true;
}
try { (JSON.parse(localStorage.getItem(KEY)) || []).forEach(([ri, x, ts, k]) => { if (!rows[ri]) return; addCheer(ri, x, false, 0, 0, ts || 0); if (k) hung[hung.length - 1].knot = true; }); } catch (e) {}
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(hung.map(c => [c.ri, Math.round(c.x), c.ts, c.knot ? 1 : 0]))); } catch (e) {} };
function freeAt(ri, x) { return rowOpen(rows[ri], x) && !hung.some(c => !c.knot && c.ri === ri && Math.abs(c.x - x) < MIN_GAP); }   // 매듭 자리엔 다시 걸 수 있음
// 응원 → 매듭: 오늘 건 게 아니거나, 오늘 것 중 최근 MAX_CHEERS개 밖이면 (animate면 떨어지는 모습)
const dayOf = ts => new Date(ts).toDateString();
function retire(animate) {
  if (DEPTH) {   // 최근 것부터 DEP.per개씩 앞 가닥부터 채우고, 맨 뒤 가닥보다 더 밀리면 매듭만 남기고 떨어짐
    const live = hung.filter(c => !c.knot).sort((a, b) => b.ts - a.ts), last = rows.length - 1;
    live.forEach((c, i) => {
      const L = Math.floor(i / DEP.per);
      if (L > last) {
        if (c.ri !== last) { rows[c.ri].dirty = true; c.ri = last; }
        c.knot = true; c.leaveT = animate ? performance.now() : 0; rows[last].dirty = true;
        if (animate) { const r = rows[last]; (r.tw = r.tw || []).push([c.x - HAND_DX, c.leaveT], [c.x + HAND_DX, c.leaveT]); }
      } else if (c.ri !== L) { rows[c.ri].dirty = true; c.ri = L; c.dx = 0; c.dy = 0; c.sv += 60; rows[L].dirty = true; }
    });
    return;
  }
  const today = dayOf(Date.now());
  const live = hung.filter(c => !c.knot && c.ts && dayOf(c.ts) === today).sort((a, b) => b.ts - a.ts);
  const keep = new Set(live.slice(0, MAX_CHEERS));
  hung.forEach(c => {
    if (c.knot || keep.has(c)) return;
    c.knot = true; c.leaveT = animate ? performance.now() : 0; rows[c.ri].dirty = true;
    if (animate) { const r = rows[c.ri]; (r.tw = r.tw || []).push([c.x - HAND_DX, c.leaveT], [c.x + HAND_DX, c.leaveT]); }
  });
}
retire(false);
setInterval(() => retire(true), 60000);   // 자정이 지나면 어제 응원은 매듭으로

// 떨어져 나가는 응원: 줄 그림 밖으로 나가니까 따로 떠 있는 층에 그림
function fallStep(c, k) {
  if (c.fallDone) return;
  const r = rows[c.ri], y0 = yAt(r, c.x);
  if (!c.fallEl) {
    c.fallEl = document.createElementNS(NS, 'svg'); c.fallEl.setAttribute('class', 'fall'); c.fallEl.setAttribute('viewBox', '-60 -30 120 120');
    c.fallEl.innerHTML = '<use href="#cheer"></use>'; $('fallL').appendChild(c.fallEl);
  }
  const s = k / 1000, rs = r.s || 1, x0 = W / 2 + (c.x - W / 2) * rs, ys = r.y + (y0 - r.y) * rs, y = ys + .5 * 2400 * s * s, a = c.a + s * 25;
  c.fallEl.style.transform = `translate(${x0.toFixed(1)}px, ${y.toFixed(1)}px) rotate(${a.toFixed(1)}deg) scale(${rs})`;
  if (y > H + 80) { c.fallEl.remove(); c.fallEl = null; c.fallDone = true; }
}
function stepBoard(dt, now) {
  twangNow = now;
  rows.forEach(r => { if (r.tw) r.tw = r.tw.filter(([, t0]) => now - t0 < TWANG.ms); });
  const t = now / 1000;
  rows.forEach(r => {   // 줄마다 제 박자로 살짝 오르내림 (틀 위·아래 줄은 팽팽하게 고정)
    if (!r.amp) return;
    const o = r.amp * Math.sin(t * 2 * Math.PI / r.per + r.ph2);
    if (Math.abs(o - r.off) > .02) { r.off = o; r.el.style.transform = `translateY(${o.toFixed(2)}px)`; }
  });
  for (const c of hung) {
    if (c.knot) {
      if (!c.leaveT) continue;
      const k = now - c.leaveT;
      if (k < Math.max(TWANG.ms, KNOT_GROW) + 40) rows[c.ri].dirty = true;
      if (k >= KNOT_GROW) fallStep(c, k - KNOT_GROW);   // 매듭이 맺힌 뒤 응원이 화면 아래로 떨어져 나감 (인스타 루프처럼 실제 중력)
      continue;
    }
    if (c.hangT && now - c.hangT < 740) rows[c.ri].dirty = true;   // 실이 당겨지며 출렁이는 중
    if (c.dy || c.dx) {   // 실로 올라붙는 중
      const k = Math.exp(-dt * 22); c.dx *= k; c.dy *= k;
      if (Math.abs(c.dx) < .2 && Math.abs(c.dy) < .2) { c.dx = 0; c.dy = 0; }
      rows[c.ri].dirty = true;
    }
    if (Math.abs(c.sv) < .3 && Math.abs(c.swing) < .03) { if (c.swing || c.sv) { c.swing = 0; c.sv = 0; c.a = 0; rows[c.ri].dirty = true; } continue; }
    c.sv += (-c.swing * 28 - c.sv * 2.2) * dt;    // 걸린 뒤 흔들리다 멈춤
    c.swing += c.sv * dt; c.a = c.swing;
    rows[c.ri].dirty = true;
  }
  const lv = hung.filter(c => !c.knot);
  if (now - idle > 6000 && now > nextWiggle && lv.length) {   // 아무도 없을 때 가끔 하나가 흔들림
    lv[Math.floor(Math.random() * lv.length)].sv += 90;
    nextWiggle = now + 1800 + Math.random() * 2500;
  }
  rows.forEach((r, ri) => { if (r.dirty) drawRow(r, ri); });
}

// ── 커서: 화살표·손까지 전부 직접 그림 (맥 기본 커서는 숨김) ──
// 기본 커서와 나란히 따라가면 응원만 늦게 보이니까, 커서 전체를 한 덩어리로 그려서 같이 움직이게 함
// 평소: 화살표 + 아래 매달린 응원 / 커서 끝이 가로실에 닿으면(걸 수 있으면): 쥔 손 + 응원 / 한동안 가만히: 화살표 + 기다림 + 말풍선
const board = $('board'), cur = $('curLayer'), bob = $('bobDiv'), curFlip = $('curFlip'), curUse = $('curUse');
const ptArrow = $('ptArrow'), ptFist = $('ptFist'), ptSvg = $('ptSvg');
const st = $('status'), stKR = $('stKR'), stEN = $('stEN'), stDots = $('stDots'), stPlate = $('stPlate');
const ST = {kr: {dx: 151.63, dy: 23.16}, en: {dx: 101.23, dy: 20.16}};   // 점 위치: 글자 끝 기준
let P = null, inBoard = false, hit = null, curState = 'cheer', flipTo = 'cheer', flipStart = -1, waitSince = 0;
let lastMove = performance.now(), idle = performance.now(), nextWiggle = 0;
let th = 0, om = 0, vS = 0, lastPX = 0, lastEvT = 0, releasedAt = -1e9, shakeAt = -1e9;
let locked = false, insT0 = 0, seen = false, agT0 = 0;
const ins = $('ins'), inPlate = $('inPlate'), inKR = $('inKR'), inEN = $('inEN');
const agn = $('agn'), agPlate = $('agPlate'), agKR = $('agKR'), agEN = $('agEN');
const now = () => performance.now();
function startFlip(to) { flipTo = to; flipStart = now(); }
function bubble(w, flip) {   // 말풍선: 둥근 네모 + 기다림 쪽을 향한 꼬리
  const x0 = -12, y0 = -8, x1 = w - 12, y1 = 36, r = 14;
  const tail = flip ? `V8 L${x1 + 14} 12 L${x1} 20` : '';
  const tailL = flip ? '' : `V20 L${x0 - 14} 12 L${x0} 8`;
  return `M${x0 + r} ${y0} H${x1 - r} Q${x1} ${y0} ${x1} ${y0 + r} ${tail} V${y1 - r} Q${x1} ${y1} ${x1 - r} ${y1} H${x0 + r} Q${x0} ${y1} ${x0} ${y1 - r} ${tailL} V${y0 + r} Q${x0} ${y0} ${x0 + r} ${y0} Z`;
}
function findHit() {   // 커서 끝이 가로 실(씨실)에 닿았나 — 닿았고 걸 수 있는 자리면 그 자리
  if (!P || !inBoard || locked || curState !== 'cheer' || flipStart >= 0 || now() - releasedAt < 700) return null;
  let best = null;
  rows.forEach((r, ri) => {
    const lim = hit && hit.ri === ri ? SNAP + 6 : SNAP;   // 한 번 닿으면 조금 더 멀어져야 떨어짐 (깜빡임 방지)
    const d = Math.abs(waveY(r, P.x) - P.y); if (d < lim && (!best || d < best.d)) best = {ri, d};
  });
  if (!best || !freeAt(best.ri, P.x)) return null;
  return {ri: best.ri, x: P.x};
}
// 응원 손 위치 (커서 끝 기준, 판 단위). 화살표·손은 화면에서 늘 같은 크기라 화면 px ÷ 배율
function handsAt(mode, who) {
  const s = stageScale;
  if (mode === 'grab') return {x: 0, y: GRAB_Y / s};
  if (who === 'wait') return {x: HOLD.x / s, y: 22 / s + 48};   // 기다림은 몸이 손 위라 더 아래에
  return {x: HOLD.x / s, y: HOLD.y / s};
}
const GRAB_Y = 20;
let mode = 'arrow';
function place() {   // 마우스가 움직이는 그 순간 커서 전체를 옮김
  if (!P) return;
  parallax();
  cur.style.transform = `translate(${P.x.toFixed(1)}px, ${P.y.toFixed(1)}px)`;
}
function update(t) {
  if (!P) return;
  hit = findHit();
  mode = hit ? 'grab' : 'arrow';
  ptArrow.style.display = mode === 'arrow' ? '' : 'none';
  ptFist.style.display = mode === 'grab' ? '' : 'none';
  let who = curState, sq = 1;
  if (flipStart >= 0) {   // 뒤집기: 손 쪽을 축으로 납작해졌다가 반대 모양으로 (12fps 계단)
    const k = Math.min(1, Math.floor((t - flipStart) / 83) / 6);
    who = k < .5 ? (flipTo === 'wait' ? 'cheer' : 'wait') : flipTo;
    sq = Math.abs(Math.cos(Math.PI * k));
    if (k >= 1) { flipStart = -1; curState = flipTo; who = curState; sq = 1; if (curState === 'wait') waitSince = t; }
  }
  if (curUse.getAttribute('href') !== '#' + who) curUse.setAttribute('href', '#' + who);
  curFlip.setAttribute('transform', sq === 1 ? '' : `scale(1 ${Math.max(.05, sq).toFixed(3)})`);
  const h = handsAt(mode, who);
  const since = t - releasedAt, g = locked ? 0 : since < 700 ? 0 : Math.min(1, Math.floor((since - 700) / 83) / 3);   // 건 뒤엔 커서에 아무것도 안 매달림
  const sk = t - shakeAt < 300 ? Math.sin((t - shakeAt) / 300 * Math.PI * 4) * 4 : 0;   // 못 거는 곳 → 도리도리
  bob.style.display = g > 0 ? '' : 'none';
  bob.style.transform = `translate(${(h.x + sk).toFixed(1)}px, ${h.y.toFixed(1)}px) rotate(${(who === 'wait' ? 0 : th).toFixed(1)}deg) scale(${g})`;
  // 안내 말풍선: 새 사람이 잡았을 때, 커서 응원 옆에 한·영 한 쌍 × SAY_PAIRS
  const ik = t - insT0, showIns = insT0 && curState === 'cheer' && flipStart < 0 && g >= 1 && ik < SAY_EVERY * 2 * SAY_PAIRS;
  ins.style.display = showIns ? '' : 'none';
  if (showIns) {
    const en = Math.floor(ik / SAY_EVERY) % 2 === 1, w = (en ? INS_W.en : INS_W.kr) + 24, flip = P.x > W - 260;
    inKR.style.display = en ? 'none' : ''; inEN.style.display = en ? '' : 'none';
    inPlate.setAttribute('d', sayPath(w, flip));
    ins.setAttribute('transform', `translate(${(flip ? h.x - 40 - w : h.x + 40).toFixed(1)} ${(h.y + 30).toFixed(1)})`);
  }
  // '이미 응원했어요' (잠긴 상태에서 누르면 한·영 한 쌍)
  const ak = t - agT0, showAg = agT0 && locked && ak < SAY_EVERY * 2;
  agn.style.display = showAg ? '' : 'none';
  if (showAg) {
    const en = Math.floor(ak / SAY_EVERY) % 2 === 1;
    agKR.style.display = en ? 'none' : ''; agEN.style.display = en ? '' : 'none';
    const w = (en ? AGAIN_W.en : AGAIN_W.kr) + 24, flip = P.x > W - 260;
    agPlate.setAttribute('d', sayPath(w, flip));
    const s = stageScale;   // 화살표 오른쪽 옆 (판 단위로 환산)
    agn.setAttribute('transform', `translate(${(flip ? -8 / s - 10 - w : 22 / s + 10).toFixed(1)} ${(12 / s).toFixed(1)})`);
  }
  // '기다리는 중' 말풍선 (기다림이고 커서가 멈춰 있을 때)
  const showSt = curState === 'wait' && flipStart < 0 && t - lastMove > 2500 && !showAg;
  st.style.display = showSt ? '' : 'none';
  if (showSt) {
    const k = t - Math.max(waitSince, lastMove + 2500), en = Math.floor(k / LANG_EVERY) % 2 === 1, L = en ? ST.en : ST.kr;
    stKR.style.display = en ? 'none' : ''; stEN.style.display = en ? '' : 'none';
    const n = [1, 2, 3, 2][Math.floor(k / DOT_EVERY) % 4];
    [...stDots.children].forEach((c, i) => { c.style.display = i < n ? '' : 'none'; c.setAttribute('cx', (L.dx + i * 8.64).toFixed(2)); c.setAttribute('cy', L.dy); });
    const w = L.dx + 2 * 8.64 + 1.86 + 24, flip = P.x > W - 200;
    stPlate.setAttribute('d', bubble(w, flip));
    st.setAttribute('transform', `translate(${h.x.toFixed(1)} ${(h.y - 22).toFixed(1)}) ` + (flip ? `translate(${(-40 - w * .5 + 6).toFixed(1)} -28) scale(.5)` : 'translate(40 -28) scale(.5)'));
  }
}
function stepCursor(dt, t) {
  if (guide.classList.contains('on')) lastMove = t;   // 가이드 읽는 동안은 가만히 있는 걸로 안 셈
  if (locked && t - lastMove > UNLOCK_AFTER) {   // 그 사람이 떠났다고 보고 다음 사람 차례: 커서에 기다림이 다시 생겨 기다림
    locked = false; flipStart = -1; curState = 'wait'; waitSince = t; releasedAt = t - 700; curUse.setAttribute('href', '#wait');
  }
  if (curState === 'cheer' && flipStart < 0 && !locked && t - lastMove > WAIT_AFTER) startFlip('wait');
  if (t - lastMove > 50) vS *= Math.pow(.02, dt);
  const tgt = Math.max(-SWING_MAX, Math.min(SWING_MAX, vS * .022));
  om += (90 * (tgt - th) - 7 * om) * dt; th += om * dt;
  th = Math.max(-SWING_MAX - 4, Math.min(SWING_MAX + 4, th));
  update(t);
}

let last = now();
function frame(t) {
  const dt = Math.min(.05, (t - last) / 1000); last = t;
  stepBoard(dt, t);
  stepCursor(dt, t);
  drawDone(t);
  requestAnimationFrame(frame);
}

stage.addEventListener('pointermove', e => {
  const p = new DOMPoint(e.clientX, e.clientY).matrixTransform(board.getScreenCTM().inverse());
  P = {x: p.x, y: p.y};
  inBoard = !(mark.contains(e.target) || guide.contains(e.target));
  cur.style.display = inBoard ? '' : 'none';
  ptSvg.style.transform = `scale(${(1 / stageScale).toFixed(4)})`;   // 화살표·손은 화면에서 늘 같은 크기
  const dtE = (e.timeStamp - lastEvT) / 1000;
  if (dtE > 0 && dtE < .1) vS = vS * .7 + ((p.x - lastPX) / dtE) * .3;
  lastPX = p.x; lastEvT = e.timeStamp; lastMove = now();
  if (curState === 'wait' && flipStart < 0 && !locked) { startFlip('cheer'); insT0 = now() + 500; }   // 새 사람: 다시 응원 + 안내
  if (!seen) { seen = true; if (curState === 'cheer' && !locked) insT0 = now(); }   // 처음 켜고 첫 사람
  place(); update(now());
});
stage.addEventListener('pointerleave', () => { cur.style.display = 'none'; inBoard = false; });

// ── 말풍선 (응원 노랑): 응원 얼굴 오른쪽에, 꼬리가 응원을 가리킴. 화면 오른쪽 끝이면 왼쪽 ─────────────
function sayPath(w, flip) {
  const h = 30, r = 12, x0 = 0, y0 = -h / 2, x1 = w, y1 = h / 2;
  const tail = flip ? `V-5 L${x1 + 10} 0 L${x1} 5` : '', tailL = flip ? '' : `V5 L${x0 - 10} 0 L${x0} -5`;
  return `M${x0 + r} ${y0} H${x1 - r} Q${x1} ${y0} ${x1} ${y0 + r} ${tail} V${y1 - r} Q${x1} ${y1} ${x1 - r} ${y1} H${x0 + r} Q${x0} ${y1} ${x0} ${y1 - r} ${tailL} V${y0 + r} Q${x0} ${y0} ${x0 + r} ${y0} Z`;
}
// 걸린 응원 옆 '응원했어요/cheered' (한·영 한 쌍 × SAY_PAIRS)
let done = null;
const doneSvg = $('pendSvg'), pdPlate = $('pdPlate'), pdKR = $('pdKR'), pdEN = $('pdEN'), doneG = $('pend');
function drawDone(t) {
  const k = done ? t - done.t0 : 1e9;
  if (k > SAY_EVERY * 2 * SAY_PAIRS || !hung.includes(done && done.c) || done.c.knot) { doneSvg.style.display = 'none'; done = null; return; }
  doneSvg.style.display = '';
  const en = Math.floor(k / SAY_EVERY) % 2 === 1, c = done.c, ry = waveY(rows[c.ri], c.x), flip = c.x > W - 220;
  pdKR.style.display = en ? 'none' : ''; pdEN.style.display = en ? '' : 'none';
  const w = (en ? DONE_W.en : DONE_W.kr) + 24;
  pdPlate.setAttribute('d', sayPath(w, flip));
  doneG.setAttribute('transform', `translate(${(flip ? c.x - 40 - w : c.x + 40).toFixed(1)} ${(ry + 30).toFixed(1)})`);
}

// 조작: 실에 닿은 상태(손 커서)에서 누르면 그 자리에 바로 걸리고 '응원했어요'가 뜸. 그 뒤 커서는 기다림(한 사람 한 번). 워드마크를 누르면 가이드
const openGuide = on => { guide.classList.toggle('on', on); mark.classList.toggle('off', on); };
stage.addEventListener('click', e => {
  idle = now();
  if (guide.classList.contains('on')) { if (!guide.contains(e.target)) openGuide(false); return; }
  if (mark.contains(e.target)) { openGuide(true); return; }
  if (hit) {
    const ry = waveY(rows[hit.ri], hit.x);
    addCheer(hit.ri, hit.x, true, 0, P.y + GRAB_Y / stageScale - ry); retire(true); save();
    done = {c: hung[hung.length - 1], t0: now()};
    locked = true; insT0 = 0;                          // 한 사람 한 번: 커서는 그냥 화살표로, 다음 사람까지 못 걺
    flipStart = -1; curState = 'cheer';
    hit = null; th = 0; om = 0; update(now());
  }
  else if (locked) { agT0 = now(); shakeAt = now(); }   // 이미 걸었음 → 알려 줌
  else shakeAt = now();
});
guide.querySelector('button').addEventListener('click', e => { e.stopPropagation(); openGuide(false); });
mark.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openGuide(true); } });
setInterval(() => { if (guide.classList.contains('on') && now() - idle > 60000) openGuide(false); }, 5000);

// 설치·점검용 숨은 키: Shift+R 다 지우기, Esc 가이드 닫기
addEventListener('keydown', e => {
  if (e.shiftKey && (e.key === 'R' || e.key === 'r')) { done = null; locked = false; hung = []; rows.forEach(r => r.dirty = true); save(); }
  if (e.shiftKey && (e.key === 'K' || e.key === 'k')) { hung.forEach(c => { if (!c.knot) { c.knot = true; c.leaveT = performance.now(); rows[c.ri].dirty = true; } }); save(); }   // 점검용: 지금 응원 전부 매듭으로
  if (e.key === 'Escape') openGuide(false);
  const vk = {Digit1: 'base', Digit2: 'color', Digit3: 'thick', Digit4: 'both', Digit5: 'jogak', Digit6: 'depth'}[e.code];
  if (e.shiftKey && CUT && (e.code === 'KeyN' || e.code === 'KeyB')) {   // 조각 배치 다음(N)·이전(B) — 번호가 1씩 바뀜
    try { localStorage.setItem('silsigan-jogak-seed', String(Math.max(1, SEED + (e.code === 'KeyN' ? 1 : -1)))); } catch (er) {} location.reload();
  }
  if (e.shiftKey && vk) { try { localStorage.setItem('silsigan-variant', vk); } catch (er) {} location.reload(); }
});
addEventListener('resize', fit); fit();
requestAnimationFrame(frame);
}
</script>
<script>
// 가운데 워드마크 모션: '실·시간 Motion'(종이·잉크 질감 빼고 라인 보일 유지)을 12fps 132프레임 그대로 영상으로 구워 재생 — 제일 가벼움.
// 영상이 안 되는 환경이면 같은 모션을 코드(SVG)로 대신 돌림.
{
const B64 = "__WM_MP4__";
const v = document.getElementById('wmv'), box = document.getElementById('wmsvg');
let fell = false;
function fallback() { if (fell) return; fell = true; v.remove(); box.hidden = false; svgMotion(); }
try {
  const bin = atob(B64), u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  v.src = URL.createObjectURL(new Blob([u8], {type: 'video/mp4'}));
  v.addEventListener('error', fallback);
  const p = v.play(); if (p) p.catch(() => {});
  setTimeout(() => { if (v.readyState < 2) fallback(); }, 4000);
} catch (e) { fallback(); }
function svgMotion() {
__MOTION_JS__
}
}
</script>
</body>
</html>
'''
import base64, os
for k, v in [('__FRAME_TURN__', os.environ.get('FRAME_TURN', '9')), ('__PANEL_PITCH__', os.environ.get('PANEL_PITCH', '3')), ('__PANEL_W__', os.environ.get('PANEL_W', '2.2')), ('__PANEL_COLOR__', os.environ.get('PANEL_COLOR', '#F1ECE6')), ('__KNOT_TAIL__', os.environ.get('KNOT_TAIL', 'out')), ('__SEL_START__', os.environ.get('SEL_START', 'knot')), ('__AGKR__', P['ag_kr']), ('__AGEN__', P['ag_en']), ('__INKR__', P['in_kr']), ('__INEN__', P['in_en']), ('__CFKR__', P['cf_kr']), ('__CFEN__', P['cf_en']), ('__WM_MP4__', base64.b64encode(open('/home/claude/render/wordmark.mp4','rb').read()).decode()), ('__STKR__', P['st_kr']), ('__STEN_WA__', P['st_en_wa']), ('__STEN_I__', P['st_en_i']), ('__STEN_REST__', P['st_en_rest']), ('__MOTION_SVG__', open('/home/claude/motion_src/motion_svg.html').read()), ('__MOTION_JS__', open('/home/claude/motion_src/motion.js').read()), ('__KNOT__', P['knot']), ('__WM2__', P['wm2']), ('__WM__', P['wm']), ('__CHEER__', P['cheer']), ('__WAIT__', P['wait']), ('__CE__', P['ce']), ('__WE__', P['we'])]:
    HTML = HTML.replace(k, v)
open(os.environ.get('OUT', '/home/claude/board/index.html'), 'w').write(HTML)
print(len(HTML))
