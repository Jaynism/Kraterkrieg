import sys, subprocess, time, threading
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8101'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
out = []; threading.Thread(target=lambda: [out.append(l.rstrip()) for l in srv.stdout], daemon=True).start()
time.sleep(1.0); url = 'http://localhost:8101/'
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows'])
    P = {}; errs = {}
    for n in ['Hosti', 'Anna', 'Ben']:
        pg = b.new_page(viewport={'width': 1000, 'height': 650}); errs[n] = []; pg.on('pageerror', lambda e, n=n: errs[n].append(str(e)[:300])); P[n] = pg
    H, A, B = P['Hosti'], P['Anna'], P['Ben']
    for pg in P.values(): pg.goto(url)
    H.wait_for_timeout(700)
    H.click('#btnLan'); H.fill('#netName', 'Hosti'); H.wait_for_timeout(300); H.fill('#newRoomName', 'Mig'); H.click('#createRoomBtn'); H.wait_for_timeout(700)
    for n, pg in (('Anna', A), ('Ben', B)):
        pg.click('#btnLan'); pg.fill('#netName', n); pg.wait_for_timeout(600); pg.click('.roomItem button'); pg.wait_for_timeout(700)
    H.evaluate("() => { $('optTurn').value = '30'; $('optUnlock').value = 'all'; $('optReplayOn').checked = false; $('optReplayOn').dispatchEvent(new Event('change')); }"); H.wait_for_timeout(300)
    print('Plätze', H.evaluate("NET.room.slots.map(s => s.type + (s.playerName ? ':' + s.playerName : ''))"))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    # alle menschlichen Teams als Computer spielen lassen (Host-seitig), damit Züge vergehen
    H.evaluate("() => { window.__own = teams.map(t => [t.cpu, t.owner]); for (const t of teams) t.cpu = true; G.turnTime = 3; }")
    H.wait_for_timeout(15000)
    H.evaluate("() => { teams.forEach((t, i) => { t.cpu = __own[i][0]; }); }")
    ref = H.evaluate("({turn: G.turnNo, hp: units.map(u => u.hp).join(','), ammo: teams.map(t => t.ammo.filter(a => a !== Infinity).join('')).join('|')})")
    bk = A.evaluate("NET.backup && {turn: NET.backup.G.turnNo, size: JSON.stringify(NET.backup).length}")
    print('Host vor Abbruch', ref['turn'], '| Sicherung bei Anna', bk)
    # Host verschwindet (verbindet sich nicht neu)
    H.evaluate("() => { window.__nc = netConnect; netConnect = () => {}; NET.ws.close(); }")
    A.wait_for_timeout(5000); print('nach 5 s: Anna', A.evaluate("[state, NET.role, NET.hostAwayUntil > 0]"))
    A.wait_for_timeout(12000)
    print('nach 17 s: Anna', A.evaluate("[state, NET.role, NET.inGame, G && G.turnNo]"), 'Ben', B.evaluate("[state, NET.role, NET.inGame, G && G.turnNo]"))
    after = A.evaluate("({turn: G.turnNo, hp: units.map(u => u.hp).join(','), ammo: teams.map(t => t.ammo.filter(a => a !== Infinity).join('')).join('|'), hostTeam: teams.map(t => [t.name, t.cpu, !!t.away])})")
    print('Anna als Host: Zug', after['turn'], 'LP gleich', after['hp'] == ref['hp'] or (after['hp'], ref['hp']), 'Munition gleich', after['ammo'] == ref['ammo'], after['hostTeam'])
    A.screenshot(path='out/mig_newhost.png'); B.screenshot(path='out/mig_guest.png')
    # Spiel läuft weiter?
    A.evaluate("() => { for (const t of teams) t.cpu = true; G.turnTime = 3; }")
    t1 = A.evaluate("G.turnNo"); A.wait_for_timeout(15000)
    print('läuft weiter: Zug', t1, '->', A.evaluate("G.turnNo"), '| Ben sieht', B.evaluate("[state, G && G.turnNo, NET.snaps.length]"))
    A.evaluate("() => { for (const t of teams) if (t.owner) t.cpu = false; }")
    # alter Host kommt zurück -> wird Gast
    H.evaluate("() => { netConnect = __nc; netConnect(); }"); H.wait_for_timeout(5000)
    print('alter Host zurück:', H.evaluate("[state, NET.role, NET.inGame, G && G.turnNo]"), 'Teams bei Anna', A.evaluate("teams.map(t => [t.name, t.cpu, !!t.away])"))
    print('Server:', *[l for l in out if '⇄' in l or '⚠' in l or '✓' in l][-6:], sep='\n  ')
    print('errors', errs); b.close()
finally:
    srv.terminate()
