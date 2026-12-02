import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    print(pg.evaluate("""() => { const u = G.cur, T = f => { const t0 = performance.now(); for (let i = 0; i < 5; i++) f(); return ((performance.now() - t0) / 5).toFixed(1); };
      const en = units.filter(v => v.alive && isFoe(v, u));
      return {plan: T(() => planShot(u)), fast: T(() => { AI_FAST = true; planShot(u); AI_FAST = false; }), homing: T(() => en.slice(0, 3).forEach(v => aiHomingPlan(u, v))), sheep: T(() => en.slice(0, 3).forEach(v => { aiSheepSim(u, v, 1); aiSheepSim(u, v, -1); }))}; }"""))
    b.close()
