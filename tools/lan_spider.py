import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8105'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8105/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1100, 'height': 650}); C = b.new_page(viewport={'width': 1100, 'height': 650}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Waffen'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    H.click('#startBtn'); H.wait_for_timeout(4000)
    H.wait_for_function("G.phase === 'turn' && G.canFire", timeout=20000)
    H.evaluate("() => { dbgSd('spider'); G.turnTime = 99; }"); C.wait_for_timeout(5500)
    print('Gast: Netze', C.evaluate("webs.length"), 'Host', H.evaluate("webs.length"), '| Gast sdKind', C.evaluate("G.sdKind"))
    H.evaluate("() => { const v = units.find(o => o.alive && o !== G.cur && !hellLast(o)); window.__v = v; const w = spawnWeb({x: Math.round(v.x), y: Math.round(v.y), r: 30, a: [30, 0, 21, -21, 0, -30, -21, -21, -30, 0, -21, 21, 0, 30, 21, 21]}); stickWeb(v, w); foes = foes.filter(f => f.kind !== 'spider'); spawnSpider(v); window.__i = units.indexOf(v); }")
    i = H.evaluate("__i"); C.wait_for_timeout(2200)
    print('Host Spinne', H.evaluate("foes.filter(f => f.kind === 'spider').map(f => [f.t.toFixed(1), (f.a || 0).toFixed(2)])"), H.evaluate('[state, G.phase]'))
    print('Gast: Figur klebt', C.evaluate(f"units[{i}].webbed"), '| Spinne', C.evaluate("foes.filter(f => f.kind === 'spider').map(f => [f.t.toFixed(1), (f.a || 0).toFixed(2)])"))
    C.screenshot(path='out/lan_spider.png')
    C.wait_for_timeout(4000)
    print('Gast: Opfer weg', not C.evaluate(f"units[{i}].alive"), '| Netze', C.evaluate("webs.length"), 'Host', H.evaluate("webs.length"))
    print('Masken gleich:', H.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()") == C.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
