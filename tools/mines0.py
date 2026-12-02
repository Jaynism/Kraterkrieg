import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    for lvl in ['0', '1', '2', '3']:
        pg = b.new_page(viewport={'width': 1280, 'height': 760}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.evaluate(f"() => {{ for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMines').value = '{lvl}'; makePreview(); }}")
        if lvl == '3': pg.evaluate("() => $('optMines').scrollIntoView({block: 'center'})"); pg.wait_for_timeout(200); pg.screenshot(path='out/lobby_mines.png')
        pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
        pg.wait_for_timeout(2500)
        print('Stufe', lvl, '| Minen', pg.evaluate("mines.length"), '| am Boden', pg.evaluate("mines.filter(m => m.onGround).length"), '| ausgelöst', pg.evaluate("mines.filter(m => m.trig >= 0).length"), '| Kartenbreite', pg.evaluate("W"), '| nächste Figur min.', pg.evaluate("Math.round(Math.min(...mines.map(m => Math.min(...units.map(u => Math.hypot(u.x - m.x, u.y - m.y))))))") if lvl != '0' else '')
        if lvl == '3': pg.screenshot(path='out/mines_game.png')
        pg.close()
    print(errs); b.close()
