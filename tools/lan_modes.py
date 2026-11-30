import sys, subprocess, time, json
from playwright.sync_api import sync_playwright
G = sys.argv[1]
srv = subprocess.Popen(['node', G + '/server.js', '8086'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8086/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for mode in ['tdm', 'ctf', 'missions']:
        H = b.new_page(viewport={'width': 1100, 'height': 700}); C = b.new_page(viewport={'width': 1100, 'height': 700}); errs = {'H': [], 'C': []}
        H.on('pageerror', lambda e: errs['H'].append(str(e)[:150])); C.on('pageerror', lambda e: errs['C'].append(str(e)[:150]))
        H.goto(url); C.goto(url); H.wait_for_timeout(700)
        H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300)
        H.fill('#newRoomName', mode); H.click('#createRoomBtn'); H.wait_for_timeout(700)
        C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(700)
        C.click('.roomItem button'); C.wait_for_timeout(700)
        H.select_option('#optMode', mode); H.wait_for_timeout(500)
        # Plätze: 0 Host (A), 1 Gast (B), 2 CPU (A), 3 CPU (B)
        H.evaluate("() => { netSend({t: 'slotSet', i: 2, patch: {type: 'cpu'}}); netSend({t: 'slotSet', i: 3, patch: {type: 'cpu'}}); }"); H.wait_for_timeout(300)
        H.evaluate("() => { [0, 1, 0, 1].forEach((a, i) => netSend({t: 'slotSet', i, patch: {ally: a}})); }"); H.wait_for_timeout(600)
        cm = C.evaluate("[document.getElementById('optMode').value, document.getElementById('roomSlots').classList.contains('showAlly'), [...document.querySelectorAll('#roomSlots .roomAlly')].map(s => s.value).slice(0, 4).join('')]")
        if mode == 'tdm': C.screenshot(path='out/lan_tdm_room.png')
        H.click('#startBtn'); H.wait_for_timeout(3500)
        hs = H.evaluate("[settings.mode, TEAMALLY.slice(0, 4).join(','), !!G.ctf, !!G.ms]")
        cs = C.evaluate("[settings.mode, TEAMALLY.slice(0, 4).join(','), !!(G && G.ctf), !!(G && G.ms), state]")
        H.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); C.wait_for_timeout(1500)
        C.screenshot(path=f'out/lan_{mode}_client.png')
        print(mode, 'Gast-Raum:', cm, '| Host:', hs, '| Gast:', cs, '| errors', errs)
        H.close(); C.close()
    b.close()
finally:
    srv.terminate()
