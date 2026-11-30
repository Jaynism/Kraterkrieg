import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for game in range(2):
        pg = b.new_page(viewport={'width': 1100, 'height': 700})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.select_option('#optMode', 'missions'); pg.wait_for_timeout(200)
        pg.evaluate("() => { for (let i = 0; i < 3; i++) document.getElementById('tt' + i).value = 'cpu'; document.getElementById('optReplay').value = 'off'; document.getElementById('optUnits').value = '3'; }")
        pg.click('#startBtn'); pg.wait_for_timeout(1500)
        if game == 0:
            pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(1500); pg.screenshot(path='out/missions_game.png')
        r = pg.evaluate("""() => new Promise(done => { let n = 0; const types = {}, done2 = [];
          const tick = () => { for (let i = 0; i < 300; i++) { if (state === 'replay' && REPLAY) endReplay(); if (state !== 'play') break; update(1/60, EMPTY_INP());
              for (const k in G.ms.t) { const m = G.ms.t[k].m; if (m && !m._seen) { m._seen = 1; types[m.type] = (types[m.type] || 0) + 1; } } }
            if (state === 'over' || ++n > 900) return done({state, round: G.round, turn: G.turnNo, types, pts: Object.values(G.ms.t).map(s => [s.pts, s.done]), title: document.getElementById('msgTitle').textContent, reason: (document.querySelector('#msgText .hint') || {}).textContent});
            setTimeout(tick, 0); }; tick(); })""")
        print(game, json.dumps(r, ensure_ascii=False), 'errors', errs)
        if game == 0: pg.screenshot(path='out/missions_end.png')
        pg.close()
    b.close()
