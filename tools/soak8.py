import sys, subprocess, time, random, threading
from playwright.sync_api import sync_playwright
G = sys.argv[1]; DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 360
srv = subprocess.Popen(['node', G + '/server.js', '8091'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
srvout = []
threading.Thread(target=lambda: [srvout.append(l.rstrip()) for l in srv.stdout], daemon=True).start()
time.sleep(1.0); url = 'http://localhost:8091/'
names = ['Hosti', 'Anna', 'Ben', 'Cleo', 'Dora', 'Emil', 'Fritz', 'Gabi']
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    errs = {}; P = []; cons = {}
    for i, n in enumerate(names):
        pg = b.new_page(viewport={'width': 900, 'height': 600})
        errs[n] = []; cons[n] = []
        pg.on('pageerror', lambda e, n=n: errs[n].append(str(e)[:300]))
        pg.on('console', lambda m, n=n: cons[n].append(m.text[:300]) if m.type in ('error', 'warning') else None)
        pg.goto(url); pg.wait_for_timeout(400); pg.click('#btnLan'); pg.fill('#netName', n); pg.wait_for_timeout(300)
        if i == 0: pg.fill('#newRoomName', 'Acht'); pg.click('#createRoomBtn')
        else: pg.click('.roomItem button')
        pg.wait_for_timeout(500); P.append(pg)
    H = P[0]
    H.evaluate("() => { $('optTurn').value = '30'; $('optUnlock').value = 'all'; $('optSd').value = '5'; roomSettingsChanged(); }")
    print('Plätze:', H.evaluate("NET.room.slots.map(s => s.type + (s.playerName ? ':' + s.playerName : ''))"))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    t0 = time.time(); last = {}; acts = 0
    W = ['Digit1', 'Digit2', 'Digit3', 'Digit4', 'Digit6', 'Digit7', 'Digit8']
    while time.time() - t0 < DUR:
        for n, pg in zip(names, P):
            try:
                st = pg.evaluate("(() => G && G.phase === 'turn' && isLocalTurn() && !G.fired ? G.turnNo : -1)()")
            except Exception as e:
                print('Seite', n, 'antwortet nicht:', e); st = -1
            if st >= 0 and last.get(n) != st:
                last[n] = st; acts += 1
                k = random.choice(W)
                if random.random() < 0.3: pg.keyboard.down('ShiftLeft'); pg.keyboard.press(random.choice(['Digit1', 'Digit3', 'Digit4', 'Digit7', 'Digit8'])); pg.keyboard.up('ShiftLeft')
                else: pg.keyboard.press(k)
                pg.wait_for_timeout(150)
                if pg.evaluate("isTargeting()"): pg.mouse.click(random.randint(100, 800), random.randint(100, 450)); pg.wait_for_timeout(200)
                pg.keyboard.down(random.choice(['ArrowLeft', 'ArrowRight'])); pg.wait_for_timeout(random.randint(100, 900)); pg.keyboard.up('ArrowLeft'); pg.keyboard.up('ArrowRight')
                pg.keyboard.down('ArrowUp'); pg.wait_for_timeout(random.randint(50, 500)); pg.keyboard.up('ArrowUp')
                pg.keyboard.down('Space'); pg.wait_for_timeout(random.randint(100, 900)); pg.keyboard.up('Space')
        H.wait_for_timeout(300)
        if int(time.time() - t0) % 30 < 1:
            s = H.evaluate("({state, turn: G && G.turnNo, round: G && G.round, phase: G && G.phase, alive: units.filter(u => u.alive).length, sd: G && G.sd, mem: Math.round(performance.memory.usedJSHeapSize / 1e6), rec: REC.frames ? REC.frames.length : 0, projs: projs.length, parts: parts.length, foes: foes.length})")
            print(int(time.time() - t0), 's', s, 'acts', acts, flush=True)
            if s['state'] in ('menu',): break
    for n, pg in zip(names, P):
        try: print(n, pg.evaluate("({state, phase: G && G.phase, turn: G && G.turnNo, snaps: NET.snaps ? NET.snaps.length : -1, delay: Math.round(NET.delay || 0)})"))
        except Exception as e: print(n, 'tot', e)
    crash = H.evaluate("KLOG.buf.filter(l => /crash|Fehler|Wächter|error|watchdog|Absturz/i.test(l)).slice(-15)")
    print('Host-KLOG Auffälliges:', *crash, sep='\n  ')
    for n in names:
        if errs[n] or cons[n]: print(n, 'pageerror', errs[n][:5], 'console', cons[n][:5])
    print('Server:', *[l for l in srvout if not l.startswith('  ') or 'Log' in l][-15:], sep='\n  ')
    b.close()
finally:
    srv.terminate()
