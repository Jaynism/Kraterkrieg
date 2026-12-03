import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8142'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1100, 'height': 650}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('http://localhost:8142/'); pg.wait_for_timeout(400)
    pg.evaluate("() => { window.__pl = []; const o = sndPlay; sndPlay = (id, x) => { const r = o(id, x); __pl.push(id + (r ? '' : '(-)')); return r; }; }")
    pg.click('#btnLocal'); pg.wait_for_timeout(3000)
    pg.evaluate("() => { $('optReplay').value = 'off'; }"); pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && !curTeam().cpu", timeout=30000); pg.wait_for_timeout(800)
    res = {}
    for wid, wait in [('bazooka', 500), ('homing', 600)]:
        pg.evaluate(f"""() => {{ G.phase = 'turn'; G.fired = false; G.canFire = true; G.retreat = -1; G.turnTime = 40; const t = curTeam(); const i = WEAPONS.findIndex(w => w.id === '{wid}'); t.ammo[i] = 5; G.weapon = i; G.cur.aim = 1.3; G.homeTgt = {{x: G.cur.x + 300, y: G.cur.y - 200}}; fire(0.9); }}""")
        pg.wait_for_timeout(wait)
        print(wid, pg.evaluate("[projs.map(p => p.type), !!SND.buf['waffe_rakete_flug_loop_1'], SND.bad['waffe_rakete_flug_loop'], JSON.stringify(Object.keys(audioWanted()))]"))
        res[wid] = pg.evaluate("Object.keys(SND.loops).filter(k => !k.startsWith('atmo') && SND.loops[k].v > 0.01)")
        pg.wait_for_timeout(2500)
    for k, v in res.items(): print(k, v)
    from collections import Counter
    print(Counter(pg.evaluate("__pl")).most_common(50))
    print('errs', errs); b.close()
finally: srv.terminate()
