import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 750})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    logs = []; pg.on('console', lambda m: logs.append(m.text))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; document.getElementById('optReplay').value = 'off'; document.getElementById('optUnlock').value = 'all'; document.getElementById('optTurn').value = '30'; makePreview(); }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => { for (const t of teams) { t.ammo[WI.homing] = 99; t.ammo[WI.borer] = 9; } window.__fires = []; const of = fire; }")
    pg.evaluate("() => { const o = makeProj; window.__hm = 0; window.__locks = 0; }")
    pg.evaluate("""() => { setInterval(() => { for (const p of projs) if (p.type === 'homing' && !p.__seen) { p.__seen = 1; __hm++; } for (const p of projs) if (p.type === 'homing' && p.locked && !p.__l) { p.__l = 1; __locks++; } }, 50); }""")
    for i in range(36):
        pg.wait_for_timeout(5000)
        if pg.evaluate("state") != 'play': break
    print(pg.evaluate("({state, turn: G.turnNo, round: G.round, alive: units.filter(u=>u.alive).length, homingShots: __hm, locked: __locks})"))
    print('KLOG homing:', pg.evaluate("KLOG.buf.filter(l => l.includes('homing')).length"), 'Wächter:', [l for l in logs if 'Wächter' in l][:5])
    print('errors', errs)
    b.close()
