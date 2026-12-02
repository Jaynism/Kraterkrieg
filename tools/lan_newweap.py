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
    def sel(w): H.evaluate("() => { G.turnTime = 60; curTeam().ammo[WI.%s] = 3; G.weapon = WI.%s; G.cur.aim = 0.2; }" % (w, w))
    def mine_turn(): return H.evaluate("curTeam().owner === undefined || true")
    # Tommygun (host side fires on behalf of whoever)
    H.wait_for_function("G.phase === 'turn' && G.canFire", timeout=20000)
    sel('tommygun'); H.evaluate("() => fire(0.5)"); print('Host', H.evaluate("[G.tommyT, WEAPONS[G.weapon].id, G.phase]")); C.wait_for_timeout(500)
    print('Gast sieht Tommy-Salve:', C.evaluate("G.tommyT > 0"), 'Tracer', C.evaluate("tracers.length"))
    C.screenshot(path='out/lan_tommy.png')
    H.wait_for_function("G.phase === 'turn' && G.canFire", timeout=30000)
    sel('torpedo'); H.evaluate("() => fire(0.5)"); print('Host', H.evaluate("projs.map(p => p.type)")); C.wait_for_timeout(250)
    print('Gast sieht Torpedo:', C.evaluate("projs.filter(p => p.type === 'torpedo').length"))
    H.wait_for_function("G.phase === 'turn' && G.canFire", timeout=30000)
    sel('drillmine'); H.evaluate("() => fire(0.5)"); C.wait_for_timeout(6500)
    print('Gast sieht Bohrmine:', C.evaluate("projs.filter(p => p.type === 'drillmine').map(p => [p.mode, Math.round(p.dep || 0)])"), 'HUD-dmine', C.evaluate("G.dmine"))
    C.screenshot(path='out/lan_dmine.png')
    H.evaluate("() => dmineBoom()"); C.wait_for_timeout(1500)
    print('nach Zündung beim Gast:', C.evaluate("projs.filter(p => p.type === 'drillmine').length"))
    H.wait_for_timeout(4000)
    print('Masken gleich:', H.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()") == C.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
