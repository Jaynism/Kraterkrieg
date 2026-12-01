import sys, subprocess, time, threading
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8100'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out = []; threading.Thread(target=lambda: [out.append(l.rstrip()) for l in srv.stdout], daemon=True).start()
time.sleep(1.0); url = 'http://localhost:8100/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1000, 'height': 650}); C = b.new_page(viewport={'width': 1000, 'height': 650})
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300)
    H.fill('#newRoomName', 'Reco'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    # Replay-Häkchen: Host schaltet aus -> Gast sieht es
    H.uncheck('#optReplayOn'); H.wait_for_timeout(600)
    print('Replay-Häkchen: Host', H.evaluate("[$('optReplayOn').checked, $('optReplay').value]"), 'Gast', C.evaluate("[$('optReplayOn').checked, $('optReplay').value, $('optReplayOn').disabled]"))
    H.check('#optReplayOn'); H.wait_for_timeout(600)
    print('wieder an: Gast', C.evaluate("[$('optReplayOn').checked, $('optReplay').value]"))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    st = lambda: (H.evaluate("[state, G.turnNo, +G.turnTime.toFixed(1), NET.reconnecting || false]"), C.evaluate("[state, G && G.turnNo, NET.reconnecting || false, NET.hostAwayUntil ? 'HostWeg' : '-', units.length]"))
    print('Start', st())
    # 1) Gast verliert Verbindung
    C.evaluate("() => NET.ws.close()"); C.wait_for_timeout(400)
    print('Gast weg  ', st(), 'Host-Team cpu/away', H.evaluate("teams.map(t => [t.cpu, !!t.away])"))
    C.wait_for_timeout(3000)
    print('Gast zurück', st(), 'Host-Team', H.evaluate("teams.map(t => [t.cpu, !!t.away, t.owner])"))
    # 2) Host verliert Verbindung
    t0 = H.evaluate("G.turnTime")
    H.evaluate("() => NET.ws.close()"); H.wait_for_timeout(500)
    print('Host weg  ', st()); C.screenshot(path='out/reco_hostaway.png')
    H.wait_for_timeout(1500); print('Zugzeit eingefroren?', round(t0, 1), '->', H.evaluate("+G.turnTime.toFixed(1)"))
    H.wait_for_timeout(2500)
    print('Host zurück', st()); C.wait_for_timeout(1500)
    print('Gast spielt weiter?', C.evaluate("[state, G && G.turnNo, NET.snaps.length, NET.hostAwayUntil]"))
    # 2b) stille Verbindung: neue Verbindung mit demselben Token ersetzt die alte
    C.evaluate("() => { const w = new WebSocket('ws://' + location.host + '/ws'); window.__w = w; w.onopen = () => w.send(JSON.stringify({t: 'hello', name: 'x', build: KK_BUILD, resume: NET.token})); }")
    C.wait_for_timeout(4000)
    print('nach Ersetzen', st(), 'Mitglieder', H.evaluate("NET.room.members.map(m => m.name + (m.away ? '(weg)' : ''))"), 'Slots', H.evaluate("NET.room.slots.filter(s => s.type === 'player').map(s => s.playerName)"))
    # 3) Gast lädt die Seite neu
    C.reload(); C.wait_for_timeout(5000)
    print('nach Neuladen Gast', C.evaluate("[state, NET.inGame, NET.role, G && G.turnNo]"), 'Mitglieder', H.evaluate("NET.room.members.map(m => m.name + (m.away ? '(weg)' : ''))"))
    # 4) Host lädt neu -> Spiel verloren, Gast bekommt Hinweis
    H.evaluate("() => { window.onbeforeunload = null; }")
    H.reload(); H.wait_for_timeout(1000)
    if H.evaluate("!document.getElementById('lobby').classList.contains('hidden') || state !== 'menu'") is False: pass
    H.click('#btnLan') if H.is_visible('#btnLan') else None
    H.wait_for_timeout(3000)
    H.wait_for_timeout(3000)
    print('Host neu geladen -> Gast', C.evaluate("[state, NET.role, NET.inGame, G && G.turnNo]"), '| alter Host', H.evaluate("[state, NET.role, NET.inGame, G && G.turnNo]"))
    print('Server:', *[l for l in out if '⚠' in l or '✓' in l or 'Raum' in l][-8:], sep='\n  ')
    print('errors', errs); b.close()
finally:
    srv.terminate()
