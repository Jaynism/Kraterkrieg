import sys
from playwright.sync_api import sync_playwright
F = sys.argv[1]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 750})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + F); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; document.getElementById('optReplay').value = 'off'; document.getElementById('optCrates').value = '0'; document.getElementById('optUnlock').value = 'all'; document.getElementById('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    # flache Bühne
    pg.evaluate('''() => {
      const u = G.cur, g0 = Math.round(u.y + UR); window.__g0 = g0; u.x = Math.max(150, Math.min(W - 700, u.x));
      for (let x = Math.round(u.x - 120); x < u.x + 620; x++) for (let y = g0 - 400; y < g0 + 80; y++) mask[y * W + x] = y >= g0 ? 1 : 0;
      tctx.clearRect(u.x - 120, g0 - 400, 740, 400); tctx.fillStyle = '#5b3a1e'; tctx.fillRect(u.x - 120, g0, 740, 80);
      u.y = g0 - UR - 1; u.facing = 1; window.__u = u; G.turnTime = 99;
      const others = units.filter(v => v !== u); window.__o = others;
      others.forEach((v, i) => { v.x = i < 2 ? u.x + 70 + i * 30 : 60 + i * 5; v.y = g0 - UR - 1; v.onGround = true; v.vx = v.vy = 0; });
    }''')
    pg.wait_for_timeout(300)
    # 1) Seil
    print('Seil:', pg.evaluate('''() => { G.rope = {state: 'attached', anchors: [], L: 50}; const r = ['shotgun','sniper','firearrow','bazooka','grenade','dynamite','mine','molotov','cluster'].map(id => id + '=' + selectWeapon(WI[id])); G.rope = null; selectWeapon(0); return r.join(' '); }'''))
    # 2) Sprung in eine Figur
    r = pg.evaluate('''() => { const u = __u, v = __o[0]; v.x = u.x + 40; const x0 = v.x; u.vx = 320; u.vy = -60; u.onGround = false; u.y -= 2; u.knocked = false; G.moved = true; window.__x0 = x0; return x0; }''')
    pg.wait_for_timeout(1500)
    print('Sprung gegen Figur: andere bewegt um', pg.evaluate("Math.round(__o[0].x - __x0)"), 'knocked', pg.evaluate("__o[0].knocked"))
    # Gegenprobe: getroffene (knocked) Figur schubst weiterhin
    pg.evaluate('''() => { const u = __u, v = __o[0]; u.x = v.x - 50; u.y = v.y - 1; v.onGround = true; window.__x0 = v.x; u.vx = 600; u.vy = -40; u.onGround = false; u.y -= 2; u.knocked = true; u.slide = true; u.slideT = 0; }''')
    pg.wait_for_timeout(1500)
    print('Getroffene Figur rammt: andere bewegt um', pg.evaluate("Math.round(__o[0].x - __x0)"))
    pg.wait_for_function("__u.onGround", timeout=10000)
    # 3) Pivot: Salto-Screenshots
    pg.evaluate("() => { const u = __u; G.phase = 'turn'; G.cur = u; u.vy = -FLIP_V; u.vx = -u.facing * 45; u.onGround = false; u.y -= 1; u.flip = true; zoom = 3; cam.x = u.x - 200; cam.y = u.y - 120; cam.manual = 5; }")
    for k in range(4):
        pg.wait_for_timeout(110); pg.screenshot(path=f'out/flip{k}.png', clip={'x': 0, 'y': 0, 'width': 1200, 'height': 750})
    pg.wait_for_function("__u.onGround", timeout=10000)
    # 4) Bohrer 45°
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround", timeout=30000)
    print('Bohrer:', pg.evaluate("() => { window.__u = G.cur; const u = __u; G.canFire = true; G.fired = false; u.aim = 1.3; G.turnTime = 99; selectWeapon(WI.borer); return [G.phase, curTeam().cpu]; }"))
    pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(600); pg.keyboard.up('ArrowUp')
    print('  Winkel nach ↑ halten:', pg.evaluate("Math.round(__u.aim * 180 / Math.PI)"), '°')
    pg.keyboard.down('ArrowDown'); pg.wait_for_timeout(1500); pg.keyboard.up('ArrowDown')
    print('  Winkel nach ↓ halten:', pg.evaluate("Math.round(__u.aim * 180 / Math.PI)"), '°')
    # 5) Lenkrakete
    pg.evaluate("() => { zoom = 1; cam.manual = 0; const u = __u; G.phase = 'turn'; G.cur = u; G.canFire = true; G.fired = false; curTeam().ammo[WI.homing] = 3; selectWeapon(WI.homing); u.facing = 1; }")
    tgt = pg.evaluate("() => { const v = __o[1]; v.x = __u.x + 420; v.y = __g0 - UR - 1; v.hp = 150; G.tgt = {x: v.x, y: v.y}; return [Math.round(v.x), Math.round(v.y)]; }")
    print('Lenkrakete: Zielmodus', pg.evaluate("isTargeting()"))
    pg.keyboard.press('Space'); pg.wait_for_timeout(100)
    print('  nach Leertaste: homeTgt', pg.evaluate("G.homeTgt"), 'Zielmodus', pg.evaluate("isTargeting()"), 'Projektile', pg.evaluate("projs.length"), 'Munition', pg.evaluate("curTeam().ammo[WI.homing]"))
    pg.evaluate("() => { __u.aim = 1.3; __u.facing = -1; }")   # absichtlich falsche Richtung: steil nach links oben
    pg.screenshot(path='out/homing_aim.png')
    pg.keyboard.down('Space'); pg.wait_for_timeout(500); pg.keyboard.up('Space')
    pg.wait_for_timeout(50)
    print('  abgefeuert:', pg.evaluate("projs.filter(p => p.type === 'homing').map(p => ({vx: Math.round(p.vx), vy: Math.round(p.vy), home: p.home}))"), 'Munition', pg.evaluate("curTeam().ammo[WI.homing]"))
    path = []
    for k in range(40):
        pg.wait_for_timeout(100)
        s = pg.evaluate("(() => { const p = projs.find(p => p.type === 'homing'); return p ? [Math.round(p.x), Math.round(p.y), !!p.locked] : null; })()")
        if k in (3, 9): pg.screenshot(path=f'out/homing_fly{k}.png')
        if s is None: break
        path.append(s)
    print('  Flugbahn (x,y,gelenkt):', path[::3])
    print('  Ziel-LP danach:', pg.evaluate("__o[1].hp"), 'Ziel', tgt)
    # Mausklick wählt ebenfalls das Ziel
    pg.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround", timeout=30000)
    pg.evaluate("() => { G.canFire = true; G.fired = false; curTeam().ammo[WI.homing] = 3; selectWeapon(WI.homing); }")
    pg.mouse.move(700, 300); pg.mouse.down(); pg.mouse.up(); pg.wait_for_timeout(100)
    print('  Mausklick → homeTgt', pg.evaluate("G.homeTgt"), 'Zielmodus', pg.evaluate("isTargeting()"))
    pg.evaluate("() => selectWeapon(WI.homing)")
    print('  Waffe neu gewählt → homeTgt', pg.evaluate("G.homeTgt"))
    pg.evaluate("() => selectWeapon(0)")
    print('Fehler:', errs)
    b.close()
