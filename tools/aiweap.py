import sys, json
from playwright.sync_api import sync_playwright
f = sys.argv[1]; wid = sys.argv[2]; maps = ['huegel', 'berge', 'gipfel', 'canyon', 'hoehle', 'inseln']; reps = int(sys.argv[3]) if len(sys.argv) > 3 else 2
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    res = []; errs = []
    for mp in maps:
        for r in range(reps):
            pg = b.new_page(viewport={'width': 900, 'height': 600})
            pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
            pg.goto('file://' + f); pg.wait_for_timeout(500)
            pg.click('#btnLocal'); pg.wait_for_timeout(200)
            pg.evaluate(f"() => {{ document.getElementById('tt0').value = 'cpu'; document.getElementById('tt1').value = 'human'; for (let i = 2; i < 4; i++) document.getElementById('tt' + i).value = 'off'; $('optReplay').value = 'off'; $('optMap').value = '{mp}'; $('optCrates').value = '0'; $('optUnlock').value = 'all'; makePreview(); }}")
            pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
            out = pg.evaluate("""(wid) => { state = 'pause'; hideOverlay();
              const inp = {left: false, right: false, up: false, down: false, fireHeld: false, firePressed: false, jump: false, flip: false, switchU: false, prevW: false, nextW: false, weaponNum: -1};
              // bis die CPU dran ist
              for (let i = 0; i < 3000 && !(G.phase === 'turn' && curTeam().cpu); i++) { if (G.phase === 'turn' && !curTeam().cpu) { G.weapon = WI.skip; fire(1); } update(1 / 30, inp); }
              const t = curTeam(); t.ammo = t.ammo.map((a, i) => WEAPONS[i].id === wid || WEAPONS[i].id === 'skip' ? 3 : 0);
              G.ai = {phase: 'think', t: 0.3, plan: null, replanned: true, lastX: 0, stuckT: 0, crateChecked: true, swChecked: true, scouted: true, escTried: true, teleTried: true};
              G.turnTime = 45;
              const hp0 = units.filter(u => u.team !== G.cur.team).reduce((a, u) => a + Math.max(0, u.hp), 0), own0 = units.filter(u => u.team === G.cur.team).reduce((a, u) => a + Math.max(0, u.hp), 0);
              const tn = G.turnNo; let used = null, fired = false; state = 'play';
              for (let i = 0; i < 30 * 70 && G.turnNo === tn && state === 'play'; i++) { update(1 / 30, inp); if (!used && G.fired) used = WEAPONS[G.weapon].id; }
              const hp1 = units.filter(u => u.team !== t.units[0].team).reduce((a, u) => a + Math.max(0, u.hp), 0), own1 = units.filter(u => u.team === t.units[0].team).reduce((a, u) => a + Math.max(0, u.hp), 0);
              return {used, dmg: hp0 - hp1, own: own0 - own1, plan: G.ai && G.ai.plan ? Math.round(G.ai.plan.score) : null}; }""", wid)
            res.append(out); pg.close()
    used = [r for r in res if r['used'] == wid]
    print(f.split('/')[-1], wid, '| benutzt', len(used), '/', len(res), '| Treffer (>0 Schaden)', sum(1 for r in used if r['dmg'] > 0), '| Schaden Σ', sum(r['dmg'] for r in used), '| Eigenschaden Σ', sum(r['own'] for r in used), errs[:2])
    print('   ', [(r['used'], r['dmg'], r['own']) for r in res])
    b.close()
