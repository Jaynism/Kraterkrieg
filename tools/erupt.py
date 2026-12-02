import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; $('optTheme').value = 'wiese'; $('optWeather').value = 'klar'; $('optMood').value = 'tag'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { G.turnTime = 99; dbgSd('eruption'); }")
    for k, t in enumerate([700, 600, 900]):
        pg.wait_for_timeout(t); pg.screenshot(path=f'out/erupt_intro{k}.png')
    pg.wait_for_function("!sdIntroOn()", timeout=10000)
    pg.evaluate("() => { G.turnTime = 99; waterY -= 40; }")
    pg.wait_for_timeout(3000)
    pg.evaluate("() => { const v = G.cur; window.__hp0 = units.map(u => u.hp); for (let i = 0; i < 3; i++) projs.push({type: 'lavarock', x: v.x + (i - 1) * 8, y: v.y - 400 - i * 60, vx: 0, vy: 150, contact: true, r: LAVAROCK.r, dmg: LAVAROCK.dmg, owner: null, age: 1, rest: false, spin: 0, sz: 8}); cam.manual = 5; cam.x = v.x - viewW() / 2; cam.y = v.y - viewH() * 0.6; }")
    pg.wait_for_timeout(1700); pg.screenshot(path='out/erupt_rocks.png')
    pg.wait_for_timeout(1500)
    print('Schaden durch 3 Brocken auf eine Figur:', pg.evaluate("__hp0[units.indexOf(G.cur)] - G.cur.hp"), 'alive', pg.evaluate("G.cur.alive"))
    pg.evaluate("() => { cam.manual = 0; }")
    pg.wait_for_timeout(8000); pg.screenshot(path='out/erupt_game.png')
    print('Brocken gespawnt (sdRockT):', pg.evaluate("G.sdRockT.toFixed(1)"), 'lavaWaterK', pg.evaluate("lavaWaterK.toFixed(2)"))
    print(errs); b.close()
