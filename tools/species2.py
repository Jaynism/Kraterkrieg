import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 620})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('ts0').value = 'delfin'; document.getElementById('ts1').value = 'schnecke'; document.getElementById('tt0').value = 'human'; document.getElementById('tt1').value = 'human'; document.getElementById('tt2').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    pg.evaluate("""() => {
      state = 'pause';
      const poses = [['normal', u => {}], ['laufen', u => { u.walkingT = 0.1; u.anim = 0.3; }], ['zielen', u => { G.cur = u; G.phase = 'turn'; G.canFire = true; G.weapon = 0; u.aim = 0.5; }],
        ['froh', u => { u.happyT = 1; }], ['Angst', u => { u.fearT = 1; }], ['links', u => { u.facing = -1; }]];
      window.render = (now) => {
        ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#8fb8e0'; ctx.fillRect(0, 0, cv.width, cv.height);
        ctx.fillStyle = '#5b8f3a'; ctx.fillRect(0, cv.height / 2 - 40, cv.width, 6); ctx.fillRect(0, cv.height - 40, cv.width, 6);
        [0, 1].forEach(team => {
          const base = units.find(o => o.team === team);
          poses.forEach(([name, fn], i) => {
            const keep = {...base}; base.facing = 1; base.walkingT = 0; base.happyT = 0; base.fearT = 0; base.hurtT = 0; base.hopT = 0; base.landT = 0; base.onGround = true;
            const gc = G.cur, gp = G.phase; G.cur = null; fn(base);
            const x = 100 + i * 180, y = team ? cv.height - 85 : cv.height / 2 - 85;
            ctx.setTransform(4.2, 0, 0, 4.2, x, y); base.x = 0; base.y = 0; base._noLabel = true; drawUnit(base, now); base._noLabel = false;
            ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = 'bold 14px system-ui'; ctx.fillStyle = '#000'; ctx.textAlign = 'center'; ctx.fillText(name, x, y + 75);
            Object.assign(base, keep); G.cur = gc; G.phase = gp;
          });
        });
      };
    }""")
    pg.wait_for_timeout(500); pg.screenshot(path='out/species_new.png')
    print('errors', errs); b.close()
