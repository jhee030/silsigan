// ── 장면 ─────────────────────────────────────────
// 지금은 새로 시작하기 위한 가장 작은 예시: 처진 실 몇 가닥 + 누르면 그 자리에 응원이 걸리고 시각이 찍힘.
// 베틀·조각·이어달리기는 여기서부터 새로 짜면 됨. 공용 부품은 lib/ 에 있음.
//   lib/stage.js  무대 맞춤·좌표 변환·캔버스 준비
//   lib/thread.js 실 그리기 규칙 (빗금·풀린 올·곡선엔 빗금 없음)
//   lib/parts.js  응원·기다림·매듭·워드마크 그림
// 숨은 키: Shift+R 판 비우기
import {CFG} from './config.js';
import {W, H, stage, toStage, setupCanvas} from './lib/stage.js';
import {drawThread, sampleSag, yOn} from './lib/thread.js';
import {loadParts, drawPart} from './lib/parts.js';

const ctx = setupCanvas(document.getElementById('cv'));
await loadParts();

// 실: 화면을 가로지르는 처진 실 6가닥 (예시)
const threads = [220, 360, 500, 640, 780, 920].map((y, i) => ({pts: sampleSag([-30, y], [W + 30, y], 14 + (i % 3) * 6)}));

// 걸린 응원: {t: 실 번호, x, ts: 건 시각, a: 흔들림 각, v: 각속도}
let cheers = [];
try { cheers = (JSON.parse(localStorage.getItem(CFG.store)) || []).map(c => ({...c, a: 0, v: 0})); } catch (e) {}
const save = () => { try { localStorage.setItem(CFG.store, JSON.stringify(cheers.map(({t, x, ts}) => ({t, x, ts})))); } catch (e) {} };

const hhmm = ts => { const d = new Date(ts); return String(d.getHours()).padStart(2, '0') + ':' + String(d.getMinutes()).padStart(2, '0'); };

function nearThread(p) {   // 커서에서 가장 가까운 실 (CFG.cheer.snap 안일 때만)
  let best = null;
  threads.forEach((th, t) => { const y = yOn(th.pts, p.x); const d = Math.abs(y - p.y); if (d < CFG.cheer.snap && (!best || d < best.d)) best = {t, d}; });
  return best;
}

function draw() {
  ctx.fillStyle = CFG.color.bg; ctx.fillRect(0, 0, W, H);
  threads.forEach(th => drawThread(ctx, th.pts, {w: CFG.thread.w, color: CFG.color.thread, cut: CFG.color.bg, hatch: CFG.thread.hatch}));
  ctx.font = '13px -apple-system, sans-serif'; ctx.fillStyle = CFG.color.thread; ctx.textAlign = 'center';
  for (const c of cheers) {
    const y = yOn(threads[c.t].pts, c.x);
    drawPart(ctx, 'cheer', c.x, y, {rot: c.a, scale: CFG.cheer.scale});
    ctx.globalAlpha = .6; ctx.fillText(hhmm(c.ts), c.x, y + 78); ctx.globalAlpha = 1;   // 시각 (임시 서체 — 준희 서체 숫자 SVG로 바꿀 자리)
  }
}

// 흔들림: 걸린 직후만 움직이고 멈추면 그리기도 쉼
let running = false, lastT = 0;
function tick(t) {
  const dt = Math.min(.05, (t - lastT) / 1000 || 0); lastT = t;
  let moving = false;
  for (const c of cheers) {
    if (!c.v && !c.a) continue;
    c.v += (-c.a * 30 - c.v * 2.4) * dt; c.a += c.v * dt;
    if (Math.abs(c.a) < .05 && Math.abs(c.v) < .2) { c.a = 0; c.v = 0; } else moving = true;
  }
  draw();
  if (moving) requestAnimationFrame(tick); else running = false;
}
const kick = () => { if (!running) { running = true; lastT = performance.now(); requestAnimationFrame(tick); } };

stage.addEventListener('pointermove', e => { stage.style.cursor = nearThread(toStage(e)) ? 'pointer' : 'default'; });
stage.addEventListener('click', e => {
  const p = toStage(e), hit = nearThread(p);
  if (!hit) return;
  cheers.push({t: hit.t, x: p.x, ts: Date.now(), a: 0, v: CFG.cheer.swing * 9});
  save(); kick();
});
addEventListener('keydown', e => { if (e.shiftKey && e.code === 'KeyR') { cheers = []; save(); draw(); } });

draw();
