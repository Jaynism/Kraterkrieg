import sys, json
from playwright.sync_api import sync_playwright
files = sys.argv[1:3]; maps = ['huegel', 'berge', 'gipfel', 'canyon', 'hoehle', 'inseln']; seeds = int(sys.argv[3]) if len(sys.argv) > 3 else 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for f in files:
        tot = {'turns': 0, 'dmg': 0, 'bad': 0, 'skip': 0, 'moves': 0, 'drown': 0}; errs = []
        for mp in maps:
            for sd in range(seeds):
                pg = b.new_page(viewport={'width': 900, 'height': 600})
                pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
                pg.goto('file://' + f); pg.wait_for_timeout(500)
                pg.click('#btnLocal'); pg.wait_for_timeout(200)
                pg.evaluate(f"() => {{ for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'cpu' : 'off'; $('optReplay').value = 'off'; $('optMap').value = '{mp}'; $('optCrates').value = '0'; makePreview(); }}")
                pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
                r = pg.evaluate("""() => { state = 'pause'; hideOverlay(); window.__skip = 0; window.__mv = 0; const of = fire; fire = (pw) => { if (WEAPONS[G.weapon].id === 'skip') __skip++; return of(pw); };
                  const inp = {left: false, right: false, up: false, down: false, fireHeld: false, firePressed: false, jump: false, flip: false, switchU: false, prevW: false, nextW: false, weaponNum: -1};
                  const t0 = G.turnNo; let lastT = -1, x0 = 0;
                  state = 'play';
                  for (let i = 0; i < 30 * 60 * 14 && state === 'play' && G.turnNo - t0 < 24; i++) {
                    if (G.turnNo !== lastT && G.phase === 'turn' && G.cur) { lastT = G.turnNo; x0 = G.cur.x; }
                    const was = G.phase === 'turn' && G.cur ? G.cur : null;
                    update(1 / 30, inp);
                    if (was && G.phase !== 'turn' && Math.abs(was.x - x0) > 20) { __mv++; x0 = 1e9; }
                  }
                  let dmg = 0, bad = 0; for (const u of units) { const s = stOf(u); dmg += s.dmg; bad += s.friendly + s.self; }
                  return {turns: G.turnNo - t0, dmg, bad, skip: __skip, moves: __mv, drown: units.filter(u => u.drowned && !u.eaten).length}; }""")
                for k in tot: tot[k] += r[k]
                pg.close()
        print(f.split('/')[-1], json.dumps(tot), '| Schaden/Zug %.1f | Eigenschaden/Zug %.1f | Aussetzen %.0f %% | Stellungswechsel %d' % (tot['dmg'] / max(1, tot['turns']), tot['bad'] / max(1, tot['turns']), 100 * tot['skip'] / max(1, tot['turns']), tot['moves']), errs[:3])
    b.close()
