import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8098'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0)
url = 'http://localhost:8098/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 1100, 'height': 800}); C = b.new_page(viewport={'width': 1100, 'height': 700}); D = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = {'H': [], 'C': [], 'D': []}
    for k, pg in (('H', H), ('C', C), ('D', D)): pg.on('pageerror', lambda e, k=k: errs[k].append(str(e)))
    H.goto(url); C.goto(url); D.goto(url); H.wait_for_timeout(700)
    long = 'Ein sehr langer Spielername mit 36 Z'
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'Kickraum'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', long + 'ABC'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    D.click('#btnLan'); D.fill('#netName', 'Störenfried'); D.wait_for_timeout(800)
    D.click('.roomItem button'); D.wait_for_timeout(800)
    print('Mitglieder Host:', H.evaluate("NET.room.members.map(m => m.name)"))
    print('Kick-Knöpfe Host:', H.locator('#roomBar [data-kick]').count(), 'beim Gast:', C.locator('#roomBar [data-kick]').count(), '/ an Plätzen:', H.locator('.slotCtl .kickBtn').count())
    H.screenshot(path='out/kick_lobby.png'); H.locator('#roomSlots').scroll_into_view_if_needed(); H.wait_for_timeout(200); H.locator('#roomSlots').screenshot(path='out/kick_slots.png')
    H.on('dialog', lambda d: d.accept())
    did = H.evaluate("NET.room.members.find(m => m.name === 'Störenfried').id")
    H.click(f'#roomBar [data-kick="{did}"]'); H.wait_for_timeout(1000)
    print('Mitglieder danach:', H.evaluate("NET.room.members.map(m => m.name)"), 'Slots:', H.evaluate("NET.room.slots.filter(s => s.type === 'player').map(s => s.playerName)"))
    print('Gekickter sieht:', D.evaluate("NET.room ? 'noch im Raum' : 'draußen'"), '|', D.inner_text('body')[:0], D.evaluate("(document.getElementById('lobbyMsg') || document.getElementById('err') || {}).textContent || ''"))
    D.screenshot(path='out/kick_kicked.png')
    print('Chat:', C.evaluate("[...document.querySelectorAll('#roomChatLog div, .chatLog div')].slice(-2).map(e => e.textContent)"))
    # Gekickter darf wieder beitreten
    D.click('.roomItem button'); D.wait_for_timeout(800)
    print('Wieder beigetreten:', H.evaluate("NET.room.members.map(m => m.name)"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
