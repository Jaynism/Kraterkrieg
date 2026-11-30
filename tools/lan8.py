import sys, subprocess, time
from playwright.sync_api import sync_playwright
G = sys.argv[1]
srv = subprocess.Popen(['node', G + '/server.js', '8087'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8087/'
names = ['Hosti', 'Anna', 'Ben', 'Cleo', 'Dora', 'Emil']
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []; P = []
    for i, n in enumerate(names):
        pg = b.new_page(viewport={'width': 1000, 'height': 700}); pg.on('pageerror', lambda e: errs.append(str(e)[:150]))
        pg.goto(url); pg.wait_for_timeout(500); pg.click('#btnLan'); pg.fill('#netName', n); pg.wait_for_timeout(300)
        if i == 0: pg.fill('#newRoomName', 'Acht'); pg.click('#createRoomBtn')
        else: pg.click('.roomItem button')
        pg.wait_for_timeout(600); P.append(pg)
    H = P[0]
    print('Plätze:', H.evaluate("NET.room.slots.map(s => s.type + (s.playerName ? ':' + s.playerName : ''))"))
    # Host: weitere Plätze aufklappen, freie mit Computer füllen
    H.click('#roomSlots .moreTeams'); H.wait_for_timeout(300)
    H.screenshot(path='out/lan8_room.png', full_page=True)
    H.evaluate("() => NET.room.slots.forEach((s, i) => { if (s.type !== 'player') netSend({t: 'slotSet', i, patch: {type: 'cpu'}}); })"); H.wait_for_timeout(800)
    print('nach Auffüllen:', H.evaluate("NET.room.slots.map(s => s.type)"))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    print('Host teams', H.evaluate("teams.map(t => t.idx + (t.cpu ? 'c' : 'p'))"))
    for n, pg in zip(names, P): print(' ', n, pg.evaluate("[state, NET.inGame, (NET.snaps || []).length > 0, units.length, (NET.teamMeta || []).length]"))
    H.wait_for_timeout(1500); P[3].screenshot(path='out/lan8_client.png')
    print('errors', errs); b.close()
finally:
    srv.terminate()
