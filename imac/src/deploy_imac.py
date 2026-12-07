"""생성기로 만든 index.html에 자동 업데이트 코드를 넣어 imac/ 폴더에 둠. 사용: python3 deploy_imac.py <빌드된 index.html>"""
import sys, json, time, re
src = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/board/index.html'
build = time.strftime('%Y%m%d-%H%M%S')
html = open(src, encoding='utf-8').read()
updater = """<script>
// ── 아이맥 자동 업데이트 (GitHub Pages) ──
// 1분마다 version.json을 확인 → 새 버전이 있고, 새 파일이 실제로 받아지고, 30초 넘게 아무도 안 만졌으면(가이드도 닫혀 있으면) 새 버전으로 바꿈.
// 인터넷이 끊기면 아무것도 안 하고 지금 화면을 계속 띄움. 12시간 넘게 켜져 있으면 쉬는 틈에 한 번 새로 열어 메모리를 비움.
(() => {
  const ME = '__BUILD__', T0 = Date.now(); let last = Date.now(), going = false;
  ['pointermove', 'pointerdown', 'keydown'].forEach(t => addEventListener(t, () => { last = Date.now(); }, {passive: true}));
  const quiet = () => Date.now() - last > 30000 && !document.querySelector('#guide.on');
  function go(v) { if (going) return; going = true; const w = () => { if (quiet()) location.replace('./?v=' + encodeURIComponent(v)); else setTimeout(w, 5000); }; w(); }
  async function check() {
    try {
      const r = await fetch('version.json?t=' + Date.now(), {cache: 'no-store'}); if (!r.ok) return;
      const v = (await r.json()).build;
      if (v && v !== ME) {
        let tried = null; try { tried = JSON.parse(sessionStorage.getItem('imac-tried') || 'null'); } catch (e) {}
        if (tried && tried.v === v && Date.now() - tried.t < 600000) return;   // 방금 바꿨는데 아직 옛 파일이 오면(서버 반영 지연) 10분 기다렸다 다시
        const h = await fetch('./?v=' + encodeURIComponent(v), {cache: 'no-store'});
        if (h.ok) { try { sessionStorage.setItem('imac-tried', JSON.stringify({v, t: Date.now()})); } catch (e) {} go(v); }
      }
      else if (Date.now() - T0 > 12 * 3600e3) go(ME + '-r' + Date.now());
    } catch (e) {}
  }
  setTimeout(check, 15000); setInterval(check, 60000);
  if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) navigator.serviceWorker.register('sw.js', {scope: './'}).catch(() => {});   // 인터넷이 잠깐 끊겨도 다시 열리게
})();
</script>""".replace('__BUILD__', build)
i = html.rfind('</body>')
assert i > 0
html = html[:i] + updater + '\n' + html[i:]
open('/home/claude/silsigan/imac/index.html', 'w', encoding='utf-8').write(html)
json.dump({'build': build}, open('/home/claude/silsigan/imac/version.json', 'w'))
print('build', build, len(html))
