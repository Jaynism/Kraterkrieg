import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.select_option('#optMode', 'missions'); pg.wait_for_timeout(200)
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    print(pg.evaluate("""() => { if (G.phase === 'drop') skipDrop(); DBG.freeze = true; G.bannerT = 0;
      const t = curTeam(), st = G.ms.t[t.idx], u = G.cur, before = t.ammo.slice();
      st.m = {type: 'reach', x: Math.round(u.x), y: Math.round(u.y), text: 'Test', pts: 15};
      update(1/60, EMPTY_INP());
      const diff = t.ammo.map((a, i) => a !== before[i] ? WEAPONS[i].id + ' ' + before[i] + '→' + a : null).filter(Boolean);
      return {pts: st.pts, reward: st.reward, ammo: diff, texte: texts.slice(-2).map(x => x.text)}; }"""))
    pg.wait_for_timeout(300); pg.screenshot(path='out/msreward.png')
    # Verteilung der Belohnungen
    print(pg.evaluate("() => { const c = {}; for (let i = 0; i < 2000; i++) { const id = missionRewardWeapon(); c[id] = (c[id] || 0) + 1; } return Object.entries(c).sort((a, b) => b[1] - a[1]).map(([k, v]) => k + ' ' + (v / 20).toFixed(1) + '%').join(', '); }"))
    print('errors', errs); b.close()
