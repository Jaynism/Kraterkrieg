import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 900, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optWeather').value = 'klar'; $('optMood').value = 'tag'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    for k, (tt, lun) in enumerate([('DEEP_UP + 0.3', 'up'), ('DEEP_BITE - 0.05', 'bite'), ('DEEP_BITE + 0.5', 'closed')]):
        pg.evaluate(f'''() => {{ foes = foes.filter(f => f.kind !== 'deep'); G.sd = true; G.sdKind = 'deep'; G.sdIntroT = SD_INTRO; G.deepT = 999;
          const v = units.find(u => u.alive); const x = v.x + 80, y = deepGround(x, v.y + UR);
          foes.push({{kind: 'deep', x, y, t: {tt}, dir: 1, a: 1, life: DEEP_END, hit: new Map(), burst: true, bitten: true, target: null}});
          state = 'pause'; hideOverlay(); ZOOM_USER = 4; zoom = 4; cam.manual = 999; cam.x = x - viewW() / 2 + 10; cam.y = y - 150 - viewH() / 2 + 40; }}''')
        pg.wait_for_timeout(250)
        pg.screenshot(path=f'out/head{k}.png', clip={'x': 150, 'y': 60, 'width': 600, 'height': 560})
    print(errs); b.close()
