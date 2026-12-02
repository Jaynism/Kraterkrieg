import sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => dbgSd('deep')"); pg.wait_for_timeout(200)
    ts = [0.6, 1.5, 2.0, 2.15, 2.35, 2.6, 2.75, 3.0, 3.4, 3.9, 4.3]
    tiles = []
    for t in ts:
        pg.evaluate(f"() => {{ G.sdIntroT = {t}; state = 'pause'; hideOverlay(); }}"); pg.wait_for_timeout(120)
        pg.screenshot(path='out/_di.png'); tiles.append(Image.open('out/_di.png').convert('RGB').resize((550, 325)))
    sh = Image.new('RGB', (550 * 3, 325 * 4), 'white')
    for i, t in enumerate(tiles): sh.paste(t, ((i % 3) * 550, (i // 3) * 325))
    sh.save('out/deepintro.png'); print(errs); b.close()
