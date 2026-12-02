import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); w = []; pg.on('console', lambda m: w.append(1) if 'Wächter' in m.text else None)
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; $('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => { settings.turn = 20; dbgSd('deep'); }")
    n = 0
    for i in range(90):
        pg.wait_for_timeout(1000); n += pg.evaluate("foes.filter(f => f.kind === 'deep' && f.t < 0.1).length")
    print(pg.evaluate("({state, turn: G.turnNo, alive: units.filter(u => u.alive).length, deepT: +G.deepT.toFixed(1)})"), 'Angriffe ~', n, 'Wächter', len(w), errs); b.close()
