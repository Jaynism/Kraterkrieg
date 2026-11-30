import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 800})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.screenshot(path='out/eight_menu_closed.png')
    pg.click('#moreTeams'); pg.wait_for_timeout(200)
    for i in range(8): pg.select_option(f'#tt{i}', 'cpu')
    pg.evaluate("() => { const sp = ['affe','katze','ente','igel','hoernchen','dino','ziege','adler']; for (let i = 0; i < 8; i++) { document.getElementById('ts' + i).value = sp[i]; document.getElementById('ts' + i).dispatchEvent(new Event('change')); } document.getElementById('optUnits').value = '3'; document.getElementById('optReplay').value = 'off'; }")
    pg.screenshot(path='out/eight_menu_open.png')
    pg.click('#startBtn'); pg.wait_for_timeout(2500)
    print('teams', pg.evaluate("teams.map(t => t.idx + ':' + t.species + ':' + t.units.length)"), 'units', pg.evaluate("units.length"))
    pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(1500)
    pg.screenshot(path='out/eight_game.png')
    # schneller Durchlauf
    r = pg.evaluate("""() => new Promise(done => { let n = 0; const tick = () => { for (let i = 0; i < 300; i++) { if (state === 'replay' && REPLAY) endReplay(); if (state !== 'play') break; update(1/60, EMPTY_INP()); }
        if (state === 'over' || ++n > 400) return done({state, turn: G.turnNo, alive: teams.filter(t => t.units.some(u => u.alive)).length}); setTimeout(tick, 0); }; tick(); })""")
    print('ergebnis', r, 'teams seen', pg.evaluate("[...new Set(KLOG.buf.filter(l => l.includes('[phase]') && l.includes('→ turn')).map(l => l))].length"))
    print('errors', errs); b.close()
