import sys, subprocess, time, shutil, os
from playwright.sync_api import sync_playwright
G = sys.argv[1]; T = '/tmp/kkstale'
shutil.rmtree(T, ignore_errors=True); shutil.copytree(G, T)
def start(): return subprocess.Popen(['node', T + '/server.js', '8094'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
srv = start(); time.sleep(1.0); url = 'http://localhost:8094/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(); C = b.new_page(); errs = []
    for pg in (H, C): pg.on('pageerror', lambda e: errs.append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); C.click('#btnLan'); C.fill('#netName', 'Gasti'); H.wait_for_timeout(500)
    b0 = C.evaluate("KK_BUILD"); print('build', b0)
    C.evaluate("window.__marker = 1")
    # Update einspielen + Server neu starten (Gast lässt die alte Seite offen)
    srv.terminate(); time.sleep(0.5)
    open(T + '/kraterkrieg.html', 'a').write('\n<!-- update -->\n')
    srv = start(); time.sleep(3.5)
    print('Gast neu geladen:', C.evaluate("typeof window.__marker === 'undefined'"), 'neue Version', C.evaluate("KK_BUILD") != b0)
    # Lobby + Spiel starten
    H.reload(); H.wait_for_timeout(700); H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(500)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(500)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.click('#startBtn'); H.wait_for_timeout(3000)
    print('Gast im Spiel:', C.evaluate("[state, NET.snaps.length > 0]"))
    # ganz alte Seite (ohne build) -> Hinweis
    print('alte Seite bekommt:', C.evaluate("""new Promise(res => { const w = new WebSocket('ws://localhost:8094/ws'); const got = []; w.onopen = () => w.send(JSON.stringify({t: 'hello', name: 'Alt'}));
      w.onmessage = e => { got.push(e.data.slice(0, 80)); if (got.length >= 2) { w.close(); res(got); } }; setTimeout(() => res(got), 1500); })"""))
    print('errors', errs); b.close()
finally:
    srv.terminate()
    print(open([os.path.join(T, 'logs', f) for f in os.listdir(T + '/logs') if f.startswith('server')][0]).read().count('Veraltete Seite'), 'x "Veraltete Seite" im Server-Log')
