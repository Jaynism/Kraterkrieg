# LAN: Abschuss mit Wiederholung, nachdem sich zwei Figuren gegenseitig getroffen haben
import sys, subprocess, time
from playwright.sync_api import sync_playwright
G = sys.argv[1]
srv = subprocess.Popen(['node', G + '/server.js', '8092'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8092/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    H = b.new_page(); C = b.new_page(); errs = {'H': [], 'C': []}
    H.on('pageerror', lambda e: errs['H'].append(str(e)[:150])); C.on('pageerror', lambda e: errs['C'].append(str(e)[:150]))
    H.goto(url); C.goto(url); H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(400)
    H.fill('#newRoomName', 'X'); H.click('#createRoomBtn'); H.wait_for_timeout(800)
    C.click('#btnLan'); C.fill('#netName', 'Gasti'); C.wait_for_timeout(800)
    C.click('.roomItem button'); C.wait_for_timeout(800)
    H.click('#startBtn'); H.wait_for_timeout(3000)
    H.evaluate("""() => { settings.replay = 'kills'; if (G.phase === 'drop') skipDrop();
      const a = units.find(u => u.team !== G.cur.team), b2 = units.find(u => u.team !== G.cur.team && u.team !== a.team) || units.find(u => u !== a && u !== G.cur);
      const o2 = units.filter(u => u !== a && u !== G.cur); o2[0].lastHitBy = o2[1]; o2[1].lastHitBy = o2[0];
      // Abschuss: Bazooka direkt auf a
      startRecording(); a.hp = 5; explode(a.x, a.y, 40, 60); G.fired = true; G.retreat = 0.1; window.__t = G.turnNo; }""")
    seen = set()
    for i in range(60):
        H.wait_for_timeout(250); seen.add(H.evaluate("state") + '/' + C.evaluate("NET.view"))
        if i % 8 == 0: print('  ', H.evaluate("REPLAY ? [REPLAY.fi, REPLAY.end, Math.round(REPLAY.t), REPLAY.age.toFixed(1), REPLAY.R.frames.length, CRASH.n] : ['kein Replay', state, CRASH.n]"))
    print('Zustände gesehen (Host/Gast-Ansicht):', sorted(seen))
    print('Host Zug weiter:', H.evaluate("G.turnNo > __t"), 'Host state', H.evaluate("state"), '· Gast letzte Daten vor', C.evaluate("Math.round(performance.now() - NET.lastSnapAt)"), 'ms')
    print('Host-Log:', [l[:160] for l in H.evaluate("KLOG.buf.filter(l => /FEHLER|replay|HÄNGER|Wächter/.test(l)).slice(-6)")])
    print('errors', errs); b.close()
finally:
    srv.terminate()
