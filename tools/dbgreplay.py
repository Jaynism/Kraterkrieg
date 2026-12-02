import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1200, 'height': 750})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(800)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.evaluate("() => { for (let i = 0; i < 4; i++) document.getElementById('tt' + i).value = i < 2 ? 'human' : 'off'; document.getElementById('optReplay').value = 'kills'; makePreview(); }")
    pg.click('#startBtn')
    pg.wait_for_function("typeof G !== 'undefined' && G.phase === 'turn' && G.cur && G.cur.onGround", timeout=20000)
    def kill():
        pg.evaluate("() => { G.turnTime = 99; const u = G.cur, v = units.find(o => o.alive && o.team !== u.team); v.hp = 5; v.x = u.x + u.facing * 60; v.y = u.y; v.onGround = false; u.aim = 0.05; selectWeapon(WI.bazooka); fire(0.5); }")
        for k in range(60):
            pg.wait_for_timeout(250)
            st = pg.evaluate("state")
            if st == 'replay': return 'Replay'
            if pg.evaluate("G.phase === 'turn' && !G.fired && G.turnTime > settings.turn - 1"): return 'kein Replay'
        return 'timeout'
    print('ohne Debug:', kill())
    pg.wait_for_function("state === 'play' && G.phase === 'turn'", timeout=30000)
    pg.keyboard.press('F2'); pg.wait_for_timeout(200)
    pg.click('#dbg button[data-flag="noReplay"]'); pg.wait_for_timeout(100)
    print('Knopf aktiv:', pg.evaluate("document.querySelector('#dbg button[data-flag=\"noReplay\"]').classList.contains('on')"))
    pg.screenshot(path='out/dbg_panel.png')
    pg.keyboard.press('F2')
    print('mit Debug „Replays aus“ (Fenster zu):', kill())
    print(errs); b.close()
