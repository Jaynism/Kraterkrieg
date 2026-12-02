import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:300]) if 'Fehler' in m.text else None)
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; $('optReplay').value = 'off'; $('optMap').value = 'huegel'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    pg.evaluate("() => { dbgSd('spider'); G.turnTime = 99; window.__n = sptrees.length; window.__t = sptrees.map(t => ({...t})); }")
    pg.wait_for_timeout(6200); print('wachsen:', pg.evaluate("sptrees.map(t => t.g.toFixed(2)).join(' ')"))
    pg.evaluate("() => { const t = __t[0]; cam.manual = 999; cam.x = t.x - viewW() / 2; cam.y = t.y - viewH() * 0.6; }"); pg.wait_for_timeout(100); pg.screenshot(path='out/trees_grow.png')
    pg.wait_for_timeout(6000)
    print('Bäume', pg.evaluate("__n"), '| noch wachsend', pg.evaluate("sptrees.length"), '| gepflanzt', pg.evaluate("CARVES.filter(c => c[0] === 't').length"))
    print('Stamm fest:', pg.evaluate("__t.filter(t => CARVES.some(c => c[0] === 't' && c[1] === t.x)).map(t => solid(t.x, t.y - 20)).join(' ')"))
    pg.evaluate("() => { const t = __t[0]; cam.x = t.x - viewW() / 2; cam.y = t.y - viewH() * 0.6; G.turnTime = 99; }"); pg.wait_for_timeout(150); pg.screenshot(path='out/trees.png')
    # Figur gegen einen Baum laufen lassen
    r = pg.evaluate("""() => { const c = CARVES.filter(c => c[0] === 't').find(c => Math.abs(groundBelow(c[1] - 50, c[2] - 30) - c[2]) < 8 && solid(c[1], c[2] - 15)); if (!c) return null; const u = G.cur; u.x = c[1] - 50; u.y = groundBelow(u.x, c[2] - 30) - UR - 1; u.facing = 1; u.onGround = true; window.__c = c; return [u.x, c[1]]; }""")
    pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(2500); pg.keyboard.up('ArrowRight')
    print(pg.evaluate('[state, G.phase, G.cur.webbed, G.cur.onGround, G.charging, G.fired]'))
    print('Figur läuft gegen Baum:', r, '-> x', pg.evaluate("Math.round(G.cur.x)"), 'y', pg.evaluate("Math.round(G.cur.y)"), 'Baum-y', pg.evaluate("__c[2]"))
    print(errs[:4]); b.close()
