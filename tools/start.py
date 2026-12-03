import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8133'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for n, kw in [('pc', dict(viewport={'width': 1100, 'height': 650})), ('phone', dict(viewport={'width': 844, 'height': 390}, device_scale_factor=2, is_mobile=True, has_touch=True))]:
        c = b.new_context(**kw); pg = c.new_page(); e = []; pg.on('pageerror', lambda x: e.append(str(x)))
        pg.goto('http://localhost:8133/'); pg.wait_for_timeout(900); pg.screenshot(path=f'out/start_{n}.png'); print(n, e)
    b.close()
finally: srv.terminate()
