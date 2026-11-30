import sys, base64
from playwright.sync_api import sync_playwright
from PIL import Image
import io
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.select_option('#optMode', 'ctf'); pg.wait_for_timeout(300)
    print('Kartenwert nach Moduswechsel:', pg.evaluate("document.getElementById('optMap').value"), 'sichtbar:', pg.evaluate("[...document.getElementById('optMap').options].filter(o => !o.hidden).map(o => o.value)"))
    ims = []
    for m in ['ctf_burgen', 'ctf_inseln', 'ctf_hoehle']:
        for seed in [11, 22]:
            url = pg.evaluate(f"() => {{ genMap('{m}', 'wiese', 'mittel', {seed}); const c = document.createElement('canvas'); c.width = W / 4; c.height = H / 4; const x = c.getContext('2d'); x.fillStyle = '#8fb8e0'; x.fillRect(0, 0, c.width, c.height); if (MAP.backwall) x.drawImage(bgcv, 0, 0, c.width, c.height); x.drawImage(tcv, 0, 0, c.width, c.height); x.fillStyle = '#1e4f8f'; x.fillRect(0, (H - 80) / 4, c.width, 20); x.fillStyle = 'red'; x.fillRect(CTF_BASE / 4 - 2, 0, 4, 12); x.fillRect((W - CTF_BASE) / 4 - 2, 0, 4, 12); return c.toDataURL(); }}")
            ims.append(Image.open(io.BytesIO(base64.b64decode(url.split(',')[1]))))
    sheet = Image.new('RGB', (ims[0].width * 2 + 10, ims[0].height * 3 + 20), 'white')
    for i, im in enumerate(ims): sheet.paste(im, ((i % 2) * (im.width + 10), (i // 2) * (im.height + 10)))
    sheet.save('out/ctf_maps.png')
    print('errors', errs); b.close()
