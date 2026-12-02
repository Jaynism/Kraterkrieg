import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1300, 'height': 800})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('optReplay').value = 'off'; }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { G.turnTime = 99; }")
    r = pg.evaluate("() => { const q = WUI.rects.find(q => q[3] === WI.tommygun); return q ? [q[0] / DPR + q[2] / DPR / 2, q[1] / DPR + q[2] / DPR / 2] : null; }")
    pg.mouse.move(r[0], r[1]); pg.wait_for_timeout(200); pg.screenshot(path='out/tipnew.png')
    print(r, errs); b.close()
