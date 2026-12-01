import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 900, 'height': 600})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('optReplay').value = 'off'; document.getElementById('optCrates').value = '0'; }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    shots = []
    for k, sp in enumerate([0, 0.8, 1.6, 2.4, 3.14, 4.2]):
        pg.evaluate(f"() => {{ const u = G.cur; window.__u = u; state = 'pause'; hideOverlay(); u.onGround = false; u.knocked = true; u.spin = {sp}; u.y = u.y; zoom = 5; cam.x = u.x - 900 / 2 / 5 * DPR; cam.y = u.y - 600 / 2 / 5 * DPR; cam.manual = 99; }}")
        pg.wait_for_timeout(150)
        pg.screenshot(path=f'out/piv{k}.png', clip={'x': 330, 'y': 180, 'width': 240, 'height': 240})
    print(errs)
    b.close()
