import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1000, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; document.getElementById('optReplay').value = 'off'; document.getElementById('optCrates').value = '0'; document.getElementById('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate('''() => {
      const u = G.cur, g0 = Math.round(u.y + UR); window.__g0 = g0; u.x = Math.max(300, Math.min(W - 700, u.x));
      for (let x = Math.round(u.x - 250); x < u.x + 450; x++) for (let y = g0 - 400; y < g0 + 80; y++) mask[y * W + x] = y >= g0 ? 1 : 0;
      tctx.clearRect(u.x - 250, g0 - 400, 700, 400); tctx.fillStyle = '#5b3a1e'; tctx.fillRect(u.x - 250, g0, 700, 80);
      window.__u = u; G.turnTime = 99; u.facing = 1;
      units.filter(v => v !== u).forEach((v, i) => { v.x = i === 0 ? -1 : 60 + i * 5; v.y = g0 - UR - 1; v.onGround = true; v.vx = v.vy = 0; });
      window.__v = units.find(v => v !== u); window.__X = u.x; }''')
    for h, off, vx in [(40, 2, 0), (80, 3, 0), (150, 4, 0), (80, 0, 60), (40, 6, 100)]:
        pg.evaluate(f"() => {{ const u = __u, v = __v; v.x = __X + 100; v.y = __g0 - UR - 1; v.onGround = true; v.vx = v.vy = 0; u.x = v.x + {off}; u.y = v.y - {h}; u.vx = {vx}; u.vy = 0; u.onGround = false; u.knocked = false; G.cur = u; G.phase = 'turn'; window.__x0 = u.x; window.__vx0 = v.x; }}")
        pg.wait_for_timeout(300)
        pg.wait_for_function("__u.onGround && Math.abs(__u.vx) < 1", timeout=8000); pg.wait_for_timeout(200)
        print(f"Fallhöhe {h}, Versatz {off}, vx {vx}: Springer landet {pg.evaluate('Math.round(__u.x - __vx0)')} px neben der anderen (Abstand Mitte), andere bewegt {pg.evaluate('Math.round(__v.x - __vx0)')}")
    print(errs); b.close()
