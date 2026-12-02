import sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700}, device_scale_factor=2)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:300]) if 'Fehler' in m.text else None)
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { dbgSd('blood'); G.sdIntroT = SD_INTRO; G.sdRiderT = 999; G.sdSpikeT = 999; G.turnTime = 99; }")
    tiles = []
    for typ in range(4):
        pg.evaluate(f"() => {{ G.turnTime = 99; foes = foes.filter(f => f.kind !== 'rider'); window.__hp = units.map(u => u.hp); spawnRider({typ}); window.__f = foes.find(f => f.kind === 'rider'); }}")
        for tt in [0.9, 2.6]:
            pg.evaluate(f"() => {{ const f = __f; state = 'play'; while (f.t < {tt} && !f.done) stepFoes(1 / 60); state = 'pause'; hideOverlay(); cam.manual = 999; ZOOM_USER = 2.2; cam.x = f.x - viewW() / 2; cam.y = f.y - viewH() * 0.6; }}")
            pg.wait_for_timeout(150); pg.screenshot(path='out/_r.png')
            tiles.append(Image.open('out/_r.png').convert('RGB').crop((500, 250, 1700, 1100)).resize((480, 340)))
        pg.evaluate("() => { state = 'play'; }")
        pg.wait_for_timeout(7000)
        print(['Krieg', 'Hunger', 'Pest', 'Tod'][typ], '| Treffer', pg.evaluate("__f.hit.size"), '| Schaden', pg.evaluate("units.reduce((a, u, i) => a + Math.max(0, __hp[i] - Math.max(0, u.hp)), 0)"), '| weg', pg.evaluate("!foes.includes(__f)"), '| Flammen', pg.evaluate("projs.filter(p => p.env).length"))
        pg.evaluate("() => { units.forEach(u => { if (u.alive) u.hp = 150; }); }")
    sh = Image.new('RGB', (480 * 4, 340 * 2), 'white')
    for i, t in enumerate(tiles): sh.paste(t, ((i // 2) * 480, (i % 2) * 340))
    sh.save('out/rider.png'); print(errs[:4]); b.close()
