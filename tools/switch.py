import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { document.getElementById('tt0').value = 'human'; document.getElementById('tt1').value = 'human'; document.getElementById('tt2').value = 'off'; document.getElementById('optReplay').value = 'off'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    st = lambda: pg.evaluate("[G.cur.name, curTeam().ammo[WI.switch], G.switchOpen, G.teamIdx]")
    pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); DBG.freeze = true; }"); pg.wait_for_timeout(400)
    print('Start', st())
    pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('Tab 1', st())
    pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('Tab 2 (frei)', st())
    pg.keyboard.down('ArrowRight'); pg.wait_for_timeout(300); pg.keyboard.up('ArrowRight'); pg.wait_for_timeout(200)
    n0 = st()[0]; pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('nach Laufen Tab', st(), 'gleich' if st()[0] == n0 else 'GEWECHSELT')
    # nächster Zug desselben Teams: über Waffenleiste wählen + Leertaste
    ti = pg.evaluate("G.teamIdx")
    for k in range(2):
        pg.evaluate("() => { G.phase = 'settle'; G.settleT = 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(300)
    print('wieder dran', pg.evaluate("G.teamIdx") == ti, st())
    pg.evaluate("() => selectWeapon(WI.switch)"); pg.wait_for_timeout(100); pg.screenshot(path='out/switch_bar.png')
    pg.keyboard.press('Space'); pg.wait_for_timeout(200); print('Leertaste mit 🔄', st(), 'Waffe danach', pg.evaluate("WEAPONS[G.weapon].id"))
    for k in range(2):
        pg.evaluate("() => { G.phase = 'settle'; G.settleT = 1; }"); pg.wait_for_timeout(1500)
        pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); }"); pg.wait_for_timeout(300)
    n0 = st()[0]; pg.keyboard.press('Tab'); pg.wait_for_timeout(200); print('keine Ladung mehr', st(), 'gleich' if st()[0] == n0 else 'GEWECHSELT', pg.evaluate("texts.map(t => t.text).filter(t => t.includes('🔄'))"))
    print('errors', errs); b.close()
