import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8096'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0)
url = 'http://localhost:8096/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 1100, 'height': 700}); C = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'Monster'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.evaluate("() => { netSend({t: 'slotSet', i: 2, patch: {species: 'kobold', name: 'Fuchsbau'}}); netSend({t: 'slotSet', i: 3, patch: {type: 'cpu'}}); }"); H.wait_for_timeout(400)
    H.evaluate("() => netSend({t: 'slotSet', i: 3, patch: {species: 'roboter', name: 'Adlerhorst'}})"); H.wait_for_timeout(500)
    print('room slots', H.evaluate("NET.room.slots.map(s => [s.type, s.species, s.name])"))
    H.click('#startBtn'); H.wait_for_timeout(3000)
    print('host teams', H.evaluate("teams.map(t => [t.idx, t.species, t.name, t.cpu])"), 'client TEAMSP', C.evaluate("TEAMSP"))
    print('Hüte gleich:', H.evaluate("units.map(u => hatOf(u) + hatColOf(u)).join()") == C.evaluate("units.map(u => hatOf(u) + hatColOf(u)).join()"), C.evaluate("units.slice(0,6).map(u => hatOf(u))"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
