import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    for k in ['', 'storm', 'blood', 'blizzard', 'eruption', 'deep', 'spider']:
        pg = b.new_page(viewport={'width': 1100, 'height': 650}); pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(600)
        pg.click('#btnLocal'); pg.wait_for_timeout(200)
        pg.evaluate(f"() => {{ for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optSdMode').value = 'onehp'; $('optSdFx').value = '{k or 'aus'}'; makePreview(); }}")
        pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
        pg.evaluate(f"() => startSuddenDeath('{k or 'none'}')"); pg.wait_for_timeout(300)
        print(k or '(nur Wasser)', '| sdKind', pg.evaluate("G.sdKind || '-'"), '| LP', sorted(set(pg.evaluate("units.filter(u => u.alive).map(u => u.hp)"))))
        pg.close()
    print(errs); b.close()
