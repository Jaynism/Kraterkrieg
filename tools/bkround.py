import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1000, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; document.getElementById('optReplay').value = 'off'; document.getElementById('optMode').value = sys_mode; }".replace('sys_mode', repr(sys.argv[2] if len(sys.argv) > 2 else 'ffa')))
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => { settings.turn = 8; }")
    pg.wait_for_timeout(40000)
    # auf Zugbeginn warten, dann Sicherung + Übernahme im selben Fenster
    pg.wait_for_function("G.phase === 'turn' && G.turnTime > settings.turn - 0.5", timeout=30000)
    r = pg.evaluate('''() => {
      const before = {G: G.turnNo, units: JSON.stringify(units.map(u => [u.x | 0, u.y | 0, u.hp, u.alive, u.team, u.name])), teams: JSON.stringify(teams.map(t => [t.idx, t.ammo.map(a => a === Infinity ? -1 : a), t.cursor, t.units.map(u => units.indexOf(u))])),
        crates: crates.length, mines: mines.length, oils: oils.length, pumps: JSON.stringify(pumps.map(p => [p.x, p.broken, p.oil ? oils.indexOf(p.oil) : -1])), ms: JSON.stringify(G.ms || null), ctf: JSON.stringify(G.ctf || null), round: G.round, sd: G.sd, carves: CARVES.length, mask: mask.reduce((a, v) => a + v, 0)};
      G.teamIdx = (G.teamIdx - 1 + teams.length) % teams.length; G.turnNo--;   // so tun, als wären wir kurz vor startTurn
      NET.backup = JSON.parse(JSON.stringify(makeBackup())); NET.myId = 'x';
      const size = JSON.stringify(NET.backup).length;
      hostTakeover('nobody', 'Niemand'); NET.role = null; NET.inGame = false;
      const after = {G: G.turnNo, units: JSON.stringify(units.map(u => [u.x | 0, u.y | 0, u.hp, u.alive, u.team, u.name])), teams: JSON.stringify(teams.map(t => [t.idx, t.ammo.map(a => a === Infinity ? -1 : a), t.cursor, t.units.map(u => units.indexOf(u))])),
        crates: crates.length, mines: mines.length, oils: oils.length, pumps: JSON.stringify(pumps.map(p => [p.x, p.broken, p.oil ? oils.indexOf(p.oil) : -1])), ms: JSON.stringify(G.ms || null), ctf: JSON.stringify(G.ctf || null), round: G.round, sd: G.sd, carves: CARVES.length, mask: mask.reduce((a, v) => a + v, 0)};
      const diff = Object.keys(before).filter(k => before[k] !== after[k] && k !== 'teams' && k !== 'crates').map(k => k + ': ' + String(before[k]).slice(0, 80) + ' ≠ ' + String(after[k]).slice(0, 80));
      return {size, turn: before.G, diff, teamsSame: before.teams === after.teams, refOk: teams.every(t => t.units.every(u => units.includes(u))), cur: G.cur && G.cur.name};
    }''')
    print(r)
    pg.wait_for_timeout(20000)
    print('weiter:', pg.evaluate("[state, G.turnNo, units.filter(u => u.alive).length]"), errs); b.close()
