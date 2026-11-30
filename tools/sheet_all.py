import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1500, 'height': 900})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300); pg.click('#startBtn'); pg.wait_for_timeout(1500)
    pg.evaluate("""(mode) => {
      state = 'pause';
      const kinds = Object.keys(SPECIES), base = units[0];
      window.render = (now) => {
        ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.fillStyle = '#9cc3e6'; ctx.fillRect(0, 0, cv.width, cv.height);
        const keep = {...base}, gc = G.cur; G.cur = null; const sp0 = TEAMSP[0];
        kinds.forEach((k, i) => {
          TEAMSP[0] = k;
          for (let j = 0; j < 3; j++) {
            Object.assign(base, {facing: j === 1 ? -1 : 1, walkingT: 0, happyT: 0, fearT: 0, hurtT: 0, hopT: 0, landT: 0, onGround: true, seed: i * 3.17 + j * 1.31 + 0.2, _noLabel: true});
            if (j === 2 && k === 'delfin') { base.walkingT = 0.1; base.anim = 0.17; }
            const col = i % 8, row = Math.floor(i / 8), x = 60 + col * 180 + j * 52, y = 110 + row * 230;
            ctx.setTransform(2.6, 0, 0, 2.6, x, y); base.x = 0; base.y = 0; drawUnit(base, now);
          }
          ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = 'bold 14px system-ui'; ctx.fillStyle = '#0f172a'; ctx.textAlign = 'center';
          ctx.fillText(SPECIES[k].emoji + ' ' + SPECIES[k].name, 112 + (i % 8) * 180, 175 + Math.floor(i / 8) * 230);
        });
        // alle Hüte
        HATS.forEach((h, i) => { ctx.setTransform(3, 0, 0, 3, 70 + i * 115, 690); drawHat(h, 0, 0, 1, HAT_COLS[i % 8], now / 1000); ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.font = '12px system-ui'; ctx.fillStyle = '#0f172a'; ctx.fillText(h, 70 + i * 115, 730); });
        Object.assign(base, keep); G.cur = gc; TEAMSP[0] = sp0;
      };
    }""", 0)
    pg.wait_for_timeout(500); pg.screenshot(path='out/all_species_hats.png')
    print('errors', errs); b.close()
