import sys
from playwright.sync_api import sync_playwright
from PIL import Image
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1000, 'height': 600})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300); pg.click('#startBtn'); pg.wait_for_timeout(2000)
    times = [0.3, 0.75, 1.6, 2.7, 4.2]
    for kind in ['storm', 'blood', 'blizzard', 'none']:
        pg.evaluate(f"() => {{ if (G.phase === 'drop') skipDrop(); G.sd = false; startSuddenDeath('{kind}'); state = 'pause'; }}")
        shots = []
        for t in times:
            pg.evaluate(f"() => {{ G.sdIntroT = {t}; cam.shake = 0; }}"); pg.wait_for_timeout(120)
            f = f'out/sdi_{kind}_{t}.png'; pg.screenshot(path=f); shots.append(Image.open(f).resize((400, 240)))
        sheet = Image.new('RGB', (400 * len(times), 240))
        for i, im in enumerate(shots): sheet.paste(im, (400 * i, 0))
        sheet.save(f'out/sdi_{kind}.png')
        pg.evaluate("() => { G.sdIntroT = SD_INTRO; state = 'play'; G.sd = false; G.sdKind = ''; }")
    print('errors', errs); b.close()
