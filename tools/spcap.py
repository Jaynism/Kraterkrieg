import sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { $('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { dbgSd('spider'); G.sdIntroT = SD_INTRO; G.turnTime = 99; }"); pg.wait_for_timeout(300)
    pg.evaluate("() => { const v = units.find(o => o.alive && o !== G.cur && !hellLast(o)); window.__v = v; const w = spawnWeb({x: Math.round(v.x), y: Math.round(v.y), r: 30, a: [30, 0, 21, -21, 0, -30, -21, -21, -30, 0, -21, 21, 0, 30, 21, 21]}); stickWeb(v, w); foes = foes.filter(f => f.kind !== 'spider'); spawnSpider(v); window.__y0 = v.y; }")
    tiles = []
    for tt in [0.5, 1.2, 1.7, 2.4, 3.1, 3.6, 4.2, 4.8]:
        pg.evaluate(f"() => {{ const f = foes.find(f => f.kind === 'spider'); if (!f) return; const d = {tt} - f.t; if (d > 0) stepFoes(d); state = 'pause'; hideOverlay(); cam.manual = 999; ZOOM_USER = 3; zoom = 3; cam.x = __v.x - viewW() / 2; cam.y = __y0 - viewH() * 0.62; }}")
        pg.wait_for_timeout(120)
        pg.screenshot(path='out/_c.png'); tiles.append(Image.open('out/_c.png').convert('RGB').crop((650, 200, 1550, 1250)).resize((360, 420)))
    sh = Image.new('RGB', (360 * 8, 420), 'white')
    for i, t in enumerate(tiles): sh.paste(t, (360 * i, 0))
    sh.save('out/spcap.png'); print(errs); b.close()
