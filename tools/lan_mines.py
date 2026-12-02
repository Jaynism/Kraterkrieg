import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8105'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8105/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1100, 'height': 650}); C = b.new_page(viewport={'width': 1100, 'height': 650}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Waffen'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    H.evaluate("() => { $('optMines').value = '2'; $('optMines').dispatchEvent(new Event('change')); }"); C.wait_for_timeout(800)
    print('Gast-Lobby zeigt Minen:', C.evaluate("$('optMines').value"), '| gesperrt', C.evaluate("$('optMines').disabled"))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    print('Minen Host', H.evaluate("mines.length"), 'Gast', C.evaluate("mines.length"))
    print('Masken gleich:', H.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()") == C.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
