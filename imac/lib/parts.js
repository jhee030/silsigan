// 그림 부품: 응원·기다림·매듭·워드마크 (준희 원본 SVG를 assets/에 그대로)
// ax, ay = 거는 기준점 (응원은 두 손 가운데, 기다림은 손, 매듭은 동그란 매듭 가운데) — SVG 원본 단위

const DEF = {
  cheer:    {src: 'assets/cheer.svg',    w: 131.04, h: 119.59, ax: 65.52, ay: 23.71},
  wait:     {src: 'assets/wait.svg',     w: 131.04, h: 119.58, ax: 65.52, ay: 96.90},
  knot:     {src: 'assets/knot.svg',     w: 33.44,  h: 48.84,  ax: 16.74, ay: 13.54},
  wordmark: {src: 'assets/wordmark.svg', w: 929.4,  h: 355.49, ax: 464.7, ay: 177.7},
};

export const parts = {};
/** 부품 그림을 다 불러옴 (선명하게 2배 크기로 미리 그려 둠) */
export async function loadParts() {
  await Promise.all(Object.entries(DEF).map(([k, d]) => new Promise(res => {
    const img = new Image();
    img.onload = () => { parts[k] = {...d, img}; res(); };
    img.onerror = () => { console.warn('부품을 못 불러옴', d.src); res(); };
    img.src = d.src;
  })));
  return parts;
}

/** 부품 하나 그리기: 기준점이 (x, y)에 오게, rot(도)·scale 적용 */
export function drawPart(ctx, name, x, y, {rot = 0, scale = 1, alpha = 1} = {}) {
  const p = parts[name]; if (!p) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(rot * Math.PI / 180); ctx.scale(scale, scale);
  ctx.drawImage(p.img, -p.ax, -p.ay, p.w, p.h); ctx.restore();
}
