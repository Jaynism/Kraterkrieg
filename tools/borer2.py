import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optUnlock').value = 'all'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    setup = """(aim) => { const u = G.cur, g0 = Math.round(u.y + UR); u.x = Math.max(300, Math.min(W - 400, u.x));
      for (let x = Math.round(u.x - 100); x < u.x + 250; x++) for (let y = g0 - 200; y < g0 + 60; y++) mask[y * W + x] = (y >= g0 || (x > u.x + 40 && x < u.x + 90 && y > g0 - 120)) ? 1 : 0;
      u.y = g0 - UR - 1; u.facing = 1; u.aim = aim; G.turnTime = 99; curTeam().ammo[WI.borer] = 5; G.weapon = WI.borer; window.__x0 = u.x; window.__y0 = u.y; }"""
    # 1) Bohren in die Luft (schräg nach oben, nichts davor)
    pg.evaluate(setup, 0.785)
    pg.evaluate("() => { G.cur.x -= 0; }"); pg.keyboard.press('Space'); pg.wait_for_timeout(1500)
    print('in die Luft: gebohrt?', pg.evaluate("G.fired"), '| Höhe gewonnen', pg.evaluate("Math.round(__y0 - G.cur.y)"), '| Munition', pg.evaluate("curTeam().ammo[WI.borer]"))
    # 2) an die Wand gehen und waagrecht bohren – bis zum Durchbruch, dann Stop
    pg.evaluate("() => { const u = G.cur; u.x = u.x + 0; }")
    pg.evaluate(setup, 0)
    pg.evaluate("() => { G.cur.x = __x0 + 28; }")
    pg.keyboard.press('Space'); pg.wait_for_timeout(300); print('an der Wand: bohrt', pg.evaluate("G.borerT > 0"))
    pg.wait_for_timeout(2500)
    print('nach Durchbruch: bohrt noch', pg.evaluate("G.borerT > 0"), '| x relativ', pg.evaluate("Math.round(G.cur.x - __x0)"), '(Wand 40–90)')
    print(errs); b.close()
