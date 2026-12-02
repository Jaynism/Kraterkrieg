import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:300]) if 'Fehler' in m.text else None)
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optCrates').value = '0'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => dbgSd('spider')"); pg.wait_for_timeout(5200)
    print('Netze:', pg.evaluate("webs.length"), 'Max', pg.evaluate("webMax()"))
    pg.evaluate("() => { const w = webs[0]; cam.manual = 999; cam.x = w.x - viewW() / 2; cam.y = w.y - viewH() * 0.55; G.turnTime = 99; }"); pg.wait_for_timeout(200)
    pg.screenshot(path='out/sp_web.png')
    pg.evaluate("() => { cam.manual = 0; }")
    # walk into a web
    pg.evaluate("() => { G.turnTime = 99; const u = G.cur; u.facing = 1; window.__u = u; const x = u.x + 45, y = u.y; const a = []; for (let k = 0; k < 9; k++) { const an = k / 9 * Math.PI * 2; let d = 4; while (d < 60 && !solid(x + Math.cos(an) * d, y + Math.sin(an) * d)) d += 2; a.push(Math.round(Math.cos(an) * d), Math.round(Math.sin(an) * d)); } spawnWeb({x: Math.round(x), y: Math.round(y), r: 30, a}); window.SPIDER_OFF = 1; }")
    pg.evaluate("() => { window.__p = SPIDER_P; }")
    pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(1500); pg.keyboard.up('ArrowRight')
    print('steckt fest:', pg.evaluate("__u.webbed"), '| Spinne:', pg.evaluate("foes.some(f => f.kind === 'spider')"))
    x0 = pg.evaluate("__u.x"); pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(600); pg.keyboard.up('ArrowRight'); pg.keyboard.press('Enter'); pg.wait_for_timeout(500)
    print('bewegt sich trotzdem?', abs(pg.evaluate("__u.x") - x0) > 1)
    pg.evaluate("() => { cam.manual = 999; cam.x = __u.x - viewW() / 2; cam.y = __u.y - viewH() * 0.55; }"); pg.wait_for_timeout(150); pg.screenshot(path='out/sp_stuck.png')
    pg.evaluate("() => { cam.manual = 0; dbgEndTurn(); }")
    pg.wait_for_function("G.phase === 'turn' && G.cur !== __u", timeout=30000)
    print('nächster Zug: frei', not pg.evaluate("__u.webbed"))
    # spider capture
    pg.evaluate("() => { G.turnTime = 99; const v = units.find(o => o.alive && o !== G.cur && !hellLast(o)); window.__v = v; const w = spawnWeb({x: Math.round(v.x), y: Math.round(v.y), r: 30, a: [30, 0, 21, -21, 0, -30, -21, -21, -30, 0, -21, 21, 0, 30, 21, 21]}); stickWeb(v, w); if (!foes.some(f => f.kind === 'spider')) spawnSpider(v); cam.manual = 999; }")
    for i, ms in enumerate([700, 900, 700, 700, 900]):
        pg.wait_for_timeout(ms); pg.evaluate("() => { const f = foes.find(f => f.kind === 'spider'); const y = f ? Math.min(__v.y, f.y0) : __v.y; cam.x = __v.x - viewW() / 2; cam.y = (f ? f.y0 : __v.y) - viewH() * 0.6; }"); pg.wait_for_timeout(60)
        pg.screenshot(path=f'out/sp_cap{i}.png')
    pg.wait_for_timeout(1500)
    print('Opfer weg:', pg.evaluate("[__v.alive, __v.eaten]"), 'Spinne weg:', pg.evaluate("!foes.some(f => f.kind === 'spider')"))
    print(errs[:5]); b.close()
