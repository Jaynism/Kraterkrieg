import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optCrates').value = '0'; $('optUnlock').value = 'all'; $('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    for case in ['cave', 'deep']:
        pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire", timeout=30000)
        pg.evaluate("""(cs) => { const u = G.cur, g0 = Math.min(Math.round(u.y + UR), waterY - 380); u.x = Math.max(300, Math.min(W - 600, u.x));
          for (let x = Math.round(u.x - 200); x < u.x + 300; x++) for (let y = g0 - 300; y < g0 + 340; y++) {
            const cave = cs === 'cave' && y > g0 + 150 && y < g0 + 210 && x > u.x - 80 && x < u.x + 160; mask[y * W + x] = y >= g0 && !cave ? 1 : 0; }
          tctx.clearRect(u.x - 200, g0 - 300, 500, 640); tctx.fillStyle = '#5b3a1e'; tctx.fillRect(u.x - 200, g0, 500, 340);
          if (cs === 'cave') tctx.clearRect(u.x - 80, g0 + 150, 240, 60);
          u.y = g0 - UR - 1; u.facing = 1; u.aim = 0; G.turnTime = 99; window.__u = u; window.__g0 = g0;
          const v = units.find(o => o.team !== u.team && o.alive); v.x = u.x + 40; v.y = g0 + 210 - UR - 1; v.onGround = true; v.vx = v.vy = 0; v.hp = 200; window.__v = v;
          units.filter(o => o !== u && o !== v).forEach((o, i) => { o.x = 60 + i * 6; });
          curTeam().ammo[WI.drillmine] = 3; G.weapon = WI.drillmine; }""", case)
        pg.keyboard.press('Space'); pg.wait_for_timeout(5000)
        pg.keyboard.down('ArrowLeft'); pg.wait_for_timeout(1200); pg.keyboard.up('ArrowLeft'); pg.wait_for_timeout(4000)
        st = pg.evaluate("G.dmine && [G.dmine.mode, Math.round(G.dmine.dep), Math.round(G.dmine.y - __g0)]")
        pg.evaluate("() => { const m = G.dmine; cam.manual = 9; cam.x = m.x - viewW() / 2; cam.y = m.y - viewH() * 0.6; }"); pg.wait_for_timeout(100); pg.screenshot(path=f'out/dm_{case}.png')
        hp = pg.evaluate("__v.hp"); pg.keyboard.press('Space'); pg.wait_for_timeout(600)
        print(case, 'Mine', st, '| Schaden am Gegner in der Höhle', hp - pg.evaluate("__v.hp"))
    print(errs); b.close()
