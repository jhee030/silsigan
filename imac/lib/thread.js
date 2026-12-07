// 실 그리기 규칙 (준희의 '실·시간 실 그래픽 생성기'·워드마크 실과 같은 수치)
// - 같은 굵기의 띠
// - 안쪽 빗금: 간격 0.463W, 진행 방향에서 41.86° 기울기, 두께 0.067W, 가운데에서 ±0.38W까지
// - 곡선으로 꺾이는 곳엔 빗금 없음
// - 끝은 세 갈래로 풀린 올
// pts: [[x, y], ...] 촘촘한 점 목록 (sample* 함수로 만들면 편함)

const HATCH = {pitch: .463, adv: .848, half: .38, w: .067};
const FRAY = [[-.3, 1.375, -.1], [.04, 1.875, .03], [.32, 1.125, .14]];   // [가로 위치(W배), 길이(W배), 벌어지는 각]

/** 실 한 가닥. opt: {w, color, cut(빗금 색 = 바탕색), hatch, fray: 'both'|'start'|'end'|false, cap} */
export function drawThread(ctx, pts, opt) {
  const {w, color, cut, hatch = true, fray = false, cap = 'round'} = opt;
  if (pts.length < 2) return;
  const band = new Path2D(); band.moveTo(...pts[0]); for (let i = 1; i < pts.length; i++) band.lineTo(...pts[i]);
  ctx.save();
  ctx.lineJoin = 'round'; ctx.lineCap = fray ? 'butt' : cap; ctx.strokeStyle = color; ctx.lineWidth = w; ctx.stroke(band);
  if (hatch) { ctx.lineCap = 'butt'; ctx.strokeStyle = cut; ctx.lineWidth = HATCH.w * w; ctx.stroke(hatchPath(pts, w)); }
  if (fray) {
    const fp = new Path2D();
    if (fray === 'both' || fray === 'start') frayAt(fp, pts[0], pts[1], w);
    if (fray === 'both' || fray === 'end') frayAt(fp, pts[pts.length - 1], pts[pts.length - 2], w);
    ctx.lineCap = 'round'; ctx.strokeStyle = color; ctx.lineWidth = .325 * w; ctx.stroke(fp);
  }
  ctx.restore();
}

/** 다른 실 위로 지나갈 때: 밑의 실과 닿는 곳에 바탕색 틈을 먼저 두르고 실을 그림 */
export function drawThreadOver(ctx, pts, opt) {
  const band = new Path2D(); band.moveTo(...pts[0]); for (let i = 1; i < pts.length; i++) band.lineTo(...pts[i]);
  ctx.save(); ctx.lineCap = 'butt'; ctx.lineJoin = 'round'; ctx.strokeStyle = opt.cut; ctx.lineWidth = opt.w * 1.6; ctx.stroke(band); ctx.restore();
  drawThread(ctx, pts, opt);
}

function hatchPath(pts, w) {
  // 길이를 따라 일정 간격으로 사선. 사선 양 끝의 진행 방향이 다르면(곡선) 건너뜀
  const seg = [0]; for (let i = 1; i < pts.length; i++) seg.push(seg[i - 1] + Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]));
  const L = seg[seg.length - 1], at = s => {
    let i = 1; while (i < seg.length - 1 && seg[i] < s) i++;
    const a = pts[i - 1], b = pts[i], t = (s - seg[i - 1]) / Math.max(1e-6, seg[i] - seg[i - 1]), l = Math.max(1e-6, seg[i] - seg[i - 1]);
    return {x: a[0] + (b[0] - a[0]) * t, y: a[1] + (b[1] - a[1]) * t, tx: (b[0] - a[0]) / l, ty: (b[1] - a[1]) / l};
  };
  const d = new Path2D(), dx = HATCH.pitch * w, adv = HATCH.adv * w, hh = HATCH.half * w;
  for (let s = dx / 2; s + adv <= L; s += dx) {
    const p = at(s), q = at(s + adv);
    if (Math.abs(p.tx - q.tx) > .04 || Math.abs(p.ty - q.ty) > .04) continue;   // 곡선 → 빗금 없음
    const nx = -p.ty, ny = p.tx;
    d.moveTo(p.x + nx * hh, p.y + ny * hh); d.lineTo(q.x - nx * hh, q.y - ny * hh);
  }
  return d;
}

function frayAt(path, end, prev, w) {
  const l = Math.hypot(end[0] - prev[0], end[1] - prev[1]) || 1, tx = (end[0] - prev[0]) / l, ty = (end[1] - prev[1]) / l, nx = -ty, ny = tx;
  for (const [o, len, a] of FRAY) {
    const x0 = end[0] + nx * o * w - tx * 2, y0 = end[1] + ny * o * w - ty * 2;
    const c = Math.cos(a), s = Math.sin(a), dx = tx * c - ty * s, dy = tx * s + ty * c;
    path.moveTo(x0, y0); path.lineTo(x0 + dx * len * w, y0 + dy * len * w);
  }
}

// ── 점 목록 만들기 ──
/** 직선 a→b */
export function sampleLine(a, b, step = 6) {
  const n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / step)), out = [];
  for (let i = 0; i <= n; i++) out.push([a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n]);
  return out;
}
/** 처진 실: a→b 사이가 sag만큼 아래로 (포물선) */
export function sampleSag(a, b, sag, step = 6) {
  return sampleLine(a, b, step).map(([x, y], i, arr) => { const t = i / (arr.length - 1); return [x, y + 4 * sag * t * (1 - t)]; });
}
/** 실 위 x 자리의 높이 (점 목록에서 찾기) */
export function yOn(pts, x) {
  for (let i = 1; i < pts.length; i++) if ((pts[i - 1][0] - x) * (pts[i][0] - x) <= 0) {
    const t = (x - pts[i - 1][0]) / ((pts[i][0] - pts[i - 1][0]) || 1); return pts[i - 1][1] + (pts[i][1] - pts[i - 1][1]) * t;
  }
  return null;
}
