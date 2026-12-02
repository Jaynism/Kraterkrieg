import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    fps = "() => new Promise(r => { GFX.low = false; GFX.mode = 'fancy'; let n = 0; const t0 = performance.now(); const f = () => { n++; if (performance.now() - t0 < 3000) requestAnimationFrame(f); else r((n / 3).toFixed(1)); }; requestAnimationFrame(f); })"
    print('normal fps', pg.evaluate(fps))
    for k in ['blood', 'eruption', 'spider']:
        pg.evaluate(f"() => {{ dbgSd('{k}'); G.sdIntroT = SD_INTRO; G.turnTime = 99; }}"); pg.wait_for_timeout(500)
        print(k, 'fps', pg.evaluate(fps))
    for fn in ['drawSdAmbient', 'drawSpiderForest', 'drawWebs', 'drawSpiderSky', 'drawCornerWeb']:
        pg.evaluate(f"() => {{ window.__o = {fn}; {fn} = () => {{}}; }}"); print('ohne', fn, pg.evaluate(fps)); pg.evaluate(f"() => {{ {fn} = window.__o; }}")
    b.close()
