import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 900, 'height': 600})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('optReplay').value = 'off'; document.getElementById('optMap').value = 'huegel'; }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    r = pg.evaluate('''() => { state = 'pause';
      const u = G.cur, g0 = Math.round(u.y + UR), x0 = 300; u.x = x0 + 400; u.y = g0 - UR - 1;
      for (let x = 0; x < Math.min(W, 1500); x++) for (let y = 0; y < H; y++) mask[y * W + x] = y >= g0 ? 1 : 0;
      const res = []; let hit = 0, n = 0; for (const v of units) if (v !== u) v.alive = false;
      for (let k = 0; k < 200; k++) {
        const tx = u.x + (Math.random() - 0.5) * 900, ty = g0 - 1;   // Ziel am Boden
        G.homeTgt = {x: tx, y: ty};
        const p = makeProj(u, 'homing', tx > u.x ? 1 : -1, 0.2 + Math.random() * 1.3, 0.3 + Math.random() * 0.7);
        let md = 1e9, out = '', t = 0;
        for (; t < 9; t += 1 / 60) { const r = stepProj(p, 1 / 60, true); md = Math.min(md, Math.hypot(p.x - tx, p.y - ty)); if (r) { out = r; break; } }
        const d = Math.hypot(p.x - tx, p.y - ty); n++; if (!p.locked) { n--; } else if (d < 30) hit++;
        if (k < 8) res.push([Math.round(tx - u.x), Math.round(d), Math.round(t * 10) / 10, out]);
      }
      return {hitRate: hit / n, sample: res};
    }''')
    print(r, errs); b.close()
