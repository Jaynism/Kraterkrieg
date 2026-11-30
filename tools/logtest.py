import sys, subprocess, time, glob, os
from playwright.sync_api import sync_playwright
G = sys.argv[1]
srv = subprocess.Popen(['node', G + '/server.js', '8093'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8093/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    ctx = b.new_context(accept_downloads=True)
    H = ctx.new_page(); C = ctx.new_page()
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.click('#startBtn'); H.wait_for_timeout(6000)
    H.evaluate("() => setTimeout(() => { const t = performance.now(); while (performance.now() - t < 4500); }, 10)")
    C.wait_for_timeout(4000)
    C.screenshot(path='out/log_stall.png')
    H.wait_for_timeout(2500)
    with C.expect_download() as dl: C.keyboard.press('F8')
    d = dl.value; path = 'out/' + d.suggested_filename; d.save_as(path)
    C.wait_for_timeout(800)
    txt = open(path).read()
    print('download', d.suggested_filename, len(txt), 'Zeilen')
    for l in txt.splitlines():
        if any(k in l for k in ['HÄNGER', 'netz]', 'Daten vom Host']): print('  C', l[:200])
    print('  C puls:', [l for l in txt.splitlines() if '[puls]' in l][-1][:300])
    hl = H.evaluate("KLOG.buf.filter(l => /HÄNGER|phase|waffe/.test(l)).slice(-6)")
    for l in hl: print('  H', l[:200])
    logs = sorted(glob.glob(G + '/logs/*'))
    print('server logs', [os.path.basename(x) for x in logs])
    for l in open([x for x in logs if 'server-' in x][0]).read().splitlines(): print('  S', l[:220])
    print('errors', errs); b.close()
finally:
    srv.terminate()
