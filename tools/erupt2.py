import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; $('optReplay').value = 'off'; $('optMap').value = 'inseln'; $('optTheme').value = 'wiese'; $('optWeather').value = 'klar'; $('optMood').value = 'tag'; $('optSd').value = '5'; $('optSdFx').value = 'eruption'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=30000); pg.evaluate('() => { dbgSd("eruption"); }'); pg.wait_for_function('!sdIntroOn()', timeout=20000)
    pg.wait_for_timeout(4000)
    pg.evaluate("() => { state = 'pause'; hideOverlay(); waterY -= 100; zoom = 0.75; cam.manual = 99; cam.x = G.cur.x - viewW() / 2; cam.y = waterY - viewH() * 0.7; }"); pg.wait_for_timeout(400)
    pg.screenshot(path='out/erupt_lava.png')
    pg.evaluate("() => { state = 'play'; cam.manual = 0; }")
    print(pg.evaluate("({state, turn: G.turnNo, alive: units.filter(u => u.alive).length, sdKind: G.sdKind, water: waterY | 0})"), errs)
    b.close()
