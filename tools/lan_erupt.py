import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8103'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8103/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1100, 'height': 650}); C = b.new_page(viewport={'width': 1100, 'height': 650}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Lava'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    H.click('#startBtn'); H.wait_for_timeout(4000)
    H.evaluate("() => { for (const t of teams) t.cpu = true; dbgSd('eruption'); }")
    C.wait_for_timeout(1500); C.screenshot(path='out/lan_erupt_intro.png')
    seen = 0
    for k in range(40):
        C.wait_for_timeout(250)
        seen += C.evaluate("projs.filter(p => p.type === 'lavarock').length")
    H.evaluate("() => spawnLavaRock()"); C.wait_for_timeout(600)
    print('Gast: sdKind', C.evaluate("G.sdKind"), 'Lavabrocken gesehen', seen + C.evaluate("projs.filter(p => p.type === 'lavarock').length"), 'Lava-Wasser', C.evaluate("lavaWaterK.toFixed(2)"))
    C.screenshot(path='out/lan_erupt.png')
    print('errors', errs); b.close()
finally:
    srv.terminate()
