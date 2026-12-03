import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8143'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8143/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    H = b.new_page(viewport={'width': 1100, 'height': 650}); C = b.new_page(viewport={'width': 1100, 'height': 650}); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Waffen'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(600); C.click('.roomItem button'); C.wait_for_timeout(700)
    C.evaluate("() => { window.__pl = []; const o = sndPlay; sndPlay = (id, x) => { const r = o(id, x); __pl.push(id); return r; }; }"); H.click('#startBtn'); H.wait_for_timeout(4000)
    res = []
    for k in range(int(__import__("os").environ.get("NT", "6"))):
        H.wait_for_function("G.phase === 'turn' && G.cur && G.cur.onGround && G.canFire && !G.fired && G.turnTime > 20", timeout=40000)
        H.wait_for_timeout(600)
        who = H.evaluate("isLocalTurn() ? 'Host' : 'Gast'")
        P = H if who == 'Host' else C
        x0 = H.evaluate("G.cur.x"); a0 = H.evaluate("G.cur.aim"); tn = H.evaluate("G.turnNo")
        if who == 'Gast': C.evaluate("() => { window.__sent = []; if (!window.__nr) { window.__nr = netRelay; netRelay = (to, m, l) => { if (m && m.k === 'in') __sent.push(JSON.stringify(m.h)); return __nr(to, m, l); }; } }")
        P.bring_to_front(); P.keyboard.down('ArrowLeft'); P.wait_for_timeout(700); P.keyboard.up('ArrowLeft'); P.keyboard.down('ArrowUp'); P.wait_for_timeout(400); P.keyboard.up('ArrowUp')
        P.wait_for_timeout(300)
        if who == 'Gast': print('   Gast sendet', C.evaluate("[__sent.length, __sent.slice(-2), NET.hostState, typeof G, G && !!G.cur]"), '| Host remote', H.evaluate("JSON.stringify(Object.fromEntries(Object.entries(NET.remote).map(([k, r]) => [k, r.held])))"), '| owner', H.evaluate("teams[G.teamIdx].owner"), H.evaluate("G.lostControl"), H.evaluate("G.cur.webbed"), H.evaluate("[G.phase, G.charging, G.cur.onGround]"))
        mv = round(H.evaluate("G.cur.x") - x0); am = round(H.evaluate("G.cur.aim") - a0, 2)
        print('Zug', tn, who, '| bewegt', mv, '| Zielwinkel', am, '| Gast: isLocalTurn', C.evaluate("isLocalTurn()"), 'phase', C.evaluate("G.phase"))
        H.evaluate("() => { G.turnTime = 0.05; }")
        H.wait_for_function(f"G.turnNo !== {tn}", timeout=30000)
    print('Masken gleich:', H.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()") == C.evaluate("(() => { let h = 0; for (let i = 0; i < mask.length; i += 7) h = (h * 31 + mask[i]) | 0; return h; })()"))
    from collections import Counter; print('Gast-Sounds', Counter(C.evaluate('__pl')).most_common(12), 'Gast-Loops', C.evaluate('Object.keys(SND.loops)'))
    print('errors', errs); b.close()
finally:
    srv.terminate()
