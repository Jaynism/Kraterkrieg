import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8107'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('http://localhost:8107/'); pg.wait_for_timeout(800)
    pg.screenshot(path='out/legal_start.png')
    pg.click('#legalLink'); pg.wait_for_timeout(300); pg.screenshot(path='out/legal.png')
    pg.evaluate("() => $('legal').scrollTop = 99999"); pg.wait_for_timeout(200); pg.screenshot(path='out/legal2.png')
    pg.click('#legalBack'); pg.wait_for_timeout(200); print('zurück im Startmenü:', pg.evaluate("!$('start').classList.contains('hidden')"))
    pg.goto('http://localhost:8107/impressum'); pg.wait_for_timeout(800); print('Direktlink /impressum:', pg.url, pg.evaluate("!$('legal').classList.contains('hidden')"))
    pg.goto('http://localhost:8107/#datenschutz'); pg.wait_for_timeout(800); print('#datenschutz offen:', pg.evaluate("!$('legal').classList.contains('hidden')"))
    # im Spiel: Pause -> Impressum -> zurück
    pg.goto('http://localhost:8107/'); pg.wait_for_timeout(700); pg.click('#btnLocal'); pg.wait_for_timeout(300); pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.keyboard.press('p'); pg.wait_for_timeout(300); pg.click('#legalLink'); pg.wait_for_timeout(300); print('aus Pause geöffnet, Zustand', pg.evaluate("state"))
    pg.click('#legalBack'); pg.wait_for_timeout(300); print('zurück in Pause:', pg.evaluate("[state, !$('msg').classList.contains('hidden')]"))
    print(errs); b.close()
finally: srv.terminate()
