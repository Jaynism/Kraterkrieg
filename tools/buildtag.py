import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8108'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('http://localhost:8108/'); pg.wait_for_timeout(800); print('Server:', pg.evaluate("$('buildTag').textContent"))
    pg.screenshot(path='out/build_menu.png')
    pg.click('#btnLocal'); pg.wait_for_timeout(300); pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000); pg.wait_for_timeout(800)
    pg.screenshot(path='out/build_game.png')
    pg2 = b.new_page(); pg2.goto('file://' + sys.argv[1] + '/kraterkrieg.html'); pg2.wait_for_timeout(600); print('lokal:', pg2.evaluate("$('buildTag').textContent"))
    print(errs); b.close()
finally: srv.terminate()
