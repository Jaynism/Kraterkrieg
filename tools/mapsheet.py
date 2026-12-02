import sys, base64, json
from playwright.sync_api import sync_playwright
combos = json.loads(sys.argv[2])
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 800, 'height': 500})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    for k, (t, th, seed) in enumerate(combos):
        url = pg.evaluate(f'''() => {{ genMap({json.dumps(t)}, {json.dumps(th)}, 'mittel', {seed});
          const c = document.createElement('canvas'); c.width = W / 2; c.height = H / 2; const x = c.getContext('2d');
          const g = x.createLinearGradient(0, 0, 0, c.height); MAP.theme.sky.forEach((col, i) => g.addColorStop(i / (MAP.theme.sky.length - 1), col));
          x.fillStyle = g; x.fillRect(0, 0, c.width, c.height);
          x.fillStyle = MAP.theme.liquid[0]; x.fillRect(0, (H - 80) / 2, c.width, 40);
          x.drawImage(tcv, 0, 0, c.width, c.height);
          x.fillStyle = '#fff'; x.font = 'bold 22px sans-serif'; x.fillText(MAP.type + ' · ' + MAP.themeId, 12, 28);
          return c.toDataURL(); }}''')
        open(f'out/map{k}.png', 'wb').write(base64.b64decode(url.split(',')[1]))
    print(errs); b.close()
