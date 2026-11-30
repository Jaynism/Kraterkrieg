import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    pg.goto('file://' + sys.argv[1]); pg.wait_for_timeout(700)
    pg.click('#btnLocal'); pg.wait_for_timeout(300)
    pg.select_option('#optMode', 'missions'); pg.wait_for_timeout(200)
    pg.evaluate("() => { document.getElementById('tt2').value = 'cpu'; }")
    pg.click('#startBtn'); pg.wait_for_timeout(1500)
    pg.evaluate("() => { if (G.phase === 'drop') skipDrop(); DBG.freeze = true; G.bannerT = 0; const st = G.ms.t[curTeam().idx]; st.m = {type: 'reach', x: Math.round(G.cur.x + 160), y: Math.round(groundBelow(G.cur.x + 160, G.cur.y - 60) - 12), text: 'Erreiche die ⭐-Markierung', pts: 15}; }")
    pg.wait_for_timeout(800); pg.screenshot(path='out/missions_hud.png')
    b.close()
