import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { dbgSd('eruption'); G.sdRockT = 999; }"); pg.wait_for_timeout(5200)
    pg.evaluate("() => { G.turnTime = 99; const u = G.cur; u.x = W / 2; u.y = groundBelow(u.x, 0) - UR - 1; }"); pg.wait_for_timeout(1500)
    d = lambda: pg.evaluate("[Math.round(cam.x + viewW() / 2 - G.cur.x), G.phase, G.cur.name, Math.round(cam.x), G.lostControl]")
    print('Ausgangslage dx', d())
    pg.evaluate("() => projs.push({type: 'lavarock', x: 40, y: -80, vx: 0, vy: 50, r: 30, dmg: 20, contact: true, age: 0, rest: false})")
    xs = []
    for i in range(20): pg.wait_for_timeout(100); xs.append(d())
    print('Brocken weit weg: dx', xs[::2])
    pg.wait_for_timeout(3000)
    pg.evaluate("() => projs.push({type: 'lavarock', x: G.cur.x + viewW() * 0.4, y: cam.y + 30, vx: 0, vy: 60, r: 30, dmg: 20, contact: true, age: 0, rest: false})")
    xs = []
    for i in range(25): pg.wait_for_timeout(100); xs.append(d())
    print('Brocken im Bild: dx', xs[::2])
    print(errs); b.close()
