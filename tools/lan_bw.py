# Bandbreite: Bytes, die ein Gast in 20 s empfängt (8 Teams, Computer), inkl. Replays
import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8099'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8099/'
COUNT = """(() => { const W = window.WebSocket; window.__rx = 0; window.__rxN = 0; window.__rxR = 0;
  window.WebSocket = function (...a) { const ws = new W(...a); ws.addEventListener('message', e => { __rx += e.data.length; __rxN++; if (e.data.startsWith('L|') && e.data.includes('"k":"r"')) __rxR += e.data.length; }); return ws; };
  window.WebSocket.prototype = W.prototype; Object.assign(window.WebSocket, {OPEN: 1, CLOSED: 3, CONNECTING: 0, CLOSING: 2}); })();"""
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1000, 'height': 650}); C = b.new_page(viewport={'width': 1000, 'height': 650})
    C.add_init_script(COUNT)
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300)
    H.fill('#newRoomName', 'BW'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    H.evaluate("() => { NET.room.slots.forEach((s, i) => { if (i === 0) return; netSend({t: 'slotSet', i, patch: {type: 'cpu'}}); }); }"); H.wait_for_timeout(600)
    H.evaluate("() => { $('optTurn').value = '30'; $('optUnlock').value = 'all'; roomSettingsChanged(); }")
    H.click('#startBtn'); H.wait_for_timeout(5000)
    H.evaluate("() => { for (const t of teams) t.cpu = true; }")
    C.evaluate("() => { __rx = 0; __rxN = 0; __rxR = 0; }")
    t0 = time.time(); C.wait_for_timeout(30000); dt = time.time() - t0
    rx, n, rr = C.evaluate("[__rx, __rxN, __rxR]")
    print(f'Gast empfängt: {rx / dt / 1024:.1f} KB/s ({n / dt:.0f} Nachrichten/s), davon Replays {rr / dt / 1024:.1f} KB/s')
    print('Gast-Zustand', C.evaluate("[state, G && G.turnNo, units.length, NET.snaps.length]"), 'Host', H.evaluate("[state, G.turnNo]"))
    C.screenshot(path='out/bw_client.png')
    print('errors', errs); b.close()
finally:
    srv.terminate()
