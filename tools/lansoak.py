import sys, subprocess, time
from playwright.sync_api import sync_playwright
G = sys.argv[1]; DUR = int(sys.argv[2]) if len(sys.argv) > 2 else 240
srv = subprocess.Popen(['node', G + '/server.js', '8089'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8089/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 900, 'height': 560}); C = b.new_page(viewport={'width': 900, 'height': 560}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e)[:150])); C.on('pageerror', lambda e: errs['C'].append(str(e)[:150]))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.click('#startBtn'); H.wait_for_timeout(2500)
    H.evaluate("() => { settings.replay = 'kills'; teams.forEach(t => { t.cpu = true; }); settings.turn = 20; for (const t of teams) for (const u of t.units) u.hp = 45; }")
    C.evaluate("() => { window.__maxGap = 0; setInterval(() => { if (NET.lastSnapAt) __maxGap = Math.max(__maxGap, performance.now() - NET.lastSnapAt); }, 100); }")
    t0 = time.time(); games = 0
    while time.time() - t0 < DUR:
        H.wait_for_timeout(5000)
        if H.evaluate("state") == 'over':
            games += 1
            H.evaluate("() => { const b = [...document.querySelectorAll('#msgBtns button')].find(b => /Revanche|Nochmal|neu/i.test(b.textContent)); if (b) b.click(); }")
            H.wait_for_timeout(3000)
            H.evaluate("() => { settings.replay = 'kills'; teams.forEach(t => { t.cpu = true; }); for (const t of teams) for (const u of t.units) u.hp = 45; }")
    hl = H.evaluate("KLOG.buf.filter(l => /FEHLER|Wächter|replay\\]/.test(l))")
    print('Spiele beendet', games, '· Züge', H.evaluate("G.turnNo"), '· Replays', len([l for l in hl if 'startet' in l]), '· Host-Fehler', [l for l in hl if 'FEHLER' in l or 'Wächter' in l][:3])
    print('Gast max. Datenlücke', round(C.evaluate("__maxGap")), 'ms · Gast-Hänger', C.evaluate("KLOG.buf.filter(l => /Host schickt/.test(l)).length"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
