import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    msgs = []; pg.on('console', lambda m: msgs.append(m.text[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => dbgSd('spider')"); pg.wait_for_timeout(5200)
    print(pg.evaluate("[G.sd, G.sdKind, sdIntroFade(), spiderMapTrees.length, typeof TT, TT && TT.width]"))
    pg.screenshot(path='out/tint.png')
    print(msgs[-4:]); b.close()
