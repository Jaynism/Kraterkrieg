import sys, subprocess, time, shutil, os
from playwright.sync_api import sync_playwright
srv = subprocess.Popen(['node', sys.argv[1] + '/server.js', '8110'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT); time.sleep(1)
os.makedirs(sys.argv[1] + '/sounds/effekte/waffen', exist_ok=True); open(sys.argv[1] + '/sounds/effekte/waffen/test_1.ogg', 'wb').write(b'OggS' + b'0' * 100)
try:
  with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--autoplay-policy=no-user-gesture-required'])
    pg = b.new_page(viewport={'width': 1100, 'height': 700})
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:200]))
    pg.goto('http://localhost:8110/'); pg.wait_for_timeout(800); pg.mouse.click(500, 650); pg.wait_for_timeout(1500)
    pg.click('#muteBtn'); pg.wait_for_timeout(300); pg.screenshot(path='out/vol.png', clip={'x': 800, 'y': 0, 'width': 300, 'height': 230})
    print('Panel offen:', pg.evaluate("!volPanel.classList.contains('hidden')"))
    pg.evaluate("() => { const r = $('volMusic'); r.value = 25; r.oninput(); const s = $('volSfx'); s.value = 50; s.oninput(); const v = $('volVoice'); v.value = 0; v.oninput(); }"); pg.wait_for_timeout(1500)
    print('Musik-Lautstärke', pg.evaluate("+MUSIC.el.volume.toFixed(2)"), '| Effekt-Bus', pg.evaluate("+SFXBUS.gain.value.toFixed(2)"), '| Stimmen-Bus', pg.evaluate("+VOXBUS.gain.value.toFixed(2)"))
    pg.reload(); pg.wait_for_timeout(800); print('nach Neuladen gespeichert:', pg.evaluate("JSON.stringify(VOL)"), pg.evaluate("$('volMusicV').textContent"))
    pg.mouse.click(500, 650); pg.wait_for_timeout(200); pg.click('#muteBtn'); pg.wait_for_timeout(200); pg.click('#volMute'); pg.wait_for_timeout(1500); print('Alles stumm:', pg.evaluate("[muted, +MUSIC.el.volume.toFixed(2), $('muteBtn').textContent]"))
    pg.mouse.click(300, 300); pg.wait_for_timeout(200); print('Klick daneben schließt:', pg.evaluate("volPanel.classList.contains('hidden')"))
    pg.keyboard.press('m'); pg.wait_for_timeout(200); print('Taste M wieder an:', pg.evaluate("muted"))
    print('Sound-Datei:', pg.evaluate("fetch('/sounds/effekte/waffen/test_1.ogg').then(r => [r.status, r.headers.get('content-type'), r.headers.get('cache-control')])"), pg.evaluate("fetch('/sounds/../server.js').then(r => r.status)"))
    print(errs); b.close()
finally:
  srv.terminate(); os.remove(sys.argv[1] + '/sounds/effekte/waffen/test_1.ogg')
