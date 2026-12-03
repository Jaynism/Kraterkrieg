# Kraterkrieg – Versionen

Schema: **MAJOR.MINOR.PATCH · Build N**
- PATCH: Fehlerbehebung · MINOR: neue Funktion/Inhalt · MAJOR: große Umstellung (z. B. inkompatibles Netzprotokoll)
- Build: laufende Nummer, steigt mit jedem veröffentlichten Stand um 1
- Pflege: `KK_VERSION` und `KK_BUILD_NO` oben im Skript von `kraterkrieg.html` + Eintrag hier. Die Anzeige steht unten
  links im Spiel; der Server prüft weiterhin zusätzlich die Prüfsumme (`KK_BUILD`) und fordert veraltete Seiten zum Neuladen auf.

## 1.4.1 · Build 42 – 03.12.2026
- Lobby heißt jetzt „MEHRSPIELER-LOBBY“ (passend zur Startseite); auf schmalen Bildschirmen kleinere Überschrift.

## 1.4.0 · Build 41 – 03.12.2026
- **Echte Sounds**: 232 OGG-Dateien (181 Kennungen) aus der Soundliste eingebaut – Waffen, Explosionen (3 Größen), Figuren,
  Kisten, Fallen, Oberfläche, Lobby/Chat und alle Sudden-Death-Spektakel samt Intros, Monstern und Reitern.
- Varianten (`_1`, `_2`, …) werden zufällig gewählt, nie zweimal dieselbe hintereinander.
- **Atmosphäre** aus Loops: Welt (9 Welten bzw. Höhle) + Wetter + Tageszeit + Wind (lauter bei starkem Wind), Ufer-Plätschern,
  im Sudden Death „Wasser steigt“ und der Loop des Spektakels; dazu zufällige Ereignisse (ferner Donner bei Regen, Dämonen,
  Sturmböen, Eis, Spinnentrippeln, Vulkanblitze).
- **Dauer-Sounds** solange etwas läuft: Kraft aufladen (Tonhöhe folgt der Kraft), Rakete, Torpedo, Pfeil, Bumerang, Lunte,
  Bohrmine, Flammenwerfer, Presslufthammer, Bohrer, Feuer, Super-Schaf, Kistenfallschirm, Öl, Ritter, Reiter, Stein-Aal, Rutschen.
- Neu vertont: Treffer, Röntgen, Mine scharf, Hülsen, Kisten-Explosion, letzte 5 Sekunden + Zeit um, Windwechsel, Wasserstufe,
  1-LP-Sting, Netz entsteht, Unentschieden, Spielstart, Replay/Zeitlupe, Lobby betreten/verlassen, Verbindung weg, Menü-Klick/-Hover.
- Pause dämpft den Ton (Tiefpass). Lautstärke wie gehabt über „Effekte“; Stimmen bleiben synthetisch (noch keine Dateien).
- Ohne Server (Datei direkt geöffnet) oder solange eine Datei noch lädt, spielt der bisherige Synth-Ton.
- Kurze Effekte und Waffen-Loops werden nach dem ersten Klick im Hintergrund geladen, Atmosphären erst bei Bedarf.
- Docker: nur OGG-Dateien ins Image (`.dockerignore` schließt WAV/MP3 in `sounds/` aus).

## 1.3.3 · Build 40 – 03.12.2026
- Startseite aktualisiert: Merkmale als Leiste (2–8 Teams, über 30 Waffen, zerstörbares Gelände, 6 Sudden-Death-Spektakel,
  CPU-Gegner); „Lokal spielen“ = an einem Gerät/Hot-Seat; „LAN-Mehrspieler“ heißt jetzt „Mehrspieler“ (eigene Geräte, Räume, Chat);
  Serverhinweis „🟢 Mit dem Server verbunden“; auf Touch-Geräten Hinweis „Gerät quer halten“. Auf niedrigen Bildschirmen kompakter.

## 1.3.2 · Build 39 – 03.12.2026
- Mobile: Waffen-Knopf 🎒 sitzt jetzt oben rechts unter Ton/Pause statt über dem Salto-Knopf; 💬 Chat (LAN) darunter.

