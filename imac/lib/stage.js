// 무대: 1920×1080 판을 창에 맞추고, 마우스 좌표를 판 좌표로 바꾸고, 캔버스를 선명하게(레티나) 준비
import {CFG} from '../config.js';

const {w: W, h: H} = CFG.stage;
export {W, H};
export const stage = document.getElementById('stage');
let scale = 1;

function fit() {
  scale = Math.min(innerWidth / W, innerHeight / H);
  stage.style.transform = `translate(-50%, -50%) scale(${scale})`;
}
addEventListener('resize', fit); fit();

// 색을 CSS 변수로도 넣어 둠 (style.css에서 씀)
for (const [k, v] of Object.entries(CFG.color)) document.documentElement.style.setProperty('--' + k, v);

/** 화면 좌표 → 판 좌표 */
export function toStage(e) {
  const r = stage.getBoundingClientRect();
  return {x: (e.clientX - r.left) / scale, y: (e.clientY - r.top) / scale};
}

/** 판 크기 캔버스 준비 (선명하게 2배로 그리고 판 좌표로 그리게 맞춰 둠) */
export function setupCanvas(cv, dpr = Math.min(2, devicePixelRatio || 1) * 1) {
  cv.width = W * dpr; cv.height = H * dpr;
  cv.style.width = W + 'px'; cv.style.height = H + 'px';
  const ctx = cv.getContext('2d');
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return ctx;
}
