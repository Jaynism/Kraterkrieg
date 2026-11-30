import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('tt0').value = 'cpu'; document.getElementById('tt1').value = 'cpu'; document.getElementById('tt2').value = 'off'; document.getElementById('optReplay').value = 'off'; document.getElementById('optMap').value = 'huegel'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    print('planShot ms', pg.evaluate("(() => { const t0 = performance.now(); for (let i = 0; i < 5; i++) planShot(G.cur); return ((performance.now() - t0) / 5).toFixed(1); })()"))
    res = []
    for trial in range(5):
        r = pg.evaluate("""() => new Promise(done => {
          state = 'pause';
          if (G.phase === 'drop') skipDrop();
          const t = curTeam(), u = G.cur, foe = units.find(v => v.alive && v.team !== u.team);
          t.ammo[WI.switch] = 2;
          // aktive Figur weit weg in einer Ecke einsperren, zweite Figur direkt neben einen Gegner stellen
          const mate = t.units.find(o => o !== u && o.alive);
          const fx = foe.x + (foe.x > W / 2 ? -60 : 60); mate.x = fx; mate.y = groundBelow(fx, foe.y - 60) - UR - 1; mate.onGround = false;
          const ux = foe.x > W / 2 ? 150 : W - 150; u.x = ux; u.y = groundBelow(ux, 200) + 120; u.onGround = false;
          for (let k = 0; k < 4; k++) carve(u.x, u.y - 4, 16);   // kleine Höhle tief im Boden
          G.ai = {phase: 'think', t: 0.2, plan: null, replanned: false, lastX: 0, stuckT: 0, crateChecked: true};
          G.moved = false; G.fired = false; G.canFire = true; G.turnTime = 40; G.phase = 'turn';
          state = 'play'; const start = u.name, t0 = performance.now(); let maxT = 0, last = performance.now();
          const iv = setInterval(() => { const n = performance.now(); maxT = Math.max(maxT, n - last); last = n;
            if (G.cur !== u || performance.now() - t0 > 4000) { clearInterval(iv); done({from: start, to: G.cur.name, mate: mate.name, left: t.ammo[WI.switch], aiWhy: G.ai.why, phase: G.ai.phase}); } }, 16);
        })""")
        res.append(r); pg.wait_for_timeout(2500)
        pg.evaluate("() => { state = 'play'; G.phase = 'settle'; G.settleT = 1; }"); pg.wait_for_timeout(2500)
    for r in res: print(r)
    print('KI-Log', pg.evaluate("KLOG.buf.filter(l => l.includes('[ki]')).slice(-6)"))
    print('errors', errs); b.close()
