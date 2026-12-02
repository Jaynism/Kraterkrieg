import sys, base64
from playwright.sync_api import sync_playwright
from PIL import Image
import io
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 760})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.click('#startBtn'); pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn'", timeout=20000)
    pg.evaluate("() => { dbgSd(%s); G.sdRockT = 999; }" % repr(sys.argv[2])); pg.wait_for_timeout(5200)
    ims = []
    for cy, burst in [(H, 0) for H in [200, 500]] + [(350, 1)]:
        url = pg.evaluate("""([cy, burst]) => { GFX.low = false; cam.x = W / 2 - viewW() / 2; cam.y = cy; if (burst) { eruptBolt.t = 0; projs.push({type: 'lavarock', x: -999, y: -999, vx: 0, vy: 0, r: 1, dmg: 0, age: 0}); }
          let now = performance.now(); for (let i = 0; i < (burst ? 12 : 3); i++) { now += 33; ctx.setTransform(1, 0, 0, 1, 0, 0); drawBackground(now); }
          if (burst) projs = projs.filter(p => p.x !== -999); return cv.toDataURL('image/png'); }""", [cy, burst])
        ims.append(Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))).convert('RGB').resize((640, 380)))
    s = Image.new('RGB', (1920, 380)); [s.paste(im, (640 * i, 0)) for i, im in enumerate(ims)]; s.save('out/volcbg.png'); im0 = Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))); im0.crop((300, 0, 1000, 500)).save('out/volcbg_zoom.png')
    print(errs); b.close()
