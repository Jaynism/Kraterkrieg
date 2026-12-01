import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8097'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0)
url = 'http://localhost:8097/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 1100, 'height': 700}); C = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'Rak'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.evaluate("() => { $('optUnlock').value = 'all'; $('optUnlock').dispatchEvent(new Event('change')); }"); H.wait_for_timeout(300)
    H.click('#startBtn'); H.wait_for_timeout(3000)
    # bis der Gast dran ist
    for i in range(40):
        if C.evaluate("G && G.phase === 'turn' && isLocalTurn()"): break
        if H.evaluate("G.phase === 'turn' && !curTeam().cpu && curTeam().owner === NET.myId"):
            H.evaluate("() => { G.weapon = WI.skip; fire(1); }")
        H.wait_for_timeout(500)
    H.evaluate("() => { G.turnTime = 99; curTeam().ammo[WI.homing] = 3; }"); C.wait_for_timeout(400)
    C.keyboard.down('ShiftLeft'); C.keyboard.press('Digit4'); C.keyboard.up('ShiftLeft'); C.wait_for_timeout(500)
    print('Gast-Waffe:', C.evaluate("WEAPONS[G.weapon].id"), 'Zielmodus Gast', C.evaluate("isTargeting()"))
    C.mouse.move(800, 300); C.wait_for_timeout(200); C.mouse.down(); C.mouse.up(); C.wait_for_timeout(600)
    print('Ziel Host', H.evaluate("G.homeTgt"), 'Gast', C.evaluate("G.homeTgt"), 'Gast Zielmodus', C.evaluate("isTargeting()"))
    H.evaluate("() => { G.cur.aim = 1.2; }"); C.wait_for_timeout(200)
    H.evaluate("() => { window.__hs = []; setInterval(() => { const p = projs.find(p => p.type === 'homing'); if (p) __hs.push([Math.round(p.x), Math.round(p.y), !!p.locked]); }, 60); }")
    C.evaluate("() => { window.__cs = []; setInterval(() => { const p = projs.find(p => p.type === 'homing'); if (p) __cs.push(!!p.locked); if (G.homeTgt) window.__mk = 1; }, 60); }")
    C.keyboard.down('Space'); C.wait_for_timeout(450); C.keyboard.up('Space')
    seen = False
    for k in range(30):
        C.wait_for_timeout(100)
        h = H.evaluate("projs.filter(p => p.type === 'homing').length"); c = C.evaluate("projs.filter(p => p.type === 'homing').map(p => !!p.locked)")
        if h or c: seen = True
        if k % 5 == 0: print('  t', k, 'Host', h, 'Gast', c)
        if k == 10: C.screenshot(path='out/lan_homing.png')
    print('Host-Bahn', H.evaluate("__hs.filter((_, i) => i % 4 === 0)"), 'Gast sah Rakete', C.evaluate("__cs.length"), 'davon gelenkt', C.evaluate("__cs.filter(x => x).length"))
    print('Rakete gesehen', seen, 'Munition', H.evaluate("teams.map(t => t.ammo[WI.homing])"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
