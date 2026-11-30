import sys, json
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for game in range(2):
        pg = b.new_page(viewport={'width': 1100, 'height': 700})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.select_option('#optMode', 'tdm'); pg.wait_for_timeout(200)
        pg.evaluate("() => { for (let i = 0; i < 4; i++) { document.getElementById('tt' + i).value = 'cpu'; document.getElementById('ta' + i).value = i < 2 ? '0' : '1'; } document.getElementById('optReplay').value = 'off'; document.getElementById('optUnits').value = '3'; }")
        if game == 0: pg.screenshot(path='out/tdm_menu.png')
        pg.click('#startBtn'); pg.wait_for_timeout(1500)
        order = pg.evaluate("teams.map(t => t.name + ':' + ALLY_NAMES[allyOfTeam(t.idx)])")
        if game == 0:
            pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(1200); pg.screenshot(path='out/tdm_game.png')
        r = pg.evaluate("""() => new Promise(done => { let n = 0; const tick = () => { for (let i = 0; i < 300; i++) { if (state === 'replay' && REPLAY) endReplay(); if (state !== 'play') break; update(1/60, EMPTY_INP()); }
            if (state === 'over' || ++n > 500) { const st = {}; for (const u of units) { const s = stOf(u); st.f = (st.f || 0) + (s.friendly || 0); st.d = (st.d || 0) + (s.dmg || 0); }
              return done({state, turn: G.turnNo, sides: aliveSides(), title: document.getElementById('msgTitle').textContent, friendly: Math.round(st.f), enemyDmg: Math.round(st.d)}); }
            setTimeout(tick, 0); }; tick(); })""")
        print(game, 'Reihenfolge', order, json.dumps(r, ensure_ascii=False), 'errors', errs)
        pg.close()
    b.close()
