import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8104'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8104/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1100, 'height': 650}); C = b.new_page(viewport={'width': 1100, 'height': 650}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Tiefe'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    H.click('#startBtn'); H.wait_for_timeout(4000)
    H.evaluate("() => { for (const t of teams) t.cpu = true; dbgSd('deep'); }")
    C.wait_for_timeout(1500); C.screenshot(path='out/lan_deep_intro.png')
    seen = 0
    for k in range(40):
        C.wait_for_timeout(250)
        seen += C.evaluate("foes.filter(f => f.kind === 'deep').length")
    H.evaluate("() => { G.deepT = 999; spawnDeep(); }"); C.wait_for_timeout(3500)
    print('Gast: sdKind', C.evaluate("G.sdKind"), 'Monster-Bilder gesehen', seen, 'jetzt', C.evaluate("foes.filter(f => f.kind === 'deep').map(f => [Math.round(f.x), +f.t.toFixed(1)])"))
    C.screenshot(path='out/lan_deep.png')
    print('errors', errs); b.close()
finally:
    srv.terminate()
