import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.select_option('#optMode', 'ctf'); pg.wait_for_timeout(200); pg.select_option('#optMap', 'ctf_burgen'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('ta0').value = '0'; document.getElementById('ta1').value = '1'; document.getElementById('tt2').value = 'off'; document.getElementById('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    res = []
    for k in range(2):
        r = pg.evaluate("""() => { if (G.phase === 'drop') skipDrop(); DBG.freeze = true;
          const u = units.find(o => o.alive && allyOfTeam(o.team) === 0), ef = G.ctf.flags[1], home = G.ctf.flags[0];
          // Figur an die gegnerische Flagge stellen → aufheben
          u.x = ef.x; u.y = ef.y - UR; u.vx = u.vy = 0; u.onGround = false; for (let i = 0; i < 30; i++) update(1/60, EMPTY_INP());
          const picked = ef.st === 1 && units[ef.c] === u;
          // in Schritten zurück zur eigenen Basis tragen (kein Teleport-Sprung)
          for (let s = 0; s < 600 && ef.st === 1; s++) { u.x += Math.sign(home.hx - u.x) * Math.min(8, Math.abs(home.hx - u.x)); u.y = groundBelow(u.x, Math.min(u.y, home.hy) - 60) - UR - 1; u.vx = u.vy = 0; update(1/60, EMPTY_INP()); }
          return {picked, score: G.ctf.score.slice(), win: G.ctf.win, phase: G.phase}; }""")
        res.append(r)
        pg.evaluate("() => { DBG.freeze = false; }"); pg.wait_for_timeout(2500)
    print(json.dumps(res), 'state', pg.evaluate("state"), pg.evaluate("document.getElementById('msgTitle').textContent"), pg.evaluate("(document.querySelector('#msgText .hint')||{}).textContent"))
    print('errors', errs); b.close()
