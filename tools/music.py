import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8109'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=user-gesture-required'])
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('http://localhost:8109/'); pg.wait_for_timeout(800)
    st = lambda: pg.evaluate("MUSIC.el ? [!MUSIC.el.paused, +MUSIC.el.volume.toFixed(2), +MUSIC.el.currentTime.toFixed(1), MUSIC.el.readyState] : 'kein Element'")
    print('vor Klick:', st())
    pg.mouse.click(500, 650); pg.wait_for_timeout(2000); print('nach Klick (Menü):', st())
    pg.click('#btnLocal'); pg.wait_for_timeout(800); print('Lobby:', st())
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000); pg.wait_for_timeout(1500); print('im Spiel:', st())
    pg.keyboard.press('m'); pg.wait_for_timeout(300); pg.keyboard.press('m')
    pg.evaluate("() => { state = 'menu'; initStartScreen(); overlay.classList.remove('hidden'); }"); pg.wait_for_timeout(1500); print('zurück im Menü:', st())
    pg.click('#muteBtn'); pg.wait_for_timeout(1500); print('stumm:', st()); pg.click('#muteBtn'); pg.wait_for_timeout(1500); print('Ton wieder an:', st())
    r = pg.evaluate("fetch('/music/menu-wildcanyon-1.mp3', {headers: {Range: 'bytes=0-99'}}).then(r => [r.status, r.headers.get('content-range'), r.headers.get('cache-control'), r.headers.get('etag')])"); print('Range:', r)
    et = r[3]; print('If-None-Match:', pg.evaluate("(et) => fetch('/music/menu-wildcanyon-1.mp3', {headers: {'If-None-Match': et}, cache: 'no-store'}).then(r => r.status)", et))
    print('falscher Name:', pg.evaluate("fetch('/music/..%2fserver.js').then(r => r.status)"), pg.evaluate("fetch('/music/x.mp3').then(r => r.status)"))
    print(errs); b.close()
finally: srv.terminate()
