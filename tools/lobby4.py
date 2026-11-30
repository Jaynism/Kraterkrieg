import sys, subprocess, time
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8091'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
time.sleep(1.0); url = 'http://localhost:8091/'
def view(pg):
    return pg.evaluate("""() => ({members: document.querySelector('#roomBar .members')?.textContent.trim(),
      slots: [...document.querySelectorAll('#roomSlots .team')].map(r => (r.querySelector('.who')?.textContent || r.querySelector('.slotCtl select')?.value || r.querySelector('.slotCtl button')?.textContent || '').trim()),
      state: NET.room && NET.room.slots.map(s => s.type + ':' + (s.playerName || '')).join(' | ')})""")
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome')
    errs = []
    P = []
    for i, n in enumerate(['Hosti', 'Anna', 'Ben', 'Cleo']):
        pg = b.new_page(viewport={'width': 1000, 'height': 700}); pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.goto(url); pg.wait_for_timeout(600); pg.click('#btnLan'); pg.fill('#netName', n); pg.wait_for_timeout(400)
        if i == 0: pg.fill('#newRoomName', 'Test'); pg.click('#createRoomBtn')
        else: pg.click('.roomItem button')
        pg.wait_for_timeout(700)
        P.append(pg)
    # Anna klickt "Hier spielen" ist schon zugewiesen; Host stellt Slot 3 auf offen über das Dropdown
    H = P[0]
    sel = [e for e in H.query_selector_all('#roomSlots .slotCtl select') if e.is_visible()]
    print('host selects', len(sel))
    sel[-1].select_option('open'); H.wait_for_timeout(600)
    # Ben/Cleo klicken "Hier spielen"
    for pg in P[2:]:
        btn = pg.query_selector('#roomSlots .slotCtl button')
        if btn and 'Hier' in btn.text_content(): btn.click(); pg.wait_for_timeout(600)
    H.wait_for_timeout(800)
    for n, pg in zip(['Hosti', 'Anna', 'Ben', 'Cleo'], P): print(n, view(pg))
    # Cleo gibt Platz frei -> Zuschauerin; Host stellt Slot auf CPU, dann weist er Cleo per Dropdown zu
    c = P[3]; xb = [b for b in c.query_selector_all('#roomSlots .slotCtl button') if b.text_content() == '✕']
    if xb: xb[0].click(); c.wait_for_timeout(700)
    print('Cleo frei:', view(H)['members'])
    sels = [e for e in H.query_selector_all('#roomSlots .slotCtl select') if e.is_visible()]; s0 = sels[0]; s0.click(); s0.select_option(index=[o.get_attribute('value') for o in s0.query_selector_all('option')].index([o.get_attribute('value') for o in s0.query_selector_all('option') if o.get_attribute('value').startswith('p:')][0]))
    H.wait_for_timeout(800)
    for n, pg in zip(['Hosti', 'Anna', 'Ben', 'Cleo'], P): print(n, view(pg))
    H.click('#startBtn'); H.wait_for_timeout(4000)
    for n, pg in zip(['Hosti', 'Anna', 'Ben', 'Cleo'], P): print(n, 'state', pg.evaluate("[state, NET.inGame, NET.snaps ? NET.snaps.length : -1, units.length]"))
    print('errors', errs); b.close()
finally:
    srv.terminate()
