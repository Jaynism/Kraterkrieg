import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name, vw, vh in [('phone', 844, 390), ('tablet', 1180, 820), ('portrait', 390, 844)]:
        ctx = b.new_context(viewport={'width': vw, 'height': vh}, device_scale_factor=2, is_mobile=True, has_touch=True)
        pg = ctx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
        pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
        pg.screenshot(path=f'out/mob_{name}_start.png')
        pg.tap('#btnLocal'); pg.wait_for_timeout(400); pg.screenshot(path=f'out/mob_{name}_menu.png')
        pg.evaluate("() => { $('optReplay').value = 'off'; }")
        pg.evaluate("() => $('startBtn').scrollIntoView()"); pg.tap('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000); pg.wait_for_timeout(1500)
        pg.screenshot(path=f'out/mob_{name}_game.png')
        print(name, errs); ctx.close()
    b.close()
