import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('tt0').value = 'cpu'; document.getElementById('tt1').value = 'cpu'; document.getElementById('tt2').value = 'off'; document.getElementById('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    ok = 0; n = 0
    for trial in range(10):
        r = pg.evaluate("""() => new Promise(done => {
          state = 'pause'; if (G.phase === 'drop') skipDrop();
          const u = G.cur, foes = units.filter(v => v.alive && v.team !== u.team);
          let setup = null;
          for (let tries = 0; tries < 300 && !setup; tries++) {
            const v = foes[(Math.random() * foes.length) | 0], x = v.x + (Math.random() < 0.5 ? -1 : 1) * (150 + Math.random() * 450);
            if (x < 30 || x > W - 30) continue;
            const ss = surfacesAt(x | 0).filter(y => y < waterY - 40 && y > 40); if (!ss.length) continue;
            u.x = x; u.y = ss[0] - UR - 1; if (hitsUnit(u.x, u.y)) continue;
            const facing = v.x >= u.x ? 1 : -1, ang = Math.atan2(-(v.y - u.y), Math.abs(v.x - u.x));
            if (Math.abs(ang) < 1.5 && rayHit(u, facing, ang) === v) continue;   // hätte freie Linie
            const sp = aiShotgunSpot(u); if (!sp) continue;
            setup = {v, facing, ang, sp};
          }
          if (!setup) return done({skip: true});
          u.onGround = true; u.vx = u.vy = 0;
          const v = setup.v, hp0 = v.hp, hps = new Map(units.map(o => [o, o.alive ? o.hp : 0]));
          selectWeapon(WI.shotgun); G.fired = true; G.shots = 1; G.canFire = true; G.moved = true; G.turnTime = 30; G.phase = 'turn'; G.retreat = -1;
          G.ai = {phase: 'reaim', t: 0, reaimT: 5, plan: {weapon: WI.shotgun, facing: setup.facing, angle: setup.ang, power: 1, victim: v}, swChecked: true, crateChecked: true};
          const x0 = u.x; state = 'play'; const t0 = performance.now(); let walked = false;
          const iv = setInterval(() => {
            if (G.ai.phase === 'sgwalk') walked = true;
            if (G.shots <= 0 || G.cur !== u || performance.now() - t0 > 7000) {
              clearInterval(iv);
              setTimeout(() => done({walked, dx: Math.round(u.x - x0), plan: Math.round(setup.sp.x - x0), fired: G.shots <= 0, hit: units.some(o => o.team !== u.team && (o.alive ? o.hp : 0) < hps.get(o))}), 600);
            }
          }, 30);
        })""")
        print(trial, r)
        if not r.get('skip'): n += 1; ok += 1 if r['hit'] else 0
        pg.evaluate("() => { state = 'play'; G.phase = 'settle'; G.settleT = 1; }"); pg.wait_for_timeout(2500)
        pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(400)
    print('Treffer nach Stellungswechsel', ok, '/', n)
    print('errors', errs); b.close()
