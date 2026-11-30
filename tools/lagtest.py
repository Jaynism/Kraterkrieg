import sys, subprocess, time, json
from playwright.sync_api import sync_playwright
G = sys.argv[1]; base, jit, spike = sys.argv[2], sys.argv[3], sys.argv[4]; cpu = float(sys.argv[5]) if len(sys.argv) > 5 else 1
srv = subprocess.Popen(['node', G + '/server.js', '8099'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
px = subprocess.Popen(['node', 'lagproxy.js', '8100', '8099', base, jit, spike])
time.sleep(1.0)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(viewport={'width': 1100, 'height': 700}); C = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e))); C.on('pageerror', lambda e: errs['C'].append(str(e)))
    H.goto('http://localhost:8099/'); C.add_init_script("(() => { const W = window.WebSocket; window.WebSocket = function(u, p) { return new W(u.replace(':8099', ':8100'), p); }; window.WebSocket.prototype = W.prototype; Object.assign(window.WebSocket, {OPEN: 1}); })()"); C.goto('http://localhost:8099/', wait_until='load'); H.wait_for_timeout(1500)
    if cpu > 1:
        cd = H.context.new_cdp_session(H); cd.send('Emulation.setCPUThrottlingRate', {'rate': cpu})
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(1200)
    C.click('.roomItem button'); C.wait_for_timeout(1200)
    H.click('#startBtn'); H.wait_for_timeout(3500)
    # Gast-Team an den Zug bringen
    H.evaluate("""() => { settings.replay = 'off'; DBG.freeze = true; const ti = teams.findIndex(t => t.owner && t.owner !== NET.myId);
      window.__ti = ti; if (G.phase === 'drop') skipDrop(); }""")
    for i in range(40):
        if H.evaluate("G.teamIdx === __ti && G.phase === 'turn'"): break
        H.evaluate("() => { if (G.phase === 'turn') { G.turnTime = 0; } if (G.phase === 'drop') skipDrop(); }"); H.wait_for_timeout(500)
    H.evaluate("() => { DBG.freeze = true; G.turnTime = 999; }")
    C.wait_for_timeout(1500)
    # Stocken beim Gast messen
    C.evaluate("""() => { window.__st = {fr: 0, stall: 0, maxGap: 0}; const o = clientTimeline; window.clientTimeline = function() {
        const rt = performance.now() - NET.off - NET.delay, S = NET.snaps; __st.fr++;
        if (S.length && S[S.length-1].T < rt) { __st.stall++; __st.maxGap = Math.max(__st.maxGap, rt - S[S.length-1].T); }
        return o(); }; }""")
    C.evaluate("""() => { window.__arr = []; const o = NET.ws.onmessage; NET.ws.onmessage = e => { const d = e.data; if (d.indexOf('"k":"s"') > 0) { const T = +d.match(/"T":([\\d.]+)/)[1]; __arr.push([performance.now(), T]); } return o(e); }; }""")
    H.evaluate("""() => { window.__hin = []; const o = netRelayMsg; window.netRelayMsg = function(f, d) { if (d.k === 'in') __hin.push([performance.now(), JSON.stringify(d.h), JSON.stringify(d.du||null)]); return o(f, d); }; }""")
    # Eingaben: Waffenwahl per Ziffer
    ok = 0; lat = []
    av = H.evaluate("[0,1,2,3,4,5,6,7,8].filter(i => teams[G.teamIdx].ammo[i] > 0 && !weaponLocked(i))")
    keys = ['Digit%d' % (i+1) for i in av[:2]]
    for i, k in enumerate(keys * 8):
        H.evaluate("window.__w0 = G.weapon")
        t0 = time.time(); C.keyboard.press(k)
        got = False
        for j in range(60):
            if H.evaluate("G.weapon !== __w0 || false"): got = True; break
            time.sleep(0.01)
        if got: ok += 1; lat.append(round((time.time()-t0)*1000))
        else: print('miss', k, H.evaluate("[G.weapon, teams[G.teamIdx].ammo.slice(0,10), G.phase, G.canFire, G.fired]"))
        C.wait_for_timeout(150)
    # Laufen
    H.evaluate("() => { window.__rt = 0; window.__lt = null; const o = remoteInput; window.remoteInput = function(id, dt) { const r = o(id, dt), n = performance.now(); if (r.right) window.__gt = (window.__gt||0) + dt; if (r.left) window.__lc = (window.__lc||0)+1; if (r.right) { if (__lt) __rt += n - __lt; __lt = n; } else __lt = null; return r; }; }")
    x0 = H.evaluate("G.cur.x"); C.keyboard.down('ArrowRight'); C.wait_for_timeout(600); C.keyboard.up('ArrowRight'); C.wait_for_timeout(500)
    x1 = H.evaluate("G.cur.x")
    # kurze Taps
    taps = 0
    for i in range(10):
        a = H.evaluate("G.cur.x"); C.keyboard.down('ArrowLeft'); C.wait_for_timeout(40); C.keyboard.up('ArrowLeft'); C.wait_for_timeout(700)
        if abs(H.evaluate("G.cur.x") - a) > 0.3: taps += 1
    print('host left frames', H.evaluate("window.__lc"), 'rem', H.evaluate("JSON.stringify(Object.values(NET.remote).map(r=>[r.rem,r.hs,r.held]))"), 'cur', H.evaluate("[G.cur.x, G.cur.onGround, G.phase, G.teamIdx===__ti, G.moved]"))
    st = C.evaluate("__st")
    arr = C.evaluate("__arr")
    gaps = sorted([round(arr[i+1][0]-arr[i][0]) for i in range(len(arr)-1)])
    print('snap arrivals', len(arr), 'gap p50/p95/max', gaps[len(gaps)//2], gaps[int(len(gaps)*.95)], gaps[-1])
    offs = [a[0]-a[1] for a in arr]; print('off min/max', round(min(offs)), round(max(offs)))
    hin = H.evaluate("__hin"); print('host got inputs', len(hin), [h for h in hin if h[2] != 'null'][:5])
    hf = H.evaluate("new Promise(res => { let n = 0; const t0 = performance.now(); const f = () => { if (++n < 30) requestAnimationFrame(f); else res(30000 / (performance.now() - t0)); }; requestAnimationFrame(f); })")
    print(f"net {base}+{jit}ms spike {spike} cpu x{cpu}: Waffenwahl {ok}/16 lat {sorted(lat)[len(lat)//2] if lat else '-'}ms, laufen dx {x1-x0:.0f} (Host hielt {H.evaluate('Math.round(__rt)')}ms real / {H.evaluate('Math.round(__gt*1000)')}ms Spielzeit statt 600), taps {taps}/10, Gast-Stocken {st['stall']}/{st['fr']} Frames maxGap {st['maxGap']:.0f}ms, Host-FPS {hf:.0f}")
    print('errors', errs); b.close()
finally:
    srv.terminate(); px.terminate()
