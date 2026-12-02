import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 750})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; $('optCrates').value = '0'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate('''() => { G.turnTime = 99; curTeam().ammo[WI.megabomb] = 2; selectWeapon(WI.megabomb);
      let x = G.cur.x + G.cur.facing * 420, gy = 0; for (let k = 0; k < 40; k++) { gy = groundBelow(x | 0, 0); if (gy < waterY - 60) break; x += 60; }
      G.tgt = {x, y: gy}; window.__x = x; window.__gy = gy; fireTarget(); }''')
    pg.wait_for_function("parts.some(p => p.mush)", timeout=8000)
    for k, st in enumerate([0.3, 1.2, 1.4]):
        pg.evaluate(f"() => {{ state = 'pause'; hideOverlay(); zoom = 1.4; cam.manual = 999; cam.x = __x - viewW() / 2; cam.y = __gy - viewH() * 0.72; stepParts(parts, {st}); }}")
        pg.wait_for_timeout(120); pg.screenshot(path=f'out/mg{k}.png')
    m = pg.evaluate("(() => { const p = parts.find(p => p.mush); return [Math.round(p.y), groundBelow(p.x, p.y - 5)]; })()")
    print('Pilzfuß y', m[0], 'Boden darunter y', m[1], errs); b.close()
