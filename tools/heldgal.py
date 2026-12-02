import sys
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
IDS = ['bazooka','homing','grenade','cluster','shotgun','bat','dynamite','sheep','rope','mine','mortar','molotov','drill','quake','flamer','boomerang','chute','borer','sniper','taser','firearrow','switch','tommygun','drillmine','torpedo']
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 900, 'height': 700}, device_scale_factor=3)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optWeather').value = 'klar'; $('optMood').value = 'tag'; $('optUnlock').value = 'all'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    tiles = []
    for wid in IDS:
        pg.evaluate(f"() => {{ G.weapon = WI['{wid}']; G.turnTime = 99; const u = G.cur; u.facing = 1; u.aim = 0.15; ZOOM_USER = 6; zoom = 6; cam.manual = 999; cam.x = u.x - viewW() / 2 + 8; cam.y = u.y - viewH() / 2; }}")
        pg.wait_for_timeout(150)
        sx, sy = pg.evaluate("[(G.cur.x - cam.x) * innerWidth / viewW(), (G.cur.y - cam.y) * innerWidth / viewW()]")
        if wid == 'bazooka': print(sx, sy, pg.evaluate("[cam.x, cam.y, zoom, G.cur.x, G.cur.y, viewW()]"))
        pg.screenshot(path='out/_h.png', clip={'x': sx - 40, 'y': sy - 45, 'width': 113, 'height': 87})
        im = Image.open('out/_h.png').convert('RGB'); ImageDraw.Draw(im).text((6, 6), wid, fill=(0, 0, 0)); tiles.append(im)
    W = 5; sheet = Image.new('RGB', (340 * W, 260 * ((len(tiles) + W - 1) // W)), 'white')
    for i, t in enumerate(tiles): sheet.paste(t, ((i % W) * 340, (i // W) * 260))
    sheet.save('out/heldgal.png'); print(errs); b.close()
