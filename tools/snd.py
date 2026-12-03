import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8141'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1100, 'height': 650}); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('http://localhost:8141/'); pg.wait_for_timeout(500)
    pg.evaluate("""() => { window.__pl = []; const o = sndPlay; sndPlay = (id, x) => { const r = o(id, x); __pl.push(id + (r ? '' : '(-)')); return r; };
      window.__syn = []; for (const k in RAW_SFX) if (k !== 'snd') { const f = RAW_SFX[k]; RAW_SFX[k] = (...a) => { __syn.push(k); return f(...a); }; } }""")
    pg.click('#btnLocal'); pg.wait_for_timeout(2500)
    print('geladen', pg.evaluate("Object.keys(SND.buf).length"), 'kaputt', pg.evaluate("Object.keys(SND.bad)"))
    pg.evaluate("() => { $('optReplay').value = 'off'; }"); pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000); pg.wait_for_timeout(2500)
    print('loops', pg.evaluate("Object.keys(SND.loops)"), 'map', pg.evaluate("[MAP.themeId, MAP.weather, MAP.mood, MAP.type]"))
    pg.evaluate("() => { G.ai = G.ai || {}; }")
    # Bazooka schießen, wenn Mensch am Zug
    for k in range(3):
        if pg.evaluate("!curTeam().cpu"):
            pg.keyboard.down('ArrowLeft'); pg.wait_for_timeout(500); pg.keyboard.up('ArrowLeft')
            pg.keyboard.press('Enter'); pg.wait_for_timeout(800)
            pg.keyboard.down('Space'); pg.wait_for_timeout(500); print('  lädt:', pg.evaluate("Object.keys(SND.loops)")); pg.keyboard.up('Space'); pg.wait_for_timeout(300)
            print('  fliegt:', pg.evaluate("Object.keys(SND.loops)"))
        pg.evaluate("() => { G.turnTime = 0.05; }"); pg.wait_for_timeout(6000)
    pg.evaluate("() => dbgSd ? dbgSd('eruption') : 0"); pg.wait_for_timeout(6000)
    print('SD loops', pg.evaluate("Object.keys(SND.loops)"))
    pl = pg.evaluate("__pl"); syn = pg.evaluate("__syn")
    from collections import Counter
    print('Dateien:', Counter(pl).most_common(40)); print('Synth:', Counter(syn).most_common(20))
    print('errs', errs); b.close()
finally: srv.terminate()
