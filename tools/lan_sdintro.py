import sys, subprocess, time
from playwright.sync_api import sync_playwright
G = sys.argv[1]
srv = subprocess.Popen(['node', G + '/server.js', '8088'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8088/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 1000, 'height': 600}); C = b.new_page(viewport={'width': 1000, 'height': 600}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e)[:150])); C.on('pageerror', lambda e: errs['C'].append(str(e)[:150]))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.click('#startBtn'); H.wait_for_timeout(2500)
    # SD über den normalen Zugwechsel auslösen
    H.evaluate("() => { settings.sdRound = 1; settings.sdFx = 'blood'; if (G.phase === 'drop') skipDrop(); G.phase = 'settle'; G.settleT = 1; }")
    samples = []
    for i in range(30):
        H.wait_for_timeout(200)
        samples.append((H.evaluate("[+(G.sdIntroT||0).toFixed(2), G.turnTime, G.phase, sdIntroOn()]"), C.evaluate("[+(G.sdIntroT||0).toFixed(2), sdIntroOn()]")))
        if i == 8: C.screenshot(path='out/lan_sdintro_client.png')
    on = [s for s in samples if s[0][3]]
    print('Host Intro-Frames', len(on), '· Zugzeit während Intro konstant:', len(set(s[0][1] for s in on)) == 1, '· Gast sah Intro:', sum(1 for s in samples if s[1][1]))
    print('Verlauf Host/Gast:', [(s[0][0], s[1][0]) for s in samples[:24:3]])
    print('nach Intro Zeit läuft:', samples[-1][0][1] < on[-1][0][1] if on else None, 'phase', samples[-1][0][2])
    print('errors', errs); b.close()
finally:
    srv.terminate()
