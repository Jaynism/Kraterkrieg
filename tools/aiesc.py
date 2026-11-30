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
    for trial, tools in enumerate([('borer',), ('drill',), ('borer',), ('borer', 'drill'), ('drill',)]):
        r = pg.evaluate("""(tools) => new Promise(done => {
          state = 'pause'; if (G.phase === 'drop') skipDrop();
          const t = curTeam(), u = G.cur; G.round = 2;
          t.ammo[WI.switch] = 0; t.ammo[WI.borer] = tools.includes('borer') ? 2 : 0; t.ammo[WI.drill] = tools.includes('drill') ? 2 : 0; t.ammo[WI.teleport] = 0;
          // Figur tief einbuddeln; für den Hammer liegt darunter ein Hohlraum
          for (let tries = 0; tries < 40; tries++) {
            const x = 400 + Math.random() * (W - 800), gy = groundBelow(x, 100);
            if (gy > waterY - 260) continue;
            u.x = x; u.y = gy + 95; u.vx = u.vy = 0; u.onGround = false;
            if (!solid(x, u.y - 20) || !solid(x, u.y + 30)) continue;
            for (let k = 0; k < 3; k++) carve(u.x, u.y - 4, 15);
            if (tools.length === 1 && tools[0] === 'drill') {   // offene Höhle darunter, seitlich mit der Oberfläche verbunden
              for (let k = -60; k <= 200; k += 10) carve(u.x + k, u.y + 75, 24);
              for (let yy = u.y + 75; yy > groundBelow(u.x + 200, 0) - 30; yy -= 10) carve(u.x + 200, yy, 20);
            }
            for (let k = 0; k < 60; k++) physUnit(u, 1/60);
            if (aiPocket(u)) break;
          }
          G.ai = {phase: 'think', t: 0.3, plan: null, replanned: false, lastX: 0, stuckT: 0, crateChecked: true, swChecked: true};
          G.moved = false; G.fired = false; G.canFire = true; G.turnTime = 40; G.phase = 'turn'; G.weapon = 0;
          const pk0 = !!aiPocket(u); window.__why = [];
          state = 'play'; const t0 = performance.now();
          const iv = setInterval(() => {
            if (G.ai && G.ai.why && !__why.includes(G.ai.why)) __why.push(G.ai.why + (G.ai.plan && G.ai.plan.weapon >= 0 ? ':' + WEAPONS[G.ai.plan.weapon].id : ''));
            if (G.cur !== u || G.phase !== 'turn' || performance.now() - t0 > 9000) {
              clearInterval(iv);
              setTimeout(() => done({tools, eingeschlossen: pk0, why: __why, draussen: u.alive ? !aiPocket(u) : 'tot', lp: u.hp}), 1500);
            }
          }, 50);
        })""", list(tools))
        print(trial, r)
        pg.evaluate("() => { state = 'play'; G.phase = 'settle'; G.settleT = 1; }"); pg.wait_for_timeout(2500)
        pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(500)
    pg.screenshot(path='out/aiesc.png')
    print('errors', errs); b.close()