## 1.3.1 · Build 38 – 03.12.2026
- Eigenes **Favicon** (Explosion über einem Krater): `favicon.ico` (16/32/48 px), `icons/favicon.svg`, Apple-Touch-Icon,
  App-Icons 192/512 (auch „maskable“) und `manifest.webmanifest` – auf Telefon/Tablet „Zum Startbildschirm hinzufügen“
  startet das Spiel im Vollbild-Querformat. Server liefert die Dateien aus (ein Tag Cache); Dockerfile kopiert sie mit.

## 1.3.0 · Build 37 – 03.12.2026
- **Mobile Version** für Tablet und Telefon: Touch-Knöpfe im Spiel (Steuerkreuz ◀ ▶ laufen / ▲ ▼ zielen, großer 🔥 = halten für
  Kraft und loslassen zum Schießen, ⤴ Sprung, ↶ Salto, 🔄 Figur wechseln, 🎒 Waffenleiste, 💬 Chat im LAN).
- Spielfeld: ein Finger ziehen = Kamera schieben, zwei Finger = zoomen, kurz tippen = Ziel setzen bzw. Waffe wählen.
- Knöpfe erscheinen nur, wenn man selbst am Zug ist; Teamleisten wandern auf Touch-Geräten nach oben links.
- Hochformat zeigt „Bitte quer halten“; beim Spielstart wird auf Touch-Geräten Vollbild + Querformat angefordert.
- Kein Zoomen/Scrollen der Seite mehr per Geste; Menüs auf niedrigen Bildschirmen kompakter. Am PC ändert sich nichts.

## 1.2.0 · Build 36 – 03.12.2026
- Lautstärke getrennt für **Musik**, **Stimmen** und **Effekte**: Klick auf 🔊 öffnet die Regler (0–100 %, gespeichert im
  Browser), dazu „Alles stumm“; Taste M schaltet weiterhin alles stumm. Hörprobe beim Loslassen des Reglers.
- Ordnerstruktur für die kommenden Sounddateien (`sounds/…`, siehe `sounds/README.md`); der Server liefert
  `/sounds/…/<name>.ogg|mp3|wav` aus (ein Tag zwischengespeichert, dann Prüfung per ETag).

## 1.1.2 · Build 35 – 03.12.2026
- „Alle auf 1 LP + Wasser“ gilt jetzt bei jedem Sudden-Death-Spektakel (vorher nicht bei Gewitter, Blutregen,
  Vulkanausbruch, Die Tiefe erwacht und Spinnenwald). Der Hinweis „Alle Figuren haben nur noch 1 LP!“ erscheint in jeder Eröffnung.

## 1.1.1 · Build 34 – 03.12.2026
- Musik wird ein Jahr im Browser zwischengespeichert (`Cache-Control: immutable`) und hat eine Prüfmarke (ETag → 304);
  Dateiname mit Versionsnummer (`music/menu-wildcanyon-1.mp3`) – ein neuer Track bekommt einen neuen Namen.
- Server liefert beliebige `/music/<name>.mp3` (nur Kleinbuchstaben, Ziffern, `-`, `_`).

## 1.1.0 · Build 33 – 03.12.2026
- Menümusik „Wild Canyon“ (damals `music/menu.mp3`, 128 kbit/s, 3:23, Schleife): spielt in Startmenü, Lobby, Einstellungen,
  Waffen- und Tastenmenü sowie im Impressum, blendet beim Spielstart aus und danach wieder ein; folgt der Stummtaste (M)
  und der Panik-Taste. Startet nach dem ersten Klick/Tastendruck (Autoplay-Sperre der Browser).
- Server liefert `/music/menu.mp3` aus (mit Range-Anfragen für Safari/iOS).

## 1.0.0 · Build 32 – 03.12.2026
Erste versionierte Fassung (Stand nach dem Online-Gang): Versionsanzeige unten links, Impressum & Datenschutz,
LAN-Steuerungsfehler der Gäste behoben, Server ohne Protokolldateien. Bisheriger Funktionsumfang siehe UEBERGABE.md (Teil 1–67).
