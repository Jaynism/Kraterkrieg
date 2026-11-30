import sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('ts0').value = 'delfin'; document.getElementById('ts1').value = 'schnecke'; document.getElementById('tt2').value = 'off'; document.getElementById('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); DBG.freeze = true; }"); pg.wait_for_timeout(1200)
    pg.screenshot(path='out/species_ingame.png')
    # Tentakel neben einer fremden Figur – die Kamera darf beim aktiven Spieler bleiben
    r = pg.evaluate("""() => { G.sd = true; G.sdKind = 'blood'; G.sdIntroT = SD_INTRO; const v = units.find(o => o.alive && o !== G.cur && Math.abs(o.x - G.cur.x) > 900) || units.find(o => o.alive && o !== G.cur);
      const gy = groundBelow(v.x + 40, v.y - 30); foes.push({kind: 'sdtent', x: v.x + 40, y: gy, t: 0, dir: -1, a: 0, life: SDT_END, hit: new Map()}); window.__f = foes[foes.length - 1];
      return {cam0: Math.round(cam.x), cur: Math.round(G.cur.x), tent: Math.round(v.x + 40)}; }""")
    print('vorher', r)
    shots = []; angs = []
    for i in range(14):
        pg.wait_for_timeout(260)
        angs.append(round(pg.evaluate("__f.a"), 2))
        if i == 3: print('Kamera während Tentakel', round(pg.evaluate("cam.x")), '(aktive Figur bei', round(pg.evaluate("G.cur.x")), ')')
    print('Winkelverlauf', angs)
    # Filmstreifen nah am Tentakel
    pg.evaluate("() => { foes.length = 0; const v = units.find(o => o.alive && o !== G.cur); const gy = groundBelow(v.x + 40, v.y - 30); foes.push({kind: 'sdtent', x: v.x + 40, y: gy, t: 0, dir: -1, a: 0, life: SDT_END, hit: new Map()}); window.__f = foes[foes.length - 1]; cam.manual = 99; cam.x = v.x + 40 - viewW() / 2; cam.y = gy - viewH() * 0.6; }")
    for i in range(8):
        pg.wait_for_timeout(330); pg.evaluate("() => { cam.manual = 99; }")
        f = f'out/tf_{i}.png'; pg.screenshot(path=f, clip={'x': 300, 'y': 120, 'width': 500, 'height': 400}); shots.append(Image.open(f).resize((250, 200)))
    sheet = Image.new('RGB', (250 * 8, 200)); [sheet.paste(im, (250 * i, 0)) for i, im in enumerate(shots)]; sheet.save('out/tentakel_peitschen.png')
    print('errors', errs); b.close()
