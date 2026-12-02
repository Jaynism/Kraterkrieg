import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 650})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300])); pg.on('console', lambda m: errs.append(m.text[:200]) if 'Fehler' in m.text else None)
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'cpu' : 'off'; $('optReplay').value = 'off'; $('optTurn').value = '20'; makePreview(); }")
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => { dbgSd('spider'); window.__stuck = 0; window.__sp = 0; setInterval(() => { __stuck = Math.max(__stuck, units.filter(u => u.webbed).length); if (foes.some(f => f.kind === 'spider')) __sp++; }, 200); }")
    t0 = pg.evaluate("G.turnNo")
    pg.wait_for_timeout(90000)
    print('Züge', pg.evaluate("G.turnNo") - t0, '| Netze', pg.evaluate("webs.length"), '| max. gleichzeitig festhängend', pg.evaluate("__stuck"), '| Spinne aktiv (Ticks)', pg.evaluate("__sp"), '| Zustand', pg.evaluate("[state, G.phase]"), '| lebend', pg.evaluate("units.filter(u => u.alive).length"))
    print(errs[:5]); b.close()
