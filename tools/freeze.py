# Schnelle Bot-Dauerläufe: sucht Ausnahmen (Spielschleife stirbt) und Phasen, die nie enden
import sys, json
from playwright.sync_api import sync_playwright
GAMES = int(sys.argv[2]) if len(sys.argv) > 2 else 6
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for gi in range(GAMES):
        pg = b.new_page(viewport={'width': 900, 'height': 560})
        errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); wd = []; pg.on('console', lambda m: wd.append(m.text[:600]) if ('Wächter' in m.text or 'abgefangen' in m.text) else None)
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
        pg.click('#btnLocal'); pg.wait_for_timeout(300)
        pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = 'cpu'; document.getElementById('optReplay').value = 'off'; const m = document.getElementById('mapType'); if (m) { m.selectedIndex = %d %% m.options.length; } makePreview(); }" % gi)
        pg.click('#startBtn'); pg.wait_for_timeout(1500)
        sd = ['blood', 'storm', 'blizzard', 'water', 'blood', 'storm'][gi % 6]
        res = pg.evaluate("""(sd) => new Promise(done => {
          const out = {exc: [], stuck: [], turns: 0};
          for (const t of teams) t.ammo = t.ammo.map((a, i) => WEAPONS[i].hidden ? a : (a === Infinity ? a : 5));
          let ph = '', phT = 0, sdOn = false, n = 0;
          const tick = () => {
            for (let i = 0; i < 300; i++) {
              if (state !== 'play') { if (state === 'replay' && REPLAY) endReplay(); if (state !== 'play') break; }
              try { update(1 / 60, EMPTY_INP()); } catch (e) { out.exc.push(String(e && e.stack || e).slice(0, 400)); if (out.exc.length > 5) return done(out); }
              n++;
              const bad = projs.find(p => !isFinite(p.x) || !isFinite(p.y)) || units.find(u => u.alive && (!isFinite(u.x) || !isFinite(u.y)));
              if (bad && !out.nan) { out.nan = {type: bad.type || 'unit ' + bad.name, x: bad.x, y: bad.y, vx: bad.vx, vy: bad.vy, tgt: G.tgt, cam: [cam.x, cam.y], weapon: WEAPONS[G.weapon].id, cur: [G.cur.x, G.cur.y], turn: G.turnNo}; return done(out); }
              if (G.phase !== ph) { ph = G.phase; phT = 0; } else phT += 1 / 60;
              if ((ph === 'settle' && phT > 20) || (ph === 'turn' && phT > 120) || (ph !== 'turn' && ph !== 'settle' && phT > 30)) {
                out.stuck.push({ph, turn: G.turnNo, sdKind: G.sdKind, projs: projs.map(p => JSON.stringify(Object.fromEntries(Object.entries(p).filter(([k]) => k !== 'owner' && k !== 'feared').map(([k, v]) => [k, typeof v === 'number' && !isFinite(v) ? 'NF' + v : v]))).slice(0, 400)),
                  air: units.filter(u => !u.drowned && !u.onGround).map(u => [u.name, u.alive, u.x|0, u.y|0, u.vx|0, u.vy|0, u.hp, !!u.chute, !!u.knocked]),
                  crates: crates.filter(c => !c.onGround || c.boom).map(c => [c.type, c.x|0, c.y|0, c.boom]), mines: mines.filter(m => !m.onGround || m.trig >= 0).map(m => [m.x|0, m.y|0, m.trig]),
                  foes: foes.map(f => f.kind + ' t' + (f.t|0)), quake: G.quakeT, water: [waterY|0, G.waterTarget|0], hp0: units.filter(u => u.alive && !u.drowned && u.hp <= 0).length,
                  sheep: !!G.sheep, drill: G.drillT, borer: G.borerT, flame: G.flameT, retreat: G.retreat, weapon: WEAPONS[G.weapon].id, ai: G.ai && G.ai.phase});
                phT = -1e9;   // nur einmal melden
                return done(out);
              }
            }
            try { render(performance.now()); } catch (e) { out.exc.push('RENDER ' + String(e && e.stack || e).slice(0, 400)); }
            if (!sdOn && G.turnNo > 6) { sdOn = true; G.sd = false; if (sd === 'water') { G.sd = true; } else startSuddenDeath(sd); }
            out.turns = G.turnNo;
            if (state === 'over' || n > 60 * 60 * 25) return done(out);
            setTimeout(tick, 0);
          };
          tick();
        })""", sd)
        res['state'] = pg.evaluate("state")
        print(gi, sd, json.dumps(res)[:1500], 'pageerrors', errs[:3], 'WD', wd[:4])
        pg.close()
    b.close()
