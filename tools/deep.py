import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; $('optTheme').value = 'wiese'; $('optWeather').value = 'klar'; $('optMood').value = 'tag'; $('optCrates').value = '0'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { G.turnTime = 99; dbgSd('deep'); G.deepT = 999; }")
    for k, t in enumerate([1200, 1300, 600]):
        pg.wait_for_timeout(t); pg.screenshot(path=f'out/deep_intro{k}.png')
    pg.wait_for_function("!sdIntroOn()", timeout=10000)
    pg.evaluate("() => { G.turnTime = 99; G.deepT = 999; const v = G.cur; window.__v = v; window.__hp = v.hp; spawnDeep(v); }")
    shots = [(1200, 'wave'), (1700, 'warn'), (500, 'bite'), (500, 'after')]
    for t, name in shots:
        pg.wait_for_timeout(t)
        pg.evaluate("() => { const f = foes.find(f => f.kind === 'deep'); const x = f ? f.x : __v.x, y = f ? f.y : __v.y; ZOOM_USER = 2.2; cam.manual = 9; cam.x = x - viewW() / 2; cam.y = y - viewH() * 0.62; }")
        pg.wait_for_timeout(40); pg.screenshot(path=f'out/deep_{name}.png')
    pg.wait_for_timeout(1500)
    print('Schaden am Opfer:', pg.evaluate("__hp - __v.hp"), '| Monster weg:', pg.evaluate("!foes.some(f => f.kind === 'deep')"))
    # Auswahl: laute Figur wird bevorzugt
    print('Zielwahl laut vs. still (1000 Ziehungen):', pg.evaluate("(() => { const a = units[0], b = units[1]; for (const u of units) u.noise = 0; a.noise = 8; b.noise = 0; let na = 0, nb = 0; for (let i = 0; i < 1000; i++) { const t = deepTarget(); if (t === a) na++; else if (t === b) nb++; } return [na, nb]; })()"))
    print(errs); b.close()
