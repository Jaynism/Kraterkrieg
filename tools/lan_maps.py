import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8102'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8102/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(); C = b.new_page(); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Maps'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    for t, th in [('gipfel', 'herbst'), ('canyon', 'suesswaren')]:
        H.evaluate(f"() => {{ $('optMap').value = '{t}'; $('optTheme').value = '{th}'; $('optMap').dispatchEvent(new Event('change')); $('optTheme').dispatchEvent(new Event('change')); }}"); H.wait_for_timeout(500)
        H.click('#startBtn'); H.wait_for_timeout(4000)
        hs = "(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return [MAP.type, MAP.themeId, h]; })()"
        print(t, th, 'Host', H.evaluate(hs), 'Gast', C.evaluate(hs))
        H.evaluate("() => { toMenu(); }"); H.wait_for_timeout(1500)
    print('errors', errs); b.close()
finally:
    srv.terminate()
