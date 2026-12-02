import sys, json
from playwright.sync_api import sync_playwright
combos = json.loads(sys.argv[2]); soak = float(sys.argv[3]) if len(sys.argv) > 3 else 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for k, (t, th) in enumerate(combos):
        pg = b.new_page(viewport={'width': 1280, 'height': 760})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        logs = []; pg.on('console', lambda m: logs.append(m.text) if 'Wächter' in m.text else None)
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.evaluate(f"() => {{ for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; $('optMap').value = '{t}'; $('optTheme').value = '{th}'; $('optReplay').value = 'off'; $('optWeather').value = 'zufall'; makePreview(); }}")
        pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
        pg.wait_for_timeout(2500)
        pg.screenshot(path=f'out/game_{t}_{th}.png')
        if soak:
            pg.evaluate("() => { settings.turn = 12; }")
            pg.wait_for_timeout(soak * 1000)
        info = pg.evaluate("({state, turn: G.turnNo, alive: units.filter(u => u.alive).length, air: units.filter(u => u.alive && !u.onGround).length, weather: MAP.weather})")
        print(t, th, info, 'Fehler', errs, 'Wächter', len(logs))
        pg.close()
    b.close()
