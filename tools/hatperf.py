import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1280, 'height': 800})
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.click('#moreTeams')
    pg.evaluate("() => { const sp = ['kobold','pinguin','frosch','roboter','pilz','delfin','schnecke','hoernchen']; for (let i = 0; i < 8; i++) { document.getElementById('tt' + i).value = 'cpu'; document.getElementById('ts' + i).value = sp[i]; } document.getElementById('optUnits').value = '4'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(2000)
    print(pg.evaluate("""() => { state = 'pause'; zoom = 0.6; cam.x = 0; cam.y = H - viewH();
      const t = []; for (let k = 0; k < 2; k++) { const t0 = performance.now(); for (let i = 0; i < 20; i++) for (const u of units) drawUnit(u, performance.now()); t.push((performance.now() - t0) / 20); }
      const keep = HATS.slice(); window.hatOf = () => null; const t1 = performance.now(); for (let i = 0; i < 20; i++) for (const u of units) drawUnit(u, performance.now());
      return {units: units.length, msMitHut: t[1].toFixed(2), msOhneHut: ((performance.now() - t1) / 20).toFixed(2)}; }"""))
    b.close()
