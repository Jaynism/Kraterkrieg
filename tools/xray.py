import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 900, 'height': 600})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'human'; document.getElementById('optReplay').value = 'off'; document.getElementById('optCrates').value = '0'; document.getElementById('optUnlock').value = 'all'; }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    # 1) Taser: Gegner direkt vor die Figur stellen
    r = pg.evaluate('''() => { G.turnTime = 99; const u = G.cur, v = units.find(o => o.team !== u.team && o.alive);
      v.x = u.x + u.facing * 26; v.y = u.y; v.vx = v.vy = 0; window.__v = v; u.aim = 0;
      for (let x = Math.min(u.x, v.x) - 2; x < Math.max(u.x, v.x) + 2; x++) for (let y = u.y - 12; y < u.y + 6; y++) mask[(y | 0) * W + (x | 0)] = 0;
      taser(u); return v.xrayT; }''')
    print('Taser xrayT', r)
    pg.evaluate("() => { state = 'pause'; hideOverlay(); zoom = 5; cam.manual = 999; cam.x = __v.x - 90; cam.y = __v.y - 60; }")
    for k in range(4):
        pg.wait_for_timeout(45); pg.screenshot(path=f'out/xray{k}.png', clip={'x': 300, 'y': 160, 'width': 300, 'height': 300})
    # 2) Megabombe & Blitz setzen xrayT
    print(pg.evaluate('''() => { state = 'play'; const u = units.filter(o => o.alive)[3]; u.xrayT = 0;
      resolveProj({type: 'megabomb', x: u.x, y: u.y - 30, r: 110, dmg: 0}, 'explode'); const a = u.xrayT;
      const v = units.filter(o => o.alive && o.hp > 60)[5]; v.xrayT = 0; const f = {kind: 'bolt', x: v.x, y: v.y + 8, t: 99, hit: new Map()}; stepBolt(f, 0.016);
      return {mega: a, bolt: v.xrayT}; }'''))
    print(errs); b.close()
