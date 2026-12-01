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
    r = pg.evaluate('''() => { G.turnTime = 99; curTeam().ammo[WI.megabomb] = 2; selectWeapon(WI.megabomb);
      const u = G.cur, x = u.x + u.facing * 420; const gy = groundBelow(x | 0, 0); G.tgt = {x, y: gy}; window.__gy = gy; window.__x = x;
      window.__det = null; const o = resolveProj; window.resolveProj = null;
      setInterval(() => { const p = projs.find(p => p.type === 'megabomb'); if (p) window.__last = [p.x, p.y]; }, 10);
      fireTarget(); zoom = 1.6; return [Math.round(x), gy]; }''')
    print('Ziel', r)
    for k in range(40):
        pg.wait_for_timeout(100)
        pg.evaluate("() => { zoom = 1.6; cam.manual = 99; cam.x = __x - 1200 * DPR / zoom / 2; cam.y = __gy - 750 * DPR / zoom * 0.7; }")
        if pg.evaluate("parts.some(p => p.mush)"): break
    print('Zündhöhe über Boden:', pg.evaluate("Math.round(__gy - __last[1])"))
    for k, t in enumerate([150, 500, 900, 1300, 1500]):
        pg.wait_for_timeout(t); pg.evaluate("() => { zoom = 1.6; cam.manual = 99; cam.x = __x - 1200 * DPR / zoom / 2; cam.y = __gy - 750 * DPR / zoom * 0.7; }"); pg.wait_for_timeout(60); pg.screenshot(path=f'out/mega{k}.png')
    print('errors', errs); b.close()
