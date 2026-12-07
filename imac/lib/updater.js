// 자동 반영
// - 아이맥(GitHub Pages): 1분마다 파일들이 바뀌었는지 확인 → 바뀌었고 30초 넘게 아무도 안 만졌으면 새로고침.
//   인터넷이 끊기면 아무것도 안 함(지금 화면 유지). 12시간 넘게 켜져 있으면 쉬는 틈에 한 번 새로 열어 메모리 비움.
// - 로컬 미리보기(localhost): 저장하면 1초 안에 바로 새로고침.
// 버전 번호를 따로 올릴 필요 없음 — 파일의 서버 표시(ETag/수정 시각)로 알아챔.
import {CFG} from '../config.js';

const DEV = /^(localhost|127\.0\.0\.1|\[::1\])$/.test(location.hostname);
const WATCH = ['index.html', 'style.css', 'config.js', 'app.js', 'lib/stage.js', 'lib/thread.js', 'lib/parts.js', 'lib/updater.js'];
const T0 = Date.now();
let base = null, last = Date.now(), going = false;
['pointermove', 'pointerdown', 'keydown'].forEach(t => addEventListener(t, () => { last = Date.now(); }, {passive: true}));

async function stamp() {
  const tags = await Promise.all(WATCH.map(async f => {
    const r = await fetch(new URL('../' + f, import.meta.url) + '?t=' + Date.now(), {method: DEV ? 'GET' : 'HEAD', cache: 'no-store'});
    if (!r.ok) throw new Error(f);
    return r.headers.get('etag') || r.headers.get('last-modified') || (DEV ? String((await r.text()).length) : '');
  }));
  return tags.join('|');
}

function reloadWhenQuiet() {
  if (going) return; going = true;
  const quiet = () => DEV || (Date.now() - last > CFG.update.idleMs && !document.querySelector('.guide.on'));
  const w = () => { if (quiet()) location.reload(); else setTimeout(w, 5000); };
  w();
}

async function check() {
  try {
    const s = await stamp();
    if (base === null) base = s;
    else if (s !== base) reloadWhenQuiet();
    else if (!DEV && Date.now() - T0 > 12 * 3600e3) reloadWhenQuiet();
  } catch (e) { /* 인터넷 끊김 등 → 그대로 둠 */ }
}
check(); setInterval(check, DEV ? CFG.update.devPollMs : CFG.update.pollMs);

// 인터넷이 잠깐 끊겨도 다시 열리게 (마지막으로 받은 파일로)
if (!DEV && 'serviceWorker' in navigator) navigator.serviceWorker.register(new URL('../sw.js', import.meta.url), {scope: new URL('../', import.meta.url).pathname}).catch(() => {});
