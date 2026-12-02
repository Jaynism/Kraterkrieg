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
    setup = '''() => { const u = G.cur, g0 = Math.round(u.y + UR); u.x = Math.max(300, Math.min(W - 800, u.x));
      for (let x = Math.round(u.x - 250); x < u.x + 600; x++) for (let y = g0 - 400; y < g0 + 80; y++) mask[y * W + x] = y >= g0 ? 1 : 0;
      tctx.clearRect(u.x - 250, g0 - 400, 850, 400); tctx.fillStyle = '#5b3a1e'; tctx.fillRect(u.x - 250, g0, 850, 80);
      u.y = g0 - UR - 1; u.facing = 1; u.aim = 0; G.turnTime = 99; window.__u = u; window.__g0 = g0;
      const v = units.find(o => o.team !== u.team && o.alive); v.x = u.x + 180; v.y = g0 - UR - 1; v.onGround = true; v.vx = v.vy = 0; v.hp = 200; window.__v = v;
      units.filter(o => o !== u && o !== v).forEach((o, i) => { o.x = 60 + i * 6; }); }'''
    pg.evaluate(setup)
    # 1) Tommygun
    pg.evaluate("() => { curTeam().ammo[WI.tommygun] = 3; selectWeapon(WI.tommygun); window.__hp = __v.hp; window.__vx0 = __v.x; }")
    pg.keyboard.press('Space'); pg.wait_for_timeout(600); pg.screenshot(path='out/w_tommy.png')
    pg.wait_for_timeout(1500)
    print('Tommygun: Schaden', pg.evaluate("__hp - __v.hp"), '| Rückstoß', pg.evaluate("Math.round(__v.x - __vx0)"), '| Munition', pg.evaluate("curTeam().ammo[WI.tommygun]"), '| Phase', pg.evaluate("[G.phase, G.retreat.toFixed(1)]"))
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire", timeout=30000)
    pg.evaluate(setup)
    # 2) Torpedo: nach oben schräg -> fliegt gerade
    pg.evaluate("() => { curTeam().ammo[WI.torpedo] = 3; selectWeapon(WI.torpedo); __u.aim = 0.25; window.__path = []; wind = 1; setInterval(() => { const p = projs.find(p => p.type === 'torpedo'); if (p) __path.push([Math.round(p.x - __u.x), Math.round(__u.y - p.y)]); }, 50); }")
    pg.keyboard.press('Space'); pg.wait_for_timeout(250); pg.screenshot(path='out/w_torpedo.png'); pg.wait_for_timeout(1200)
    path = pg.evaluate("__path")
    print('Torpedo-Bahn (dx, Höhe):', path[::3][:8], '| Steigung konstant:', len(set(round(h / max(1, d), 2) for d, h in path if d > 20)) <= 3)
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire", timeout=30000)
    pg.evaluate(setup)
    # Torpedo unter Wasser
    pg.evaluate("() => { const u = __u; for (let x = 0; x < W; x++) for (let y = waterY; y < H; y++) mask[y * W + x] = 0; projs.push({type: 'torpedo', x: 40, y: waterY + 30, vx: 470, vy: 0, contact: true, nograv: true, sub: true, r: 46, dmg: 48, owner: u, age: 0, rest: false}); }")
    pg.wait_for_timeout(900); print('Torpedo unter Wasser noch unterwegs:', pg.evaluate("projs.some(p => p.type === 'torpedo' && p.y > waterY)"))
    pg.wait_for_timeout(5000)
    # 3) Bohrmine
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire", timeout=30000)
    pg.evaluate(setup)
    pg.evaluate("() => { curTeam().ammo[WI.drillmine] = 3; selectWeapon(WI.drillmine); }")
    pg.keyboard.press('Space'); pg.wait_for_timeout(500)
    print('Bohrmine gelegt:', pg.evaluate("G.dmine && [G.dmine.mode, G.dmine.dfuse.toFixed(1)]"))
    pg.keyboard.down('ArrowLeft'); pg.wait_for_timeout(1500); pg.keyboard.up('ArrowLeft')
    pg.evaluate("() => { const m = G.dmine; cam.manual = 9; cam.x = m.x - viewW() / 2; cam.y = m.y - viewH() * 0.6; }"); pg.wait_for_timeout(100); pg.screenshot(path='out/w_dmine_drop.png')
    pg.wait_for_timeout(4200)
    print('nach 5 s:', pg.evaluate("G.dmine && G.dmine.mode"))
    pg.wait_for_timeout(1800); pg.screenshot(path='out/w_dmine_buried.png')
    print('vergraben:', pg.evaluate("G.dmine && [G.dmine.mode, Math.round(G.dmine.dep)]"), 'Zug läuft', pg.evaluate("G.phase"))
    pg.keyboard.press('Space'); pg.wait_for_timeout(200)
    print('nach Leertaste: Mine weg', pg.evaluate("!G.dmine && !projs.some(p => p.type === 'drillmine')"), '| Rückzug', pg.evaluate("G.retreat.toFixed(1)"))
    pg.screenshot(path='out/w_dmine_boom.png')
    # Zugende ohne Zünden
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire", timeout=30000)
    pg.evaluate("() => { curTeam().ammo[WI.drillmine] = 3; selectWeapon(WI.drillmine); G.turnTime = 2; }")
    pg.keyboard.press('Space'); pg.wait_for_timeout(3500)
    print('Zugende: Mine automatisch gezündet', pg.evaluate("!G.dmine && !projs.some(p => p.type === 'drillmine')"), pg.evaluate("[G.phase, G.turnNo]"))
    print(errs); b.close()
