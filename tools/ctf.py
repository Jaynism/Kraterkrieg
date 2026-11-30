import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for game, m in enumerate(['ctf_burgen', 'ctf_inseln', 'ctf_hoehle']):
        pg = b.new_page(viewport={'width': 1100, 'height': 700})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.select_option('#optMode', 'ctf'); pg.wait_for_timeout(200); pg.select_option('#optMap', m); pg.wait_for_timeout(300)
        pg.evaluate("() => { for (let i = 0; i < 4; i++) { document.getElementById('tt' + i).value = 'cpu'; document.getElementById('ta' + i).value = String(i % 2); } document.getElementById('optReplay').value = 'off'; document.getElementById('optUnits').value = '3'; document.getElementById('optSd').value = '10'; }")
        pg.click('#startBtn'); pg.wait_for_timeout(1500)
        pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(400)
        sides = pg.evaluate("units.map(u => (allyOfTeam(u.team) ? (u.x > W / 2) : (u.x < W / 2)))")
        if game == 0:
            pg.evaluate("() => { const f = G.ctf.flags[0]; cam.manual = 99; cam.x = f.hx - viewW() / 2; cam.y = f.hy - viewH() * 0.6; }"); pg.wait_for_timeout(600)
            pg.screenshot(path='out/ctf_base.png')
        r = pg.evaluate("""() => new Promise(done => { let n = 0; const ev = []; const seen = new Set();
          const tick = () => { for (let i = 0; i < 300; i++) { if (state === 'replay' && REPLAY) endReplay(); if (state !== 'play') break; update(1/60, EMPTY_INP());
              for (const t of texts) if (t.text.includes('🚩') && !seen.has(t)) { seen.add(t); ev.push(t.text.slice(0, 40)); } }
            if (state === 'over' || ++n > 900) return done({state, turn: G.turnNo, score: G.ctf.score, title: document.getElementById('msgTitle').textContent, reason: (document.querySelector('#msgText .hint') || {}).textContent, ev: ev.slice(0, 12), n: ev.length});
            setTimeout(tick, 0); }; tick(); })""")
        print(m, 'Start auf eigener Hälfte:', all(sides), json.dumps(r, ensure_ascii=False)[:700], 'errors', errs)
        pg.close()
    b.close()
