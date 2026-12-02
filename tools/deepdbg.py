import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optCrates').value = '0'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { G.turnTime = 99; dbgSd('deep'); G.sdIntroT = SD_INTRO; G.deepT = 999; }")
    for trial in range(4):
        pg.wait_for_timeout(500)
        r = pg.evaluate('''() => new Promise(res => { G.turnTime = 99; const v = units.filter(u => u.alive)[0]; const hp = v.hp; spawnDeep(v); const f = foes.find(f => f.kind === 'deep'); let log = null;
          const iv = setInterval(() => { if (f.t >= DEEP_BITE - 0.05 && !log) log = {fx: f.x | 0, fy: f.y | 0, vx: v.x | 0, vy: v.y | 0, a: f.a, onG: v.onGround}; if (f.done) { clearInterval(iv); res({...log, dmg: hp - v.hp}); } }, 16); })''')
        print(r)
    print(errs); b.close()
