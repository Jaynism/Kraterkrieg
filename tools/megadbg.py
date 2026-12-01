import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 750})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; document.getElementById('optReplay').value = 'off'; document.getElementById('optCrates').value = '0'; document.getElementById('optUnlock').value = 'all'; document.getElementById('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    print(pg.evaluate('''() => { G.turnTime = 99; curTeam().ammo[WI.megabomb] = 2; selectWeapon(WI.megabomb);
      const u = G.cur, x = u.x + u.facing * 420; const gy = groundBelow(x | 0, 0); G.tgt = {x, y: gy}; window.__gy = gy; window.__x = x;
      window.__ev = []; const oe = explode; explode = (x, y, r, d) => { __ev.push(['boom', Math.round(x), Math.round(y), r, G.turnNo]); return oe(x, y, r, d); };
      fireTarget(); const p = projs.find(p => p.type === 'megabomb'); return [Math.round(x), gy, p && Math.round(p.y), G.turnNo, cam.y]; }'''))
    pg.wait_for_function("parts.some(p => p.mush)", timeout=8000); pg.wait_for_timeout(100)
    for k in range(8):
        pg.evaluate("() => { state = 'pause'; hideOverlay(); zoom = 1.5; cam.manual = 999; cam.x = __x - 400; cam.y = __gy - 380; }")
        pg.wait_for_timeout(80)
        print('cam', pg.evaluate("[Math.round(cam.x), Math.round(cam.y), zoom, DPR]"))
        pg.screenshot(path=f'out/mega{k}.png')
        pg.evaluate("() => { stepParts(parts, 0.8); }")
    print(pg.evaluate("[__ev, parts.filter(p => p.mush).map(p => [Math.round(p.x), Math.round(p.y), p.life.toFixed(1)]), G.turnNo]"))
    print(errs); b.close()
