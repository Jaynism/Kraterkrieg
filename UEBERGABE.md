# Kraterkrieg – Projektübergabe

Stand: 17.11.2026. Diese Datei fasst zusammen, was bisher gebaut wurde, damit man in einem neuen Chat mit Claude direkt weitermachen kann.

## Was ist das?

Ein rundenbasiertes Artillerie-Spiel im Browser (Genre wie „Worms“, aber mit eigenen Figuren und eigenem Namen) für 2–8 Teams (Affen, Katzen, Enten, Igel, Hörnchen, Dinos, Ziegen, Füchse, Adler). Läuft lokal an einem Rechner (Hot-Seat + CPU-Gegner) oder im LAN über einen kleinen Node-Server.

## Dateien

| Datei | Inhalt |
|---|---|
| `kraterkrieg.html` | Das komplette Spiel in einer Datei (HTML + CSS + JS, ca. 3.400 Zeilen, keine Bibliotheken) |
| `server.js` | LAN-Server ohne Abhängigkeiten (Node ≥ 16): liefert das Spiel aus, eigener WebSocket, Räume, Chat, Relay |
| `start-server.bat` / `.sh` | Startskripte |
| `LIESMICH.txt` | Kurzanleitung für Spieler |

Lokal: `kraterkrieg.html` per Doppelklick. LAN: `node server.js [port]` (Standard 8080), dann die angezeigte Adresse öffnen.

## Features (alles umgesetzt und getestet)

- **Gelände:** zerstörbar (Pixel-Maske `mask` + Canvas `tcv`), 5 Kartentypen (Hügelland, Gebirge, Inselgruppe, Höhle, Schwebende Inseln), 5 Welten (Wiese, Wüste, Winter, Vulkan mit Lava, Mond mit wenig Schwerkraft), 3 Größen, feste Deko (Bäume, Kakteen …), Vorschau im Menü. Karten sind **per Seed reproduzierbar** (`genMap(type, theme, size, seed)` ersetzt intern `Math.random` durch `mulberry32`).
- **Figuren:** 4 Tierarten mit eigenem Look, Mimik (Blinzeln, Angst, Jubel, X-Augen), Animationen (Atmen, Laufen, Squash & Stretch, Drehen im Flug), synthetische Stimmen je Tierart (WebAudio), Stirnband in Teamfarbe, Lebensbalken.
- **18 Waffen:** Bazooka, Granate, Splittergranate, Schrotflinte, Baseballschläger, Dynamit, Super-Schaf (lenkbar), Luftschlag, Teleporter, Aussetzen, Ninja-Seil (mit Wickeln um Kanten, Waffen am Seil abwerfbar), Landmine, Mörser, Brandflasche, Lenkrakete, Presslufthammer, Erdbeben, Megabombe. Freischaltung nach Runden (`delay`), seltene nur aus Kisten.
- **Regeln:** Wind, Fallschaden, Wasser/Lava, Rückzugszeit, Versorgungskisten am Fallschirm (überspringbar), Sudden Death (Wasser steigt / alle auf 1 LP), Kill-Replays mit Zeitlupe (Kamera folgt dem Opfer).
- **CPU-Gegner:** simulieren tausende Schüsse (`planShot`, `simShot`), nutzen fast alle Waffen, 3 Stärken.
- **LAN-Mehrspieler:** Lobby mit Liste aller aktiven Räume, Räume mit Namen, 4 Plätze (Spieler/CPU/offen/aus), synchronisierte Einstellungen, Zuschauer, Raum-Chat (im Spiel Taste T), Bot übernimmt bei Verbindungsabbruch.
- **Steuerung:** Tastatur, Maus, Gamepad. Pause (P/Esc/Knopf), Vollbild (F), Ton (M), Grafikstufe (auto/hoch/schnell).

## Änderungen vom 17.11.2026 (zweiter Chat)

- **Rollen/Ausrutschen nach Treffern:** Wer von Explosion, Schläger, Schrotflinte oder Erdbeben getroffen wird, bekommt `u.slide = true`. Beim Aufprall ruft `physUnit()` dann `slideContact()` statt `land()` auf: harte Aufpralle werden zu kleinen Hüpfern (Rollen, Drehung über `spin`), danach gleitet die Figur mit Reibung (`SLIDE_FRICTION`) und Hangabtrieb weiter, bis sie still liegt. Fallschaden zählt nur beim ersten Aufprall (`fallDamage()`). Umgeworfene Figuren rollen, aufrechte rutschen schräg (`u.sliding`, auch im Netz über `UB`).
- **Steinehüpfen:** `trySkip()` in `physUnit()`. Flach (vy < 0,75·|vx|) und schnell (|vx| ≥ 210) aufs Wasser treffende Figuren springen ab, maximal 5-mal, mit kleinem Platscher und Text.
- **Sofortige Explosion bei 0 LP:** `checkDeaths()` läuft in jedem Frame von `update()`. Figuren mit 0 LP explodieren sofort, auch in der Luft, inklusive Kettenreaktionen. Die alte verzögerte Todesphase im `settle`-Block ist entfernt.
- **Presslufthammer stoppbar:** Während des Bohrens beendet Leertaste/Feuer oder Enter das Bohren (ab 0,2 s nach Start, `G.drillAge`). Danach gibt es wie gewohnt 1,5 s Rückzug.
- **LP-Anzeige mit Bonus-LP:** Figuren-Balken und Teamleiste laufen nicht mehr über. Bonus-LP über dem Startwert erscheinen als zweite Lage im Balken: hellblau bei der Figur, weißer Streifen in der Teamleiste.

## Änderungen vom 17.11.2026, Teil 2

- **Kiste + geschleuderte Figur:** In `updateCrates()`: Eine Figur mit `u.slide`, die mit mehr als 140 px/s in eine Kiste fliegt oder rutscht, sammelt sie nicht ein. Die Kiste explodiert dann (`c.boom`, Text „Kawumm!“).
- **Untergehen:** Beim Ertrinken wird `u.sinkT` gestartet und in `update()` hochgezählt; das Feld ist auch in `UF` und wird damit übers Netz übertragen. `drawSinking()` zeichnet die Figur in zwei Phasen: erst zappelt sie mit X-Augen an der Oberfläche, dann versinkt sie mit winkender Hand und verblasst (`SINK_T` = 2,8 s). `sinkFx()` erzeugt die Blasen lokal, also auch bei Netz-Zuschauern.
- **Zoom:** Der Gesamtzoom ist `zoom` = Grundzoom aus der Fensterhöhe × `ZOOM_USER`. Bedienung: Mausrad (zoomt auf den Mauszeiger), `+`/`−` (auch Ziffernblock), `Z` setzt zurück. Grenzen stehen in `zoomLimits()`: herausgezoomt bis die ganze Karte sichtbar ist, hineingezoomt bis 2,4-fach. Jeder Rechner zoomt für sich, auch im LAN.
- **Neue Kistenfallen:** Fallenkisten bekommen `c.trap` aus `TRAPS` = `boom`, `tentacle`, `fire`, `catlady`, `knight`, jede gleich wahrscheinlich. `triggerTrap()` → `startTrap(kind, x, bodenY, dir)`. Laufende Fallen stehen im Array `foes`, werden von `stepFoes()` bewegt und von `drawFoe()` gezeichnet. `settled()` wartet, bis `foes` leer ist.
  - *Tentakel-Monster:* Wer direkt am Kopf steht, wird gebissen (10 LP, starker Stoß nach oben und weg, Abfrage über eine Ellipse um den Kopf in `stepTentacle()`). Das Monster gräbt beim Auftauchen keine Grube mehr, damit gebissene Figuren nicht zurück ins Maul rollen. Dazu kommen 6 peitschende Arme mit je rund 175 px Reichweite, 6,5 s lang. Jeder Treffer kostet 10 LP; dieselbe Figur kann frühestens nach 0,7 s wieder getroffen werden. Die Arme werden in `tentArm()` allein aus der Zeit berechnet, damit LAN-Clients und Replays dasselbe zeichnen.
  - *Flammenmeer:* Explosion plus 48 Flammen. Diese Flammen graben höchstens ein kleines Loch (`shallow`), damit keine senkrechten Schächte entstehen.
  - *Verrückte Katzenlady:* wirft 7 explosive Katzen (Projektiltyp `kitty`: hüpft, Zündzeit 2–3,2 s, 24 Schaden) auf Figuren in ihrer Nähe und verschwindet danach in einer Rauchwolke.
  - *Ritter:* reitet von der Kiste aus in die Richtung, aus der die Figur gekommen ist, also zuerst durch die Figur hindurch. Er zieht eine gerade, waagrechte Bahn durch Gelände und Luft und gräbt dabei einen Tunnel. Getroffene Figuren verlieren 25 LP, werden 0,4 s mitgeschoben und dann weggeschleudert. Kisten und Minen auf seinem Weg gehen hoch.
  - Netz: `foes` steht im Snapshot unter `f` und wird beim Client interpoliert; das neue Projektilfeld `col` (Katzenfarbe) ist in `PK`. Replays zeichnen `foes` pro Frame mit auf. Kill-Replays zeigen höchstens die letzten ~8 s, damit lange Fallen-Szenen nicht ewig dauern.
- **Debug-Modus (F2):** Ein Panel links oben, das nur lokal oder beim Host funktioniert. Damit kann man:
  - jede Falle als Kiste vor die Figur legen oder sofort auslösen
  - ❤️-, ❓- und Zufallsfallen-Kisten erzeugen
  - LP ändern, die Figur wegschleudern, Steinehüpfen testen (gräbt notfalls einen Wasserkanal) oder sie per Klick teleportieren
  - alle Waffen mit unbegrenzter Munition freischalten, den Zug beenden, die Zugzeit anhalten, Zeitlupe einschalten
  - Wind und Wasserstand ändern
  
  Unten im Panel stehen Live-Infos. Code: Abschnitt „Debug-Modus“, Objekt `DBG`.

## Grafikstil (17.11.2026, Teil 3)

Figuren, Fallen, Kisten, Flammen und Grabstein sind im Comic-Stil gezeichnet, angelehnt an Serien wie *Final Space*. Übernommen ist nur der Stil, keine Figuren aus der Serie.
- **Stilmittel:** einheitliche dunkle Kontur (`INK`), Flächenfarbe mit harter Schattensichel (Cel-Shading) über `cel(path, base, shade, ox, oy, lw)`, große Augen mit Lidern (`comicEye`, Stimmungen `normal`/`angry`/`worried`/`happy`/`blink`/`dead`).
- **Proportionen:** großer Kopf (`hx`, `hy`, rx 7,3 / ry 6,4) auf kleinerem Körper, Stummelarme und -beine. Hitbox (`UR` = 9) und Spielgröße sind unverändert.
- **Farben je Tierart:** Tabelle `STYLE` mit base, shade, face, foot, hand und Sonderfarben (Stacheln, Schnabel, Streifen). Das Stirnband in Teamfarbe dient weiterhin zur Teamerkennung.
- **Namensschild:** sitzt 3 px höher (`ly0`), damit Ohren und Stacheln nicht hineinragen.

## Umgebungsgrafik (17.11.2026, Teil 4)

- **Wetter & Tageszeit:** Im Menü gibt es zwei neue Optionen, `optWeather` (Zufall/klar/Regen/Nebel/Schnee) und `optMood` (Zufall/Tag/Abendrot/Nacht). Beide stehen in `settings.weather`/`settings.mood` und in `OPT_IDS`, werden also im LAN mit übertragen. Welcher Wert bei „Zufall“ herauskommt, entscheidet `genMapInner()` am Ende mit dem Karten-Zufallsgenerator (`MAP.weather`, `MAP.mood`), damit alle Rechner dasselbe Ergebnis haben. Auf dem Mond ist es immer klar und Nacht.
- **Himmel und Ebenenfarben:** Die Paletten je Stimmung stehen in `MOODS`. `skyCols()` und `layerCol(i)` mischen sie mit der Welt- und Wetterfarbe.
- **Parallax:** 3 Ebenen (`LAYERS`, Höhenprofil `layerH()` je Welt) mit Kontur und Cel-Schattenband. Darauf stehen Silhouetten (`drawProp`) wie Bäume, Tannen, Kakteen, tote Bäume und Felsnadeln. Dazu kommen Schneekappen im Winter, ein ferner Vulkan mit glühendem Krater und Rauch sowie Comic-Wolken (`drawCloud`).
- **Gelände:** `paintTerrain()` zeichnet:
  - eine Tuschekontur an allen Kanten
  - einen gezackten Grasrand mit Trennlinie
  - eine harte Schattenkante an Unterseiten (Feld `below` = Abstand zur Luft darunter)
  - Gesteinsschichten
  
  Krater (`carveCanvas`) bekommen ein Schattenband und eine Tuschekontur. Deko erhält ihre Kontur über eine 8-fach versetzte Silhouette in `addDecor()`.
- **Explosionen:** `explodeFx()` erzeugt Partikel mit den Typen `burst` (zackiger Blitzstern), `fire`, `puff` (Rauch mit gemeinsamer Kontur), `chunk` (Brocken), `spark` und `word` (Lautwort ab Radius 38). Gezeichnet werden sie von `drawParts()`, das auch Replays und LAN-Clients nutzen.
- **Licht:** `drawMoodOverlay()` färbt die Spielwelt (`multiply`) und setzt nachts, auf dem Mond und im Vulkan Lichtquellen (`lighter`): Explosionen, Flammen, Raketen, Lava und einen schwachen Schein um die Figuren. Namensschilder werden danach in einem eigenen Durchgang gezeichnet (`drawLabel`, `DEFER_LABELS`), damit sie lesbar bleiben.
- **Wetter auf dem Bildschirm:** `drawAmbient()` zeichnet Regen (mit Windneigung und gelegentlichem Wetterleuchten), Schnee, Funken im Vulkan und Nebelbänder.
- **Leistung:** Figuren und Namensschilder außerhalb des sichtbaren Bereichs werden übersprungen (`onScreen`). `cel()` verzichtet bei Kleinteilen (Linienstärke unter 1,1) und im Grafikmodus „schnell“ auf das teure Zuschneiden. Gemessen in Chromium ohne Grafikkarte: rund 7–9 ms pro Bild (vorher ~4 ms).

## Waffen, KI & Waffenmenü (17.11.2026, Teil 5)

- **Neue Waffen** (am Ende von `WEAPONS`, Logik im Abschnitt „Neue Waffen“):
  - *Flammenwerfer* (`flamer`, ⇧8): Solange Feuer gehalten wird, höchstens 2,4 s, spuckt `flameStep()` Strahlflammen (`flame` mit `jet`). Während des Feuerns kann man mit ↑↓ zielen. Pro Figur gibt es höchstens alle 0,12 s 2 Schaden (`u.flameCD`), insgesamt rund 40 bei voller Dauer. Strahlflammen erlöschen nach der Landung schnell und graben nur flach. Die CPU feuert immer die volle Dauer.
  - *Bumerang* (`boomerang`, ⇧9, mit Kraft): Physik in `stepBoomerang()`. Eine Federkraft zieht ihn zum Werfer, eine Querkraft erzeugt die Schleife. Treffer machen 8 Schaden und schleudern die Figur weg, mit Stärke höchstens 230 (Baseballschläger: 620). Munition kostet nur der erste Wurf im Zug (`G.boomUsed`). Danach wird `G.canFire` nach jedem Fangen oder Absturz wieder frei, bis die Zugzeit abläuft. Stößt er gegen Gelände, fällt er herunter.
  - *Träger* (`girder`, ⇧0, Zielwaffe): Reichweite 340 px, Drehung in 22,5°-Schritten mit Enter/⌫ (`G.gAng`). `placeGirder()` füllt die Maske und zeichnet über `girderCanvas()`. Die Gelände-Historie `CARVES` enthält jetzt auch Einträge `['g', x, y, Winkel]`, Ereignis `girder`. Alle Verbraucher (Client-Init, Replays, `rs`) gehen über `terrCanvas()`.
  - *Buddha-Statue* (`buddha`, Taste B, Zielwaffe, nicht in Höhlen): eine Falle der Art `buddha` in `foes`. `stepBuddha()` lässt sie fallen und viermal stampfen; jedes Stampfen ist `explode(r 48, 34 Schaden)` und zerstört Gelände wie eine Bazooka. Das Symbol wird gezeichnet (`iconFn`), weil es kein passendes Emoji gibt.
  - Die Brandflasche hat jetzt das Symbol 🍾, damit 🔥 frei für den Flammenwerfer ist.
- **Rückwärtssalto:** Er nutzt jetzt das eigene Flag `u.flip` statt `knocked` (Flag-Liste `UB`, damit es im LAN mitläuft). Die Drehung berechnet `flipRot(u)` aus der Vertikalgeschwindigkeit: genau eine Umdrehung, die abgeschlossen ist, bevor die Figur wieder auf Absprunghöhe ankommt. Dadurch landet sie aufrecht mit leichtem Federn.
- **Schadenszahlen** einer Figur, die kurz nacheinander entstehen, werden zu einer Zahl zusammengefasst (`u.lastDmgText`).
- **Mausauswahl:** `drawHud()` merkt sich die Felder der Waffenleiste in `WUI.rects`, jetzt 11 pro Reihe. Ein Klick wählt die Waffe, beim LAN-Client über `NET.pendingWeapon` als `weaponNum` in der Eingabe. Beim Darüberfahren erscheint ein Hinweis mit Name, Taste und Munition.
- **Waffenmenü:** Panel `#weapons`, Daten in `ARSENAL` bzw. `settings.arsenal` (je Waffe `{a: Munition, -1 = ∞, d: Runden gesperrt}`), Vorlagen in `ARS_PRESETS`. Es wird im localStorage gespeichert und im LAN über `opts.arsenal` der Raum-Einstellungen übertragen; Clients sehen es nur lesend. `wAmmo(i)` und `wDelay(i)` ersetzen die festen Tabellenwerte.
- **KI und Kisten, überarbeitet (Teil 7):**
  - `aiPickCrate()` nutzt jetzt `aiWalkPath()`. Das läuft den Weg in 4-px-Schritten gedanklich ab:
    - Einzelne Hindernisse dürfen höchstens `AI_JUMP_H` = 30 px hoch sein, also Steine und Stufen, aber keine Baumstämme und -kronen.
    - Abstiege bis 160 px sind erlaubt; Wasser ist ausgeschlossen.
    - Am Ziel muss die Fußhöhe zur Kiste passen.
  - Die Reichweite richtet sich nach der Restzeit (höchstens 1500 px, mindestens 14 s bleiben zum Schießen). Höhenunterschiede von −280 bis +520 px sind erlaubt, Kisten tief im Tal werden also angesteuert.
  - Ist keine Kiste zu Fuß erreichbar, teleportiert sich der Bot mit dem Teleporter darauf: bei weniger als 50 % LP zu einer LP-Kiste, sonst, wenn sein bester Schuss schwach ist (Bewertung < 25).
  - Messung in Spielen nur mit Bots: Angesteuerte Kisten werden zu 75–90 % auch eingesammelt, vorher wurden etwa ein Viertel der erreichbaren Kisten gewählt und viele unterwegs aufgegeben. Dazu kommen Teleport-Abholungen. `ai.why` hält den Abbruchgrund fest (für Tests).
- **KI und Kisten:** `aiPickCrate()` bewertet zu Zugbeginn erreichbare Kisten. Gezählt werden Wert (LP-Kiste nach fehlenden LP), Entfernung bis 950 px und genug Restzeit (mindestens 14 s). Ausgeschlossen sind Wege über Wasser, tiefe Abgründe und Kisten unter der Laufebene. Die KI kennt Fallen nicht, ein „?“ ist für sie wie für Menschen eine Überraschung. Phase `crate` in `aiInput()`; bei Hindernissen springt sie abwechselnd normal und mit Salto. Kisten lassen sich nach unten etwas großzügiger einsammeln.

## Fraktionen, Tod & Portal (17.11.2026, Teil 6)

- **Tod mit Verzögerung:** `checkDeaths(dt)` startet bei 0 LP den Countdown `u.deathT` = `DEATH_WAIT` (3 s) + `DEATH_ANIM` (0,8 s). Er wird übers Netz mit übertragen (in `UF`).
  - In der Wartezeit ist die Figur benommen (X-Augen, Sterne, Wackeln).
  - In den letzten 0,8 s bläht sie sich auf, blinkt rot, zittert, und es zischt wie eine Lunte (`SFX.fuse`).
  - Danach explodiert sie (r 28, 16 Schaden). Wer dabei auf 0 LP fällt, startet seinen eigenen Countdown.
  - Das `kill`-Ereignis wird erst bei der Explosion aufgezeichnet, damit Kill-Replays sie zeigen.
  - Heilt eine LP-Kiste die Figur vorher, bricht der Countdown ab.
  - `settled()` wartet auf alle laufenden Countdowns. Die KI ignoriert Figuren mit 0 LP.
- **Neue Fraktionen:** `hoernchen` (Hörnchenhorde 🐿️), `dino` (Dinodynastie 🦖) und `ziege` (Ziegenrudel 🐐), jeweils in `SPECIES` (Namen, Stimme) und `STYLE` (Farben). Die Zeichnung steckt in `drawUnit()`:
  - Eichhörnchen: buschiger Ringelschwanz aus Fellbäuschen, Pinselohren, Nagezähne
  - Dino: dicker Schwanz, Rückenplatten (`plate()`), Schnauze mit Nasenlöchern, Krallen
  - Ziege: Hörner, Schlappohr, Bart, waagrechte Pupillen (`comicEye(..., 'goat')`)
- **Flammen** sind rund 35 % größer, der Brandradius ist entsprechend größer (`UR + 7`).
- **Monsterkopf im Lovecraft-Stil** (`drawTentacleBody()`): knolliger Krakenmantel mit Adern, Wucherungen und leuchtenden Flecken; 10 verstreute, unterschiedlich große Augen mit eigener Blickrichtung und eigenem Blinzeln; pulsierende Kiemen; runder Schlund mit Zahnringen; 7 Gesichtstentakel als Bart. Die Biss-Zone ist unverändert. Beim Auftauchen und Abtauchen bewegt sich der Kopf über `hy = f.y + 78 - em * 94`, sodass auch der hohe Schädel ganz im Portal verschwindet. Das Abtauchen dauert 0,9 s, das Portal schließt erst danach (0,4 s), und eingezogene Arme werden nicht mehr gezeichnet.
- **Tentakel-Monster: Packen und Herumschleudern:**
  - Bei jedem Tentakeltreffer (10 LP) packt das Monster mit 10 % Wahrscheinlichkeit zu (`TENT_GRAB`, `startGrab()`). Die Figur bekommt `u.grabbed` und wird über `grabPos()` in einem Bogen in 1,4 s (`GRAB_T`) zum Schlund (`tentMouth()`) gezogen.
  - Danach folgt die Fress-Animation (`EAT_T` = 1,2 s, Fortschritt über `eatProgress(f)` aus dem Greif-Zeitstempel, also auch bei LAN-Clients und in Replays): Der Schlund reißt bis zu 11 px weit auf, die Gesichtstentakel krümmen sich nach innen, und die Figur wird drehend und schrumpfend in den Schlund gesaugt (Clip auf den Schlund). Danach kaut der Kopf (`f.chewT`, Stauchung), nach 0,9 s folgt „*RÜLPS*“ (`SFX.burp`), und Stirnbandfetzen in Teamfarbe fliegen heraus.
  - Am Ende ist sie gefressen: `eaten`, sie gilt als „ertrunken“ (wird nicht mehr gezeichnet), ein `kill`-Ereignis wird erzeugt, und der Replay-Titel lautet „Das Monster frisst …“.
  - Das Monster bleibt so lange, bis das Fressen fertig ist.
  - Der Greif-Tentakel und die Figur werden über dem Kopf gezeichnet (`drawGrabArm`). LAN-Clients bekommen das Opfer über die Snapshot-Felder `gi`, `gt` und `gs`.
  - Ohne Packen wird die Figur in Schlagrichtung des Arms geschleudert, nur noch mit Stärke 190, und bleibt so zwischen den Tentakeln. Im Test entfernte sie sich höchstens etwa 100 px vom Portal. Der Biss am Kopf stößt ebenfalls schwächer.
- **Portal ohne Lichtstrahlen:** Stattdessen steigen Rauchwolken mit Kontur und hohe Flammenzungen am hinteren Rand auf. Beides wird aus der Zeit berechnet, ist also auf allen Rechnern und in Replays gleich.
- **Bumerang:** Er stößt nur noch mit halber Wucht (Stärke höchstens 230).
- **Höllenportal:**
  - Das Tentakel-Monster steigt aus einem Portal auf, das breiter ist als das Monster (`PORTAL_RX` 74 px).
  - `drawPortalBack()` zeichnet Glutschein, Lichtstrahlen, den Wirbel-Schlund und den hinteren Rand; `drawPortalFront()` den vorderen Rand mit Runen und Flammenzungen.
  - Das Monster wird nur über dem Boden oder innerhalb der Öffnung gezeichnet (Clip in `drawTentacle()`).
  - Das Portal öffnet sich in 0,4 s und schließt sich nach dem Monster wieder. Das Monster taucht erst ab 0,3 s auf (`tentEmerge`), aus dem Portal steigt Glut auf.

## Bots, Sudden Death, Fallschirm & mehr (17.11.2026, Teil 8)

- **Bots und Kisten:**
  - Hindernisse auf dem Weg: Ist ein Bot festgefahren, versucht er der Reihe nach einen Sprung, einen Salto mit Anlauf (er geht vorher ca. 0,5 s rückwärts, `ai.backT`), noch einen Sprung und noch einen Salto, dann das Ninja-Seil. Hilft nichts, gibt er auf.
  - Eine aufgegebene Kiste merkt sich das Team (`c.aiNo`) und ignoriert sie danach. Bäume, an denen er nicht vorbeikommt, führen also nicht mehr dazu, dass er jeden Zug dieselbe Kiste anläuft.
  - Die Wegprüfung `aiWalkPath()` erlaubt Einzelhindernisse bis `AI_JUMP_H` = 110 px (getestet: 90–120 px hohe Wände per Salto). Höhere Hindernisse bis 200 px nur, wenn das Seil verfügbar ist und `aiRopeBack()` einen Haken findet.
  - Die Reichweite ist begrenzt auf 950 px und 75 % der Laufstrecke, die die Restzeit hergibt.
- **Bots mit Ninja-Seil:** `aiRopeAim(u, dir)` sucht einen Seilwinkel. Bevorzugt wird ein Haken hinter dem Hindernis und höher als dessen Kante; sonst ein Haken knapp unter der Kante. `aiRopeStep()` steuert dann zurückgehen → schießen → hochziehen → nach vorne schwingen → loslassen.
- **Klimmzug am Seil (für alle):** Ist das Seil ganz eingeholt und der Haken sitzt höchstens 14 px unter einer Kante, zieht sich die Figur hoch und landet oben (`ropePhys`).
- **Bots schießen nicht mehr ins Blaue:**
  - Planen erst nach der Landung.
  - Nach einer Kiste darf der Bot noch ein Stück auf den Gegner zulaufen.
  - Unter einer Schussbewertung von 6 setzt er aus.
- **Schrotflinte, 2. Schuss:** Der Plan merkt sich das Opfer (`plan.victim`). Nach dem ersten Schuss wartet der Bot, bis das Opfer liegt (Phase `reaim`), und zielt neu (`aiReaimShotgun`): auf das Opfer oder einen anderen sichtbaren Gegner.
- **Durch Gelände glitchen:**
  - Die Figurkollision prüft 22 statt 12 Punkte (16 am Rand, 6 innen), damit dünne Äste oder Träger nicht mehr zwischen den Punkten hindurchrutschen.
  - Steckt eine Figur im Fels, schiebt `unstick()` sie zum nächsten freien Platz, statt bis zu 20 px nach oben durch dünne Decken.
  - Ein Messtest (Weg pro Frame durch Fels) fand danach in Bot-Partien auf 3 Karten nichts mehr. Der Teleport hat jetzt sichtbare Effekte („*PLOPP*“), damit er nicht mehr wie ein Glitch aussieht.
- **Figuren sind Hindernisse:**
  - `unitBlocks()` beim Laufen: Man kommt nicht durch andere Figuren hindurch, auseinanderlaufen geht immer.
  - `unitBumps(dt)` nach der Physik:
    - Ab 130 px/s relativer Geschwindigkeit überträgt die schnellere Figur rund 78 % ihres Schwungs auf die getroffene. Diese fliegt bzw. rollt weiter (Kettenreaktionen) und bekommt bis zu 12 LP Schaden; bei großer Wucht bekommt der Stoßende ein Drittel davon.
    - Langsam: Die Figuren schieben sich auseinander, wer oben liegt, rutscht seitlich ab.
- **Super-Schaf sammelt Kisten** (`sheepCrates()`) für den Werfer: LP-Kisten heilen die Figur, die es abgefeuert hat, Waffen gehen ans Team, Fallen lösen aus.
- **Fallschirm 🪂** (`chute`, Taste <kbd>C</kbd>, 2× pro Spiel, auch in Kisten):
  - Öffnet in der Luft, am Boden mit Absprung.
  - Sinkt mit ca. 62 px/s, der Wind treibt, ←/→ lenkt. Kein Fallschaden.
  - Enter oder erneut Feuer schließt den Schirm, ein Treffer reißt ihn weg.
  - Wie beim Seil endet der Zug nicht; Seil-taugliche Waffen (`ropeOk`) lassen sich am Schirm abfeuern.
  - Zustand `u.chute` steht in `UB`; gezeichnet wird er in `drawChute()` mit Bahnen in Teamfarbe.
- **Supply Drop abbrechen:** Die Kiste verliert den Schirm und fällt schnell senkrecht (`c.fast`, bis 1300 px/s, mit Aufprallstaub), der Zug beginnt sofort.
- **Sudden-Death-Spektakel** (Menü „Sudden-Death-Spektakel“: Zufall, Gewitter, Blutregen, Schneesturm, nur Wasser). `G.sdKind` wird im Snapshot übertragen. Ereignisse entstehen nur während der Zugphase (`sdStep`), das Wasser steigt weiter.
  - ⛈️ **Gewitter:** dunkler Himmel, Starkregen. Blitze im Hintergrund (Foe `bgbolt`, hinter dem Gelände gezeichnet, Bildschirm-Flackern). Echte Einschläge (`bolt`): 1,1 s Vorwarnung mit knisternder Ladung und ⚡, dann ein Blitz von oben mit Explosion (r 30, 22 Schaden). Dazu kommen 15 LP Direkttreffer. Ziel ist meist in der Nähe einer zufälligen Figur.
  - 🩸 **Blutregen:** roter Himmel und roter Regen. Neben zufälligen Figuren bricht der Boden auf (Blutlache, Blasen), ein Tentakel schießt hoch (wer direkt drüber steht, fliegt), holt aus und schlägt zu (`sdtent`, 12 LP, Rückstoß, „KLATSCH!“). Die Form kommt aus `sdTentPts(f)`, nur aus `f.t`/`f.a`, und ist damit auf Clients und in Replays identisch.
  - 🌨️ **Schneesturm:** White-out mit Böen und Schneeschlieren, immer starker Wind (0,75–1). Laufen geht nur mit halber Geschwindigkeit (`sdWalkK()`), und der Wind schiebt Figuren in der Luft und am Seil.
- **Tentakelmonster:** Die Bart-Tentakel sitzen jetzt auf dem unteren Rand des Schlunds und wandern mit, wenn er sich beim Fressen öffnet; sie spreizen sich dabei nach außen.

## Höllenhand, Dämonen & Debug (17.11.2026, Teil 9)

- **Debug-Menü (F2) → „Sudden Death“:** Sudden Death sofort auslösen (Zufall, Gewitter, Blutregen, Schneesturm, nur Wasser), ✋ Höllenhand, ⚡ Blitz neben der Figur, Sudden Death aus. Die gemeinsame Startlogik steckt in `startSuddenDeath(kind)`. Steigendes Wasser greift auch, wenn Sudden Death per Debug vor der eingestellten Runde gestartet wurde.
- **Blutregen:**
  - Dämonen fliegen im Hintergrund (`drawDemons`): rein optisch, aus der Uhrzeit berechnet, hinter dem Gelände gezeichnet.
  - **Höllenhand** (seit Teil 14 seltener: 12 % pro Zugbeginn, danach mindestens 6 Züge Pause (`G.hellCD`), also etwa 8 pro 100 Züge; nie die letzte lebende Figur eines Teams (`hellLast`), auch nicht, wenn sie es erst während des Greifens wird). Ursprünglich: Bei jedem Zugbeginn kommt mit 30 % Wahrscheinlichkeit eine **Höllenhand** (`startHellHand`, Foe `hellhand`). Ablauf:
    - Unter einer zufälligen Figur glüht ein Riss auf (die Hand folgt ihr bis zum Zugriff).
    - Nach 1 s bricht die Hand hervor, nach 1,35 s schließen sich die Krallen um die Figur, dann zieht sie sie in 1,7 s in den Boden (geclippt).
    - Danach ist die Figur raus (`eaten`, `hell`); der Replay-Titel lautet „Die Hölle holt sich …“.
    - Trifft es die aktive Figur, ist der Zug vorbei.
    - Das Opfer zeichnet die Hand selbst (`hellVictim`, `HELL_DRAW`). Clients bekommen es über `gi`.
  - Boden-Tentakel kommen deutlich seltener: alle 20–30 s Zugzeit (die Uhr läuft über Züge hinweg weiter), nie mehrere gleichzeitig, und nicht, während eine Höllenhand aktiv ist.
- **Blutregen: Auswüchse im Hintergrund** (`drawHellGrowth`, rein optisch): Auf allen drei Parallax-Hügelebenen wachsen nach und nach Knochentürme (dieselbe `spikeCanvas`-Zeichnung mit abgetönter Palette `pal`), riesige Rippenbögen und schwankende Tentakel. Sie werden in der Ebenenfarbe abgetönt, also hinten blasser.
- **Blutregen: Knochen im Gelände:**
  - Etwa alle 30 s Zugzeit (26–34 s) wachsen 1–2 Knochen an zufälligen Stellen aus dem Boden: unter 52 px ein einzelner schräger Riesenknochen, darüber ein Knochenturm. Er besteht aus gebündelten Röhrenknochen (`drawBone`) mit gekreuzten, sehnenverschnürten Querknochen, einem eingeklemmten Schädel und einem Schädelhaufen am Fuß; oben sitzt ein gehörnter Schädel mit glühenden Augen, aus dem Blut tropft (`drawSkull`). Zufallsdetails kommen aus einem Startwert aus x/h, sind also überall gleich. Geometrie und Maske kommen aus `boneGeom()`. Die Funktionsnamen (`spikeCanvas`, `sdspike`) sind historisch.
  - Die Knochen entstehen (`spawnSdSpike`, Foe `sdspike`) nicht direkt unter Figuren, Kisten oder Minen.
  - Ablauf: 0,6 s Beben mit Rissen, dann wächst der Knochen in 0,9 s aus dem Boden. Er wird nur hochgeschoben, nicht skaliert, und alles unter der Oberfläche ist abgeschnitten; dabei fliegen Erd- und Knochenbrocken. Am Fuß wölbt sich ein Erdhügel mit Rissen und Grasfetzen auf (`boneMound`, gehört auch zur Kollisionsmaske).
  - Danach sind sie festes Gelände (`placeSpike` → `spikeCanvas` + `spikeMask`) und damit neue Hindernisse; Explosionen können sie wegsprengen.
  - Gerät eine Figur trotzdem hinein: 15 Schaden und ein kleiner Schubs.
  - Synchronisiert wie die Träger: `CARVES`-Eintrag `['s', x, y, h, dir]`, Ereignis `spike`, Replays, Init für Nachzügler.
- **Monster frisst seltener:** `TENT_GRAB` (10 %) gilt jetzt pro Auftritt des Tentakelmonsters statt pro Treffer. Beim Erscheinen wird einmal gewürfelt (`f.willGrab`); nur dann packt der erste Treffer zu, höchstens ein Opfer. Vorher waren es bei mehreren Treffern grob 40–50 % pro Auftritt.
- **Zufällige Orte:** Blitzeinschläge und Blutregen-Tentakel zielen nicht mehr auf Figuren. Sie erscheinen an zufälligen Stellen der ganzen Karte, Tentakel nur auf begehbaren Oberflächen über dem Wasser (`surfacesAt`).
- **Dämonen-Vielfalt** (`drawDemon(kind)`): kleiner Teufel (`imp`), großer gehörnter Dämon mit Krallen (`brute`), brennender Totenschädel (`skull`), schwebendes Riesenauge mit Tentakeln (`eye`), geflügelte Höllenschlange (`wyrm`). Insgesamt fliegen jetzt 5 im Hintergrund (je einer pro Art, seit Teil 16).
- **Schaden Blitz/Tentakel:** Einschläge (nach Entfernung abgestuft) und Blutregen-Tentakel machen bis zu 50 Schaden (`sdHurt()`) und können töten. Bei Gewitter und Blutregen greift „Alle auf 1 LP“ nicht, die LP bleiben, wie sie sind.
- **Gewitter entschärft:** Echte Einschläge nur alle 12–20 s Zugzeit (`G.sdBoltT`, läuft über Züge weiter), dazwischen nur Hintergrundblitze. Blitze lenken die Kamera nicht mehr um (`camFoe()` ignoriert `bolt`/`bgbolt`); ein Einschlag lässt sie nur leicht wackeln (`cam.shake` max. 6).
- **Tentakel schubsen nur noch** (`tentNudge`): Treffer vom Tentakelmonster und vom Blutregen lassen die Figur nur ein paar Pixel hüpfen, ohne Rollen und ohne Kettenreaktion. Packen und Fressen bleiben unverändert.

## Panik-Modus (18.11.2026, Teil 10)

- **Taste:** standardmäßig <kbd>F9</kbd>. Im Menü unter „Panik-Taste (nur dieser PC)“ belegbar: Knopf anklicken, dann die gewünschte Taste drücken; Esc bricht ab. Gespeichert in `localStorage` unter `kraterkriegPanic`. Sie funktioniert überall, auch im Menü.
- **Fenster:** Browser dürfen ihr Fenster nicht selbst minimieren. Stattdessen erscheint sofort ein Tarnbildschirm: eine neutrale Tabellenkalkulation mit einer Standard-IP-Liste der Medientechnik (Audio/Dante, Licht, Video, Steuerung, Intercom, Management mit VLANs, IPs, MACs, Switch-Ports; `#boss`, `buildBoss()`). Der Ton geht aus, der Tab-Titel wird getarnt, Vollbild wird verlassen. Spieleingaben werden blockiert. Nochmal drücken = zurück, Ton und Titel werden wiederhergestellt.
- **Figuren:** Alle Teams des Spielers bekommen `t.panic`, ihre Figuren `u.panic` (in `UB`, also im Netz sichtbar):
  - Sie dösen in einer Seifenblase mit dampfender Kaffeetasse und aufsteigenden „z“ (`drawPauseBubble`).
  - Sie bleiben verwundbar: Sie können Schaden nehmen, weggeschleudert werden, ertrinken und sterben (geändert in Teil 13; vorher waren sie unverwundbar und eingefroren).
- **Züge:**
  - `startTurn()` überspringt pausierende Teams.
  - Läuft gerade der Zug des Spielers, endet er sofort.
  - Machen alle verbliebenen Teams Pause, wartet das Spiel in Phase `panic`, bis jemand zurückkommt.
  - Lokal gilt der Panik-Modus für alle menschlichen Teams an diesem PC. Im LAN schickt der Client `{k:'panic', on}` an den Host, der `setTeamPanic(spielerId, on)` ausführt.
  - Verlässt ein pausierender Spieler den Raum, übernimmt der Computer ohne Pause.

## Tritt, Bohrer, Scharfschützengewehr (18.11.2026, Teil 11)

- **Kein Schieben beim Laufen:** `unitBumps()` verschiebt stehende Figuren nicht mehr; nur fliegende weichen aus. Wer gegen eine Figur läuft, bleibt einfach stehen (`unitBlocks`).
- **🦶 Tritt** (`kick`, Taste <kbd>K</kbd>, unbegrenzt):
  - Nahkampf direkt vor der Figur: 16 Schaden (seit Teil 14), der Getroffene hüpft ca. 45 px weiter, ohne Rollen.
  - Animation: Bein mit Schuh in Teamfarbe, Körper lehnt zurück, „TRITT!“.
  - Die KI nutzt ihn vor allem, um Figuren über eine Kante ins Wasser zu befördern.
- **🪛 Bohrer** (`borer`, Taste <kbd>O</kbd>, 2×, auch in Kisten):
  - Die Richtung kommt aus dem Zielwinkel (gerade, schräg, auch nach oben).
  - Bis zu 4,5 s fräst er einen Tunnel (Radius 11,5) und zieht die Figur mit 52 px/s mit (`borerStep`, `G.borerDir`; `physUnit` lässt die Figur dabei in Ruhe).
  - Leertaste oder Enter stoppt (`borerStop`).
  - Die Zielhilfe zeigt die Bohrrichtung, gezeichnet wird eine Bohrmaschine mit drehendem Bohrer. `G.borerT` steht im Snapshot.
- **🔭 Scharfschützengewehr** (`sniper`, Taste <kbd>G</kbd>, 2×, auch in Kisten, am Seil benutzbar):
  - Sofortschuss bis 2200 px (`sniperRay`). Schaden `sniperDmg(d) = min(95, 10 + d·0,055)`, also etwa 18 bei 150 px, 38 bei 500 px und 71 bei 1100 px. Ab 40 Schaden fliegt das Ziel ein Stück.
  - Die KI nutzt es für Ziele ab 250 px mit freier Schusslinie.

## Taser (18.11.2026, Teil 12)

- **⚡ Taser** (`taser`, Taste <kbd>X</kbd>, 2×, auch in Kisten):
  - Strahl mit 85 px Reichweite (`taserRay`) und 5 Schaden. Die getroffene Figur bekommt `u.stun` (in `UB`), knistert blau und zuckt.
  - `startTurn()` überspringt betäubte Figuren bei der Auswahl und hebt die Betäubung danach auf; die Strafe ist dann abgesessen. Das Banner meldet „⚡ … ist noch betäubt“.
  - Hat ein Team keine unbetäubte Figur mehr, fällt sein ganzer Zug aus („… ist betäubt – Zug fällt aus“).
  - Tab wechselt nicht zu betäubten Figuren.
  - Zielhilfe: gepunktete Reichweitenlinie, die aufleuchtet, wenn eine Figur getroffen würde.
  - Die KI betäubt nahe Gegner, bevorzugt die letzte Figur eines Teams.

## Balance (18.11.2026, Teil 14)

- **Baseballschläger:** 22 statt 30 Schaden, Schlagkraft 480 statt 620. Im Standard gibt es ihn nur noch 2× (vorher unendlich), dazu in Kisten. Gespeicherte Waffenmenüs werden einmalig angepasst (`kraterkriegArsV` = 2).
- **Tritt verdoppelt:** 16 Schaden, Schubs ca. 45 px.
- **Scharfschützengewehr:** Laservisier und Schadensvorschau sind entfernt, es gibt nur noch das normale Fadenkreuz.

## Blutwasser (18.11.2026, Teil 15)

- Beim Blutregen färbt sich das Wasser in ein paar Sekunden dunkelrot (`bloodWaterK` in `drawWater`, rote Lage über der normalen Flüssigkeit). Auch die Wellenkante und alle Spritzer werden rot (`splashCol()`). Endet der Sudden Death, wird das Wasser langsam wieder normal.

## Leistung beim Blutregen (18.11.2026, Teil 16)

- Die Hintergrund-Knochentürme wurden jedes Bild komplett neu gezeichnet und kosteten über 20 ms pro Bild. Jetzt wird jeder Turm einmal in ein Offscreen-Canvas vorgezeichnet (`hellTowerSprite`, Cache `HELL_SPR`) und nur noch skaliert eingefügt: gemessen 0,7 statt 23 ms für den Hintergrund.
- Dämonen: nur noch 5, je einer pro Art (bei „Grafik: schnell“ 3).

## Ninja-Seil: über die Kante (18.11.2026, Teil 17)

- In `ropePhys` ersetzt eine allgemeinere Regel den alten Klimmzug. Die Figur zieht sich über eine Kante, wenn
  - das Seil fast eingeholt ist (↑, Länge ≤ 26), oder
  - sie nah am Haken (≤ 30 px) in Richtung Wand schwingt,
  - und über dem Haken (bis 40 px höher, auch beim um die Kante gewickelten Seil) eine begehbare Kante liegt.
- Der Weg dorthin (erst an der Wand hoch, dann über die Kante) wird geprüft, damit niemand durch eine Insel oder Decke über sich hindurchrutscht.
- Beim Schwingen gleitet die Figur außerdem über kleine Kanten (bis 10 px) hinweg, statt hängen zu bleiben.
- Getestet: Haken 10 px bzw. 30 px unter der Kante und Haken oben auf der Kante – jedes Mal landet die Figur oben. Haken unter einer dünnen Insel: kein Durchrutschen.

## Fallschirm & Wind (18.11.2026, Teil 18)

- Der Wind treibt den Fallschirm jetzt kräftig: Zielgeschwindigkeit `wind·190 + Lenken·110` (vorher `wind·70 + Lenken·125`). Gemessen über 3 s: volle Windstärke ≈ 470 px Drift; gegen vollen Wind gelenkt immer noch ≈ 200 px mit dem Wind; bei Windstille gelenkt ≈ 270 px.

## Pfützen bei Regen (18.11.2026, Teil 19)

- **Wann:** bei Wetter „Regen“ sowie im Gewitter und im Blutregen, dann rot. Nicht in Höhlenkarten.
- **Wo:** `scanPuddles()` sucht alle 12 s Mulden der obersten Oberfläche. Dafür muss die Mulde der tiefste Punkt in ±16 px sein, auf beiden Seiten ansteigen und Ufer haben, die die Wasserlinie (`basinAt`, 3–8 px tief, max. 2×140 px breit) überragen. Höchstens 28 Pfützen. Frische Krater füllen sich so auch.
- **Füllen:** Bei Regen dauert es 35 s bis voll, ohne Regen trocknen sie in etwa 2 min aus. Jede Sekunde wird das Gelände neu vermessen; ist ein Ufer weggesprengt, läuft die Pfütze aus.
- **Aussehen:** halbtransparentes Wasser mit Glanzlinie und Regenringen (`drawPuddles`, nach dem Gelände gezeichnet). Wer durchläuft, macht Spritzer.
- **Reaktionen:**
  - ⚡ Taser (Strahl endet im Wasser oder das Opfer steht in einer Pfütze) → `electrify(p, 10)`: alle Figuren in dieser Pfütze bekommen 10 Schaden und sind betäubt (setzen ihren nächsten Zug aus); die Pfütze knistert 1,3 s.
  - ⛈️ Blitzeinschlag in eine Pfütze → `electrify(p, 15)`.
  - 🔥 Flammen, die in einer Pfütze landen, verdampfen mit Dampf und Zischen; die Pfütze verliert etwas Wasser.
  - 💥 Explosionen an einer Pfütze spritzen rund zwei Drittel des Wassers weg.
- **Netz:** Snapshot-Feld `pd` (`x0, x1, b, d, xm, fill, elecT`); Clients zeichnen den Pfützenboden selbst aus ihrer Geländemaske (`pudFloor`).

## Pfützen nur im Boden, Ölpumpen & Flammenpfeil (18.11.2026, Teil 20)

- **Deko-Maske:** `addDecor()` merkt sich Bäume, Büsche usw. in `decoMask`. `ground(x,y)`, `topY`, `topNear` und `pudFloor` zählen nur echten Boden, Pfützen bilden sich also nicht mehr in Baumkronen; sie entstehen auch unter Bäumen am Boden. Sonst bleibt die Deko Teil der Kollisionsmaske.
- **Ölpumpen:**
  - `placePumps()` stellt beim Spielstart je nach Kartenbreite 2–5 kleine Pferdekopfpumpen auf ebenen Boden, nicht neben Figuren. Sie nicken animiert (`drawPumps`).
  - Kaputt gehen sie durch Explosionen in der Nähe, Schrotflinte, Scharfschützengewehr, Baseballschläger, Tritt, Kontaktgeschosse wie die Bazooka, Blitze, den Flammenpfeil, (`breakPump`). Fehlt der Boden darunter, fällt die Pumpe herunter (seit Teil 21; `stepOil`, Schwerkraft). Bei einem Sturz mit über 260 px/s geht sie kaputt, im Wasser versinkt sie. Sprudelt sie noch, entsteht an der Landestelle ein neuer Ölteppich.
- **Öl:**
  - Eine kaputte Pumpe sprudelt 7 s lang eine schwarze Fontäne. Daraus wächst ein Ölteppich, der dem Boden folgt (`oils`, Raster 4 px, max. ~260 px breit, `growOil`). An Wänden, Abgründen und Wasser stoppt er; wird Gelände weggesprengt, wird er gekürzt. Er glänzt in Regenbogenfarben.
  - Entzündet wird er durch `igniteOilAt`: Flammenpfeil, alle Flammen (Flammenwerfer, Brandflasche, Feuerfalle), Explosionen auf bereits ausgetretenem Öl und Blitze.
  - Das Feuer läuft mit 110 px/s in beide Richtungen und setzt überall Flammen (die machen den Schaden).
  - Brennt das Öl, während die Pumpe noch sprudelt, explodiert die Pumpe 1,2 s später (r 42, 34 Schaden) und spuckt vorher Feuer.
- **🏹 Flammenpfeil** (`firearrow`, Taste <kbd>V</kbd>, 3×, auch in Kisten, am Seil benutzbar):
  - Ladewaffe (Bogen mit brennendem Pfeil, die Sehne spannt sich sichtbar), fliegt im Bogen und dreht sich in Flugrichtung (`stepArrow`, `drawArrow`).
  - Treffer auf eine Figur: 14 Schaden, sie fängt Feuer (3 Flammen).
  - Im Boden steckt er und brennt 3 s weiter. In Pfützen und Wasser erlischt er zischend.
  - Eine getroffene Pumpe bricht und das Öl brennt sofort.
- **Netz:** Snapshot-Felder `pm` (Pumpen) und `ol` (Ölteppiche mit Höhenprofil).

## Berserker (18.11.2026, Teil 22)

- **Kiste:** neuer Typ `berserk` (ca. 5 % der Kisten; sieht aus wie eine normale ❓-Kiste), außerdem im Debug-Menü („🪓 Berserker-Kiste“ und „🪓 Berserker“ bei „Aktive Figur“). Sonst gibt es den Modus nirgends.
- **Wirkung** (`grantBerserk`/`activateBerserk`): Die Figur, die die Kiste öffnet, nimmt in diesem Zug nur halben Schaden (`damage()`, mindestens 1) und darf 3 Waffen benutzen. Nach jedem Einsatz gibt `berserkReload()` die nächste Waffe frei; die Zugzeit läuft weiter. Eine vor dem Öffnen bereits abgefeuerte Waffe zählt mit.
- Öffnet die Figur die Kiste außerhalb ihres Zugs (z. B. weggeschleudert oder das Schaf sammelt sie ein), gilt der Berserker in ihrem nächsten Zug (`u.berserkNext`). Am Zugende ist er vorbei.
- Treffer beenden den Berserker-Zug nicht (`damage()` setzt `lostControl` nur bei 0 LP); man kann trotz Schaden weitermachen.
- **Darstellung:** pulsierende rote Aura und Dampfwölkchen (`u.berserk` in `UB`). Das HUD zeigt „🪓 Berserker: n Waffe(n) übrig“ (Snapshot `bzLeft`). Bots bekommen nach jedem Schuss einen neuen Plan.

## Fehler behoben: Fraktionen im LAN-Raum (18.11.2026, Teil 23)

- `server.js` kannte nur die vier ursprünglichen Fraktionen (`SPECIES` = affe, katze, ente, igel) und verwarf jede andere Auswahl. Deshalb blieb z. B. der Computer auf Platz 3 immer die Entengang. Jetzt erlaubt der Server alle 7 Fraktionen (auch hoernchen, dino, ziege). **Wichtig:** Neue Fraktionen im Spiel müssen auch in `server.js` → `SPECIES` eingetragen werden. Nach dem Update muss der Server neu gestartet werden.

## Neue Fraktionen: Fuchsbau & Adlerhorst (18.11.2026, Teil 24)

- `fuchs` (🦊 Fuchsbau) und `adler` (🦅 Adlerhorst) stehen in `SPECIES` (Namen, Stimme) und `STYLE` (Farben). Gezeichnet werden sie in `drawUnit()`:
  - **Fuchs:** buschiger Schwanz mit weißer Spitze, hohe Ohren mit schwarzen Spitzen und hellem Inneren, weiße Wangen, spitze Schnauze mit schwarzer Nase, schwarze Pfoten. Eigenes Maul `foxMouth()`: Es folgt der Schnauzenunterkante mit verschmitztem Mundwinkel; beim Jubeln öffnet es sich mit Zähnen und Zunge, bei Angst und Treffern als Keil, bei Wut mit gefletschten Zähnen.
  - **Adler:** weißer Kopf (`STYLE.head`, für alle anderen Fraktionen bleibt der Kopf in der Fellfarbe), brauner Körper, gefaltete Schwinge (flattert in der Luft), weißer Schwanzfächer, gelber Hakenschnabel, gelbe Krallenfüße, strenger Blick mit Augenbraue.
- `server.js` → `SPECIES` um beide ergänzt; danach den Server neu starten.

## Spielzusammenfassung (18.11.2026, Teil 25)

- **Statistik pro Figur** (`stOf(u)` → `u.st`):
  - Schaden am Gegner, Kills, Schaden am eigenen Team, Schaden an sich selbst, abbekommener Schaden, Eigentore und Anzahl Waffeneinsätze (in `finishShot`).
  - Zuordnung: Jeder Schaden in `damage()` zählt für die Figur, die gerade am Zug ist. Umweltschaden aus dem Sudden Death (`sdHurt`, `DMG_ENV`) zählt für niemanden.
  - Kills: Wird eine Figur tot (gleich wodurch, Erkennung über den Wechsel von `alive`), bekommt den Kill, wer sie im selben Zug zuletzt getroffen hat (`lastHitBy`). Sonst gilt der Tod als Umwelt.
- **Am Spielende** (`gameSummary()`, in `gameOver`):
  - drei Kärtchen: 💥 Meister der Zerstörung (meister Schaden), 💀 Meiste Kills, 🤡 Unnötigste Figur. Sie hat den geringsten Nutzen = Schaden + 30·Kills − 1,2·Teamschaden − 0,6·Eigenschaden − 40·Eigentore und bekommt eine witzige Begründung.
  - Darunter eine Tabelle aller Figuren (Schaden, Kills, Eigenschaden, Abbekommen, Waffen, LP/🪦). Im LAN geht sie mit dem `over`-Ereignis an alle.

## KI: Kisten mit Verstand (18.11.2026, Teil 26)

- Bevor ein Bot zu einer Kiste läuft, plant er erst seinen Schuss (`planShot`) und vergleicht dann:
  - **Wert** (`aiCrateValue`): LP-Kiste nur, wenn mehr als 12 LP fehlen (0,7 pro fehlendem LP, max. 60, +25 unter 35 % LP); Waffen-/❓-Kisten 17, weil Fallen möglich sind.
  - **Kosten** (`aiCrateCost`): Laufzeit (1,7 pro Sekunde), Kletterei, Höhenunterschied, +8 pro Gegner in 90 px um die Kiste, +6 nah am Wasser.
  - **Entscheidung:** Kisten in der Nähe (< 70 px) nimmt er fast immer mit. Weiter entfernte nur, wenn der Nettowert > 12 ist und mehr bringt als 60 % des besten Schusses oder kein guter Schuss da ist (< 15).
- Teleport zu Kisten nur noch bei wenig LP (dann zur LP-Kiste) oder, wenn gar kein brauchbarer Schuss existiert, zu 50 %.
- Fehler behoben: Die „ignorierte Kiste“-Liste nutzte `u.team.name` (gibt es nicht), dadurch teilten sich alle Teams die Liste. Jetzt zählt der Teamindex.
- Messung (2 Bot-Partien, 27 Züge mit erreichbaren Kisten): vorher wurde fast jeder zweite Zug eine Kiste angelaufen, jetzt 4-mal: zwei Kisten direkt daneben, eine LP-Kiste bei 34 LP und eine weitere Waffenkiste (Berserker inklusive). Alle 4 wurden eingesammelt.

## Feuer abgeschwächt (18.11.2026, Teil 27)

- Bisher hat jede einzelne Flamme unabhängig Schaden gemacht. Bei Flammenwerfer oder Ölbrand stapelte sich das schnell zum Sofort-Tod.
- Jetzt laufen alle Feuerschäden über `fireDamage()`:
  - gemeinsame Abklingzeit pro Figur (`u.flameCD`: Strahl 0,2 s, liegende Flammen 0,4 s)
  - höchstens 30 Brandschaden pro Figur und Zug (`FIRE_CAP`, `u.fireTurn` wird bei Zugbeginn zurückgesetzt)
- Gemessen: Flammenwerfer aus nächster Nähe ca. 24 Schaden, mitten im brennenden Öl 30. Vorher führte beides meist zum Sofort-Tod.

## Donnervogel im Schneesturm (18.11.2026, Teil 28)

- **Wann:** Im Schneesturm-Sudden-Death erscheint bei jedem Zugbeginn mit 10 % Wahrscheinlichkeit ein Donnervogel (`startThunderbird`, Foe `thunderbird`). Er nimmt nie die letzte Figur eines Teams (`hellLast`). Im Debug-Menü gibt es dafür „🦅 Donnervogel“.
- **Ablauf:**
  - 0,9 s Vorwarnung mit Schatten am Boden, Donner und Schrei (`SFX.screech`).
  - 0,75 s Sturzflug aus dem Himmel auf das Opfer.
  - Zugriff mit Blitzschlag und „HILFEEE!“, danach trägt er es in 1,9 s schräg in den Himmel.
  - Das Opfer ist dann raus (`taken`, `eaten`); der Replay-Titel lautet „Der Donnervogel krallt sich …“. Weicht das Opfer rechtzeitig aus, greift er ins Leere.
- **Design nach Vorlage des Users:**
  - blauschwarzer Riesenadler, weit nach oben gespreizte Schwingen mit gefingerten Handschwingen und hellen, blitzdurchzogenen Federspitzen
  - weißer Federschopf, heller Hakenschnabel, leuchtendes Auge mit Brauenbogen, orange Fänge mit schwarzen Krallen
  - blaue Aura und knisternde Blitze ringsum (`drawThunderbird`)
- Die Position wird nur aus `f.t/x/y/dir/a` berechnet (`tbPos`), ist also auf Clients und in Replays gleich; das Opfer kommt über `gi`.

## Geheimwaffen (18.11.2026, Teil 29)

- **Die Waffen:** `w_thunderbird` (🦅 Donnervogel), `w_hellhand` (✋ Höllenhand) und `w_tentacle` (🐙 Tentakelmonster), mit `hidden: true`, Munition 0, Kistengewicht je 0,05, also etwa 1 % der Waffenkisten.
- **Unsichtbar:** Sie erscheinen weder im Waffenmenü vor dem Spiel (auch nicht im Zähler oder in den Vorlagen, gespeicherte Einstellungen werden ignoriert) noch in der Waffenleiste. Erst wenn ein Team eine besitzt, taucht sie in der Leiste auf (`vis`-Liste in der HUD). Mit Q/E überspringt man sie, solange man keine hat.
- **Fund:** Das Banner meldet „✨ … hat eine Geheimwaffe gefunden“, dazu eine Fanfare.
- **Einsatz:** Zielwaffe, einmal an beliebiger Stelle der Karte (`fireTarget`, Zweig `w.hidden`):
  - Donnervogel und Höllenhand holen die nächste Figur in 45 px um den Zielpunkt. Als Waffe (`f.force`) dürfen sie auch die letzte Figur eines Teams nehmen; ohne Figur greifen sie ins Leere.
  - Das Tentakelmonster erscheint wie die Falle an der Stelle.
- Bots benutzen die Geheimwaffen nicht.

## Mute-Knopf (25.11.2026, Teil 30)
- Neuer Knopf `#muteBtn` (🔊/🔇) oben rechts neben dem Pause-Knopf, immer sichtbar (Menü + Spiel); Taste **M** wie bisher.
- Alle Sounds laufen jetzt über einen Master-Gain `MASTER` (statt direkt `a.destination`) → Stummschalten wirkt sofort, auch auf gerade laufende Sounds.
- `setMuted(m)` setzt `muted`, den Master-Gain, das Knopf-Symbol und speichert in `localStorage('kk_muted')` (bleibt nach Neuladen erhalten, nur dieser PC).
- Test: tests/mute.py.

## Netzwerk: Lag & verlorene Eingaben behoben (26.11.2026, Teil 31)
Problem (Spieler): starkes Laggen, viele Befehle kommen nicht an. Mit einem Lag-Proxy (tools/lagproxy.js: Latenz, Jitter,
WLAN-Aussetzer) und tools/lagtest.py nachgestellt. Ursachen und Fixes:
1. **Kurze Tipper gingen verloren** (bei Jitter 4/10): Drücken+Loslassen kamen im selben Host-Frame an → Taste nie „gehalten“.
   Außerdem schickte der Client losgelassene Tasten als `undefined` (fiel aus dem JSON). Jetzt: Client schickt `!!`-Booleans
   und beim Loslassen die echte Haltedauer `du` (ms). Host (`netRelayMsg`/`remoteInput`) hält die Taste so lange in **Spielzeit**
   (`r.hs` bereits gehalten, `r.rem` Rest) → Laufen/Aufladen dauert exakt so lange wie beim Spieler.
2. **Eingaben am Zuganfang verloren**: Client sendete nur, wenn seine (verzögerte) Ansicht schon „mein Zug“ zeigte. Jetzt sendet
   jeder Client mit eigenem Team immer; `turnInput` verwirft Tastendrücke von Spielern, die gerade nicht dran sind.
3. **Ruckeln/Stocken beim Gast**: fester 70-ms-Puffer war für WLAN zu knapp. Jetzt adaptiv: `NET.delay` = 95%-Verspätung der
   letzten 100 Snapshots + Snapshot-Intervall (60–320 ms), steigt schnell, sinkt langsam.
4. **Sekundenlanger Rückstau**: Snapshots (L|) stauten sich in OS-/WLAN-Puffern (Server sah nur `writableLength`).
   Jetzt Flusskontrolle per Bestätigung: Empfänger schickt alle 50 ms `A|anzahl`; Server leitet L-Nachrichten nur weiter, wenn
   höchstens 12 unbestätigt sind (sonst verwerfen, der nächste Stand ist eh aktueller). Gleiches für den Upload des Hosts
   (Server bestätigt dem Host). Server reicht L-Nachrichten als `L|` weiter (Client zählt sie). Wichtige R-Nachrichten
   werden nie verworfen und warten nicht mehr hinter alten Ständen.
5. **Langsamer Host = Zeitlupe für alle**: dt war auf 33 ms gekappt → unter 30 FPS lief das Spiel langsamer. Jetzt bis zu 3
   Teilschritte pro Frame (`frame()`), Spiel bleibt in Echtzeit (getestet mit 5× CPU-Drossel: 18 s Spielzeit in 20 s).
Ergebnisse (Jitter 15+40 ms): Tipper 10/10 (vorher 4/10), Gast-Stocken ~1 % der Frames (vorher ~10–47 %).
**Wichtig:** server.js neu starten und alle Browser neu laden (Server und Seite gehören zusammen).
Tipp für Spieler: Host = stärkster Rechner, möglichst per Kabel.

## Freezes behoben + Sicherheitsnetze (26.11.2026, Teil 32)
Problem (Spieler): Spiel blieb bei allen hängen. Untersucht mit Schnell-Dauerläufen (tools/freeze.py: Bot-Partien mit allen
SD-Arten, ~300 Updates pro Tick, meldet Ausnahmen, NaN-Werte und Phasen, die nicht enden). Gefundene Ursachen:
1. **Brennender Ölteppich komplett weggesprengt** → `oilY()` lieferte `undefined` → Flammen mit y = NaN, die nie verschwinden
   → Zug endete nie. Fix: `stepOil` überspringt leere Teppiche, `oilY` hat Rückfallwert.
2. **Figur rutscht am Steilhang gegen eine stehende Figur** → wird zurückgeschoben, rutscht wieder hin – endlos.
   Fix in `slideContact`: angelehnt an eine stehende Figur = liegt still; zusätzlich Zeitgrenze `u.slideTime` > 8 s.
3. **Figur liegt auf einer anderen Figur in einer Mulde** und kommt nicht herunter. Fix in `unitBumps`: nach 0,8 s steht sie
   auf der anderen Figur (`u.perch`), `physUnit` hält sie dort, solange die untere Figur steht.
4. (Megabombe mit ungültiger Position – Quelle nicht reproduzierbar, wird jetzt vom Wächter entfernt.)
Sicherheitsnetze:
- **Hauptschleife fehlerfest**: `frame()` plant den nächsten Frame zuerst und fängt Fehler (`frameCrash`). Früher beendete
  jede Ausnahme `requestAnimationFrame` → Standbild beim Host = Freeze für alle. Wiederholt sich ein Fehler in der
  Spiellogik > 1,2 s, wird der Zug beendet bzw. die Wiederholung übersprungen. Fehler beim Zeichnen beenden keinen Zug.
  Kurzer Hinweis im Spiel „⚠️ Fehler abgefangen“, Details in der Browser-Konsole (F12). bgWorker ebenfalls abgesichert.
- **Wächter** `watchdog()` in `update`: entfernt Geschosse/Kisten mit NaN-Position, setzt Figuren mit NaN zurück, Geschosse
  > 45 s explodieren; Ruhephase > 15 s oder Phase deutlich über Zugzeit → `forceEndTurn()` (räumt auf, nächster Zug).
  Grund steht in der Konsole (`settleBlockers()`), z. B. „Figur X in der Luft … rutscht“.
Ergebnis: 36 Bot-Partien mit allen SD-Arten ohne Hänger (vorher ca. jede 5. Partie mindestens ein Hänger).

## Lobby: nicht alle Spieler sichtbar (26.11.2026, Teil 33)
Nachgestellt mit Host + 3 Gästen (tools/lobby.py). Ursachen/Fixes:
1. `renderRoom` übersprang die Platz-Liste, solange irgendein Element darin Fokus hatte – nach Klick auf „Hier spielen“,
   ✕ oder ein Dropdown blieb die Anzeige dauerhaft veraltet. Jetzt nur noch beim Tippen eines Namens (INPUT), Knöpfe/Auswahlen
   geben den Fokus nach dem Klick ab.
2. Wer beitrat, wenn kein Platz „offen“ war, bekam keinen Platz und tauchte in den Teams nicht auf. Server vergibt jetzt
   erst offene, dann abgeschaltete Plätze. Mitglieder ohne Platz stehen gelb unter „👀 Ohne Team“; der Host kann sie im
   Platz-Dropdown direkt zuweisen (neue Server-Nachricht `slotAssign {i, id}`).
**server.js neu starten.**

## Log-Funktion (26.11.2026, Teil 34)
Zum Eingrenzen der verbliebenen Hänger.
**Spiel (kraterkrieg.html, Modul `KLOG` ganz oben im Skript):**
- `klog(kategorie, text)` → Ringpuffer (5000 Zeilen), alle 3 s in `localStorage('kk_log')` gesichert; beim nächsten Laden
  als „vorige Sitzung“ (`kk_log_prev`) erhalten → auch nach Absturz/Neuladen abrufbar.
- Erfasst: Fehler (`error`, `unhandledrejection`, alle `console.error/warn` inkl. Wächter + abgefangene Fehler),
  Browser-Blockaden (PerformanceObserver `longtask` > 250 ms), Frames ohne Bild > 400 ms (kleine Ruckler zusammengefasst),
  Phasenwechsel (im Wächter), Waffeneinsatz (`useAmmo`), Spielstart/-ende, Wiederholungen, Netz (verbinden/trennen mit Code,
  Server-Nachrichten, Spielstart beim Gast, Daten-Lücken vom Host), Tab im Hintergrund.
- **Puls alle 5 s**: Zustand, FPS, Phase, Zug, Team, Figur, Zeit, Waffe, SD, Geschosse/Fallen/Partikel, bei Ruhephase
  `settleBlockers()`, Netzwerte (Puffer, delay, Snapshots, unbestätigt).
- **F8** (oder „📜 Log“ im Pausenmenü / Mehrspieler-Menü): lädt `kraterkrieg-log-NAME-ZEIT.txt` herunter und schickt eine Kopie
  an den Server (`{t:'log'}`).
- Gast: liefert der Host > 2,5 s keine Daten, erscheint „⏳ Der Host antwortet nicht (seit X s) – F8 speichert ein Log“.
**Server (server.js):** schreibt `logs/server-DATUM.log` (Start, Verbindungen mit IP, Namen, Räume, Plätze, Spielstart,
Trennungen mit Zahl verworfener Snapshots, Abstürze, Puls je Raum alle 30 s) und erkennt einen verstummten Host
(„HÄNGER? Host … schickt seit 3 s keine Spielstände“). Hochgeladene Spieler-Logs: `logs/client-NAME-ZEIT.txt`.
**Auswerten bei einem Hänger:** Server-Log zeigt, ob der Host verstummt ist (dann Host-Log ansehen: letzte [phase]/[waffe]/
[FEHLER]/[HÄNGER]-Zeilen und der letzte [puls]) oder ob nur ein Gast hängt (dann dessen Log: [netz]-Zeilen).
Test: tools/logtest.py (friert den Host 4,5 s ein, prüft Gast-/Host-/Server-Log und F8).

## Versionsprüfung: veraltete Seiten (26.11.2026, Teil 35)
Problem: Nach dem Update kam ein Gast in die Lobby, das Spiel startete bei ihm aber nicht. Ursache: Seine Seite war noch die
alte (nicht neu geladen; nach dem Server-Neustart verbindet sie sich automatisch neu). Die alte Seite verstand die neuen
`L|`-Snapshots nicht → blieb bei „Verbinde mit dem Spiel …“. Vermutlich hatte er auch beim „Hänger“ noch die alte Seite
(alte Version: jede Ausnahme stoppte die Hauptschleife → stehendes Bild).
Fix:
- server.js liefert die HTML mit eingesetzter Prüfsumme aus (`'__KK_BUILD__'` → md5 der Datei, `loadGame()`; liest die Datei
  bei Änderung neu → HTML-Updates brauchen keinen Server-Neustart mehr).
- Seite schickt `build` im `hello`. Passt sie nicht: Server antwortet `{t:'reload'}` (neue Seiten laden sich selbst neu)
  und `{t:'error'}` (ganz alte Seiten zeigen „Veraltete Spielversion – bitte neu laden (F5)“); veraltete Verbindungen
  dürfen keinem Raum beitreten. Steht im Server-Log („Veraltete Seite von IP …“).
- Client ignoriert unbekannte `X|`-Nachrichten, statt beim JSON-Parsen zu scheitern.
Test: tools/stale.py (Update + Server-Neustart bei offener Gast-Seite → lädt neu → Spiel startet).

## Hänger bei Wiederholungen im LAN (26.11.2026, Teil 36)
Analyse des Gast-Logs: Gast lief einwandfrei (60 FPS), der Host verstummte direkt nach einem Abschuss (Zug 16) → Wiederholung.
Ursache: `u.lastHitBy` (Statistik „zuletzt getroffen von“) verweist auf eine Figur. Haben sich zwei Figuren gegenseitig
getroffen, entsteht ein Ringverweis. `recordFrame` kopierte Figuren mit `{...u}` samt dieser Verweise → `JSON.stringify` der
Wiederholungsbilder (`k:'r'`) warf „Converting circular structure to JSON“. Ältere Host-Seiten ohne fehlerfeste
Hauptschleife froren dabei komplett ein; die aktuelle hätte die Wiederholung nach ~1,2 s übersprungen.
Fix: `recordFrame` kopiert Figuren ohne Objekt-Verweise (`lastHitBy`, `perch`, `lastDmgText`, `st` = null). `netRelay` fängt
nicht serialisierbare Nachrichten ab (Log-Eintrag „Netz: Nachricht … nicht sendbar“), statt zu werfen. Der normale Snapshot
war nicht betroffen (packt nur Einzelwerte). Gast zählt auch Wiederholungsbilder als Lebenszeichen des Hosts.
Tests: tools/replaycirc.py (gegenseitige Treffer + Abschuss mit Wiederholung im LAN), tools/lansoak.py (LAN-Botpartie mit
Wiederholungen, misst die größte Datenlücke beim Gast).

## Sudden-Death-Eröffnung (26.11.2026, Teil 37)
Kino-Intro beim Start des Sudden Death (~4,6 s, `SD_INTRO`), je Szenario eigene Inszenierung:
- **Gewitter:** Himmel wird dunkel, Wolkenwand rollt von oben herein, 4 Blitze quer über den Schirm mit Weißblitz + Donner.
- **Blutregen:** Blut läuft vom oberen Rand herab, pulsierende Herzschlag-Vignette, riesiges Dämonenauge öffnet sich
  (Schlitzpupille schaut umher, weitet sich beim Herzschlag), Blut tropft vom Titel.
- **Schneesturm:** Frost kriecht von den Ecken herein (Eisnadeln), zwei weiße Böen fegen in Windrichtung über den Schirm,
  Schneestriche, Heulen + Klirren; Reif auf dem Titel.
- **Nur Wasser (Flut):** Wasserwand steigt von unten mit Wellen und Blasen und zieht sich zurück.
Gemeinsam: Kinobalken, „SUDDEN DEATH“ wird mit Wackeln, Stoßwelle und Tiefton (`SFX.sdHit`) eingestempelt, dann Name +
Untertitel (`SD_TAG`), bei 1-LP-Modus der Hinweis „Alle Figuren haben nur noch 1 LP!“.
Technik: `startSuddenDeath` setzt `G.sdIntroT`/`G.sdIntroSeed`. `update()` läuft während `sdIntroOn()` nur `sdIntroStep`
(Töne zu festen Zeitpunkten, Partikel, Wolken) → Spiel, Zugzeit, KI pausieren. `drawSdIntro` zeichnet ganz oben (nach dem HUD,
das solange ausgeblendet ist; auch das Zug-Banner wartet). Das SD-Wetter blendet über `sdIntroFade()` weich ein.
Alles Zufällige über `sdRnd(i)` aus dem Seed → im LAN identisch; Snapshot `g.sdIntroT`, `g.sdIntroSeed`, der Gast interpoliert
`sdIntroT` zwischen Snapshots. Neue Töne: `SFX.heart`, `SFX.howl`, `SFX.flood`, `SFX.sdHit`.
Tests: tools/sdintro.py (Filmstreifen aller Szenarien), tools/lan_sdintro.py (Pause + LAN-Synchronität).

## Bis zu 8 Teams (26.11.2026, Teil 38)
- `MAXT = 8` (Spiel und server.js). 4 neue Teamfarben in `TEAMCOL`: Lila, Orange, Türkis, Pink. `DEF_TYPE`/`DEF_SPECIES`
  (affe, katze, ente, igel, hoernchen, dino, ziege, fuchs), `VOICE_PITCH`, `TEAMSP` auf 8 erweitert.
- Lokales Menü: 8 Team-Zeilen, 5–8 hinter „▾ Teams 5–8 anzeigen“ eingeklappt (Klasse `.extra`, `#teams.showAll`); klappt
  automatisch auf, wenn dort Teams aktiv gespeichert sind. Speichern/Laden der Teams für 8 Einträge.
- Server: Räume haben 8 Plätze (`TEAM_NAMES` 8, Plätze 5–8 anfangs „aus“; neue Spieler bekommen offene, dann abgeschaltete
  Plätze → bis zu 8 Spieler). Alle Platz-Befehle prüfen `m.i < MAXT`.
- Raum-Ansicht: abgeschaltete Plätze 5–8 für den Host einklappbar („▾ Weitere Plätze anzeigen“); aktive Plätze immer sichtbar.
- HUD: Teamnamen werden verkleinert, statt in den Lebensbalken zu ragen.
- Tipp: Bei 6–8 Teams Kartengröße „Groß“ bzw. weniger Einheiten pro Team wählen.
Tests: tools/eight.py (lokal 8 Bot-Teams bis zum Sieg), tools/lan8.py (Host + 5 Gäste + 2 CPU), tools/lobby4.py.
**server.js neu starten.**

## Figurenwechsel als Waffe + KI: Wechsel, Ausbruch, Schrotflinten-Stellung (27.11.2026, Teil 39)
**Figurenwechsel (Waffe `switch`, 🔄, Index 28, Kürzel Tab):** Standard 2× pro Spiel (auch in „Nur Grundwaffen“; „Alles
unendlich“ = ∞; Kisten 0.6). `tryUnitSwitch`: nur vor dem ersten Schritt, am Boden, ohne Seil. Der erste Wechsel im Zug
kostet 1 Ladung und setzt `G.switchOpen` → danach blättert Tab frei weiter bis zum ersten Schritt. Auslösen per Tab oder
🔄 in der Waffenleiste wählen + Leertaste (danach zurück zur vorigen Waffe, `G.prevWeapon`). Meldungen über `switchMsg`.
Hilfezeile zeigt den Zustand; `switchOpen` im Snapshot.
**KI:**
- `aiSwitchChoice` (einmal zu Zugbeginn, `ai.swChecked`): vergleicht `planShot` aller Figuren (Abzug für eingeschlossen /
  wassernah); wechselt bei klarem Vorteil (> +18 und > 1,5×, 85 %). Phase `switch` drückt Tab bis zur Zielfigur.
  Kostet ~30 ms pro Figur, einmal pro Zug.
- **Eingeschlossen** (`aiPocketAt`: Flutfüllung auf 6-px-Raster; kein Himmel, kein Rand, kein Wasser und < 1100 Zellen):
  `aiEscapePlan` sucht mit dem Bohrer (Winkel −0,3…1,46, beide Richtungen, Reichweite ~220 px) bzw. Presslufthammer (bis 90 px
  nach unten) den kürzesten Weg in eine **offene** Gegend (Ziel darf keine andere geschlossene Höhle sein), nach oben bevorzugt.
  Wird genutzt, solange kein sehr starker Angriff (Wert ≥ 70) möglich ist. Bohrer/Hammer stoppen automatisch, sobald die Figur
  draußen ist (`aiInput`, Zweig `G.fired && !G.canFire`).
- **Schrotflinte:** Gibt es nach dem 1. Schuss keine freie Linie mehr, sucht `aiShotgunSpot` per `aiWalkPath` eine erreichbare
  Stelle (±220 px) mit Sichtlinie, Phase `sgwalk` läuft hin (Sprung bei Hindernis, bleibt stehen, sobald unterwegs eine Linie
  frei ist), dann zielen + 2. Schuss.
Tests: tools/switch.py (Mensch), tools/aisw.py (KI-Wechsel), tools/aiesc.py (Ausbruch 5/5), tools/aisg.py (Schrotflinte).

## Tentakel: Kamera + Peitschen, neue Fraktionen Delphine & Schnecken (27.11.2026, Teil 40)
- **Kamera:** `camFoe` ignoriert Boden-Tentakel (`sdtent`) → kein automatischer Schwenk mehr, keine verlorene Zugzeit.
- **Tentakel peitschen:** `sdTentAngle(f, t)` – ausholen, Hieb, danach wildes Hin- und Herpeitschen über die volle Breite
  (cos-Schwingung ~0,77 s), am Ende einziehen. `SDT_END` 3,1 → 3,9 s. Trefferfenster über die ganze Peitschphase (jede Figur
  weiterhin nur einmal pro Tentakel, 50 Schaden). Peitschen-Welle bis in die Spitze stärker (`sdTentPts`). Whoosh bei jedem
  Richtungswechsel. Winkel nur aus `t` → im LAN/Replay identisch.
- **Delphine** (`delfin`, „Delphinschule“ 🐬): blau mit hellem Bauch, kurze runde Flaschennase mit Lächeln, geschwungene
  Rückenflosse, Schwanzstiel mit waagerechter Fluke, Flossen statt Füßen; hohe Pfeif-/Klick-Stimme.
- **Schnecken** (`schnecke`, „Schneckentempo“ 🐌): großes Spiralhaus auf dem Rücken, Stielaugen auf Fühlern, ein Kriechfuß
  mit Schleimglanz + Schleimspur; tiefe, langsame Stimme. Namensschild 6 px höher (Platz für die Fühler).
- server.js: `SPECIES` um `delfin`, `schnecke` erweitert (sonst lehnt der Server die Auswahl ab) → **Server neu starten**.
- Minions wurden nicht umgesetzt (geschützte Filmfiguren).
Tests: tools/species2.py (Posen-Blatt), tools/tentflail.py (Peitschen + Kamera), tools/lan_teams3.py.

## 5 neue Fraktionen, Delphine auf der Fluke, Kopfbedeckungen (27.11.2026, Teil 41)
- **Neue Fraktionen** (SPECIES/STYLE, server.js-Whitelist erweitert → Server neu starten):
  `kobold` 🧌 Koboldbande (grün, große spitze Seitenohren, Knollennase, Warzen, brauner Kittel mit Gürtel, schiefer Zahn),
  `pinguin` 🐧 Pinguinparade (schwarz, weiße Gesichtsmaske + Bauch, oranger Schnabel und Füße),
  `frosch` 🐸 Teichtruppe (Glupschaugen auf Hügeln über dem Stirnband, breites Maul, Flecken, Schwimmfüße),
  `roboter` 🤖 Robo-Rotte (eckiger Kopf via `roundRect`, Bildschirm-Visier mit Leuchtaugen je Stimmung, Antenne mit
  Blinklicht, Seitenbolzen, Lautsprechermund, Status-LED),
  `pilz` 🍄 Pilzkolonie (roter Pilzhut mit weißen Punkten über dem Stirnband, cremefarbener Stiel-Körper).
  Minions bewusst nicht (geschützte Filmfiguren).
- **Delphine** stehen jetzt aufrecht auf der Schwanzflosse: Schwanzstiel nach unten, Fluke waagerecht am Boden (in der Luft
  schlägt sie), keine Füße; beim Laufen hüpfen sie deutlich (`oy` mit sin(anim·9)·3,6).
- **Kopfbedeckungen:** `HATS` (12: Zylinder, Cowboyhut, Partyhut, Wikingerhelm, Bommelmütze, Kappe, Bauhelm, Krone, Piratenhut,
  Kochmütze, Propellermütze, Blumenkranz), Farbe aus `HAT_COLS`. Auswahl `hatOf(u)`/`hatColOf(u)` aus `u.seed` → im LAN,
  in Replays und beim Absinken identisch. `drawHat(type, x, y, f, col, t)` zeichnet auf die Kopfoberkante (nach dem
  Stirnband, das sichtbar bleibt). Sonderfälle: Pilz → Hut auf dem Pilzhut, Roboter → auf dem eckigen Kopf, Schnecke/Frosch →
  Hut (0,82×) vor den Augen gezeichnet, Schneckenfühler seitlich am Hut vorbei, Froschaugen davor.
Tests: tools/sheet_all.py (alle Fraktionen + Hüte), tools/lan_hats.py (Host/Gast gleiche Hüte), tools/hatperf.py.

## Stirnband nur noch als Kopfbedeckung (27.11.2026, Teil 42)
Das Stirnband in Teamfarbe ist jetzt eine der 13 zufälligen Kopfbedeckungen (`HATS[0] = 'stirnband'`); `drawUnit` zeichnet
Band + Knoten nur bei `hatOf(u) === 'stirnband'`, `drawHat` überspringt es. Teams erkennt man am Namensschild (Teamfarbe).

## Spielmodi: FFA, Team Deathmatch, Capture the Flag, Missionen (27.11.2026, Teil 43)
**Auswahl:** `optMode` (Zeile „Spielmodus“ über der Teamliste, in `OPT_IDS` → im LAN synchron, gespeichert). `settings.mode` =
`ffa` | `tdm` | `ctf` | `missions`. `applyModeUI()` blendet die Allianz-Spalte ein (`.showAlly`, CTF nur A/B), zeigt den Modus-
Hinweis und tauscht die Kartenliste (`applyCtfMapUI`). `checkModeTeams()` prüft vor dem Start (≥ 2 Allianzen bzw. A und B).
**Allianzen:** Team-Feld `ally` (0–3; lokal `ta${i}`, LAN-Platz `slot.ally`, Server nimmt `slotSet {ally}` nur vom Host an →
**server.js neu starten**). `setupAlliances()` füllt `TEAMALLY` (FFA/Missionen: 100+idx = jeder für sich), `isFoe`/`sameSide`
ersetzen in KI, Schadens-/Kill-Statistik und Schaf-Logik den reinen Teamvergleich. `interleaveTeams()` sortiert die
Zugreihenfolge A, B, A, B. Spielende: `aliveSides()` ≤ 1; `gameOver(t, end)` kürt die ganze Allianz. HUD: Buchstabe vor dem
Teamnamen, farbiges Abzeichen am Namensschild. Init an Gäste enthält `ally`.
**Capture the Flag:** Karten `CTF_MAPS` (🏰 Zwei Burgen, 🏝️ Inselduell mit Trittinseln, 🕳️ Höhlenfestung ohne Säulen/Gruben):
linke Hälfte erzeugen, `ctfBase()` (Plateau, dicker Turm mit Zinnen außen, überspringbare Brüstung innen), dann `mirrorMask()`.
`MAP.ctf` gesetzt, Höhle bleibt `MAP.type = 'hoehle'` (Rückwand, kein Luftschlag). Keine Ölpumpen in den Basen.
Start auf der eigenen Hälfte. `G.ctf = {score, goal: 2, flags[{side, hx, hy, x, y, st 0 Basis|1 getragen|2 liegt, c}]}`,
`ctfStep()` (aufheben bei Berührung durch Gegner, Träger tot/gepackt → fällt, im Wasser → Basis, eigene Flagge berühren →
zurück, Sprung > 70 px (Teleport) → Flagge bleibt liegen, Eroberung an der eigenen Basis, Ziel erreicht → Zug endet,
`modeCheckEnd()` → Sieg). Zeichnen `drawCtf` (Basisring, Fahnen, Fahne auf dem Rücken des Trägers), HUD `drawCtfHud`.
KI: `aiCtfTarget` (heimtragen / nahe Flagge holen / eigene zurückholen), `aiCtfAdvance` (vorrücken, eigenen Träger begleiten,
Dieb jagen; Teleport direkt zur Flagge), Flaggenträger werden bevorzugt beschossen. Snapshot `g.ctf`.
**Missionen:** `G.ms = {limit: 12, t: {idx: {pts, done, m, last, dmg}}}`. `missionNew()` wählt gewichtet: Figur erledigen (+30),
2 Kisten sammeln (+20), 60 Schaden in einem Zug (+15), Treffer mit bestimmter Waffe (+15/20), Gegner ertränken (+25),
⭐-Markierung erreichen (+15). Haken: `missionOnDamage` (in `damage`), `missionOnKill` (in `creditKill`, +10 je Gegner-Kill),
`missionOnCrate` (in `pickCrate`), `missionStep` (Markierung). Zugbeginn `missionTurnStart` (neuer Auftrag, Verfall nach 3
eigenen Zügen). Ende nach Runde 12 (`missionCheckEnd`, Runde wird zu Ende gespielt) oder wenn ein Team übrig ist;
`missionWinner` (Punkte + 5 je Überlebendem + 20 für das letzte Team) mit Punktetabelle. HUD: Runde x/12 oben, Auftrag oben
mittig, ⭐-Punkte in der Teamliste, Markierung + 🎯 am Zielgegner. KI: läuft zur Markierung, bevorzugt Missionswaffe,
Missionsziel und Kisten. Snapshot `g.ms`.
Tests: tools/tdm.py, tools/ctf.py (3 Karten), tools/ctfcap.py (Eroberung → Sieg), tools/ctfmaps.py, tools/missions.py,
tools/misshud.py, tools/lan_modes.py (alle Modi im LAN).

## Missionen belohnen mit starken Waffen (27.11.2026, Teil 44)
Erfüllte Aufträge geben zusätzlich zu den Punkten eine starke Waffe: `missionRewardWeapon()` zieht gewichtet aus
`MISSION_REWARDS` (Luftschlag, Lenkrakete, Super-Schaf, Dynamit, Megabombe, Buddha, Splittergranate, Mörser, Flammenwerfer,
Erdbeben, Scharfschützengewehr; Geheimwaffen je 0,1 → zusammen ~3 %). Vergabe über `grantWeapon(team, id, x, y, prefix)`
(gemeinsam mit `pickCrate`, inkl. Geheimwaffen-Banner; `randomCrateWeapon()` = Kisten-Pool). Die gewonnene Waffe ist für das
Team **sofort** einsetzbar, auch vor ihrer Freischalt-Runde: `team.free` (Liste von Waffen-IDs), berücksichtigt in
`weaponLocked()`, im Snapshot (`tm[].free`). Anzeige „+Punkte ⭐ + 🎁 starke Waffe“.
Tests: tools/msreward.py (Belohnung + Verteilung), tools/msfree.py (sofort frei).

## Seil, Schubsen, Drehpunkt, Lenkrakete, Bohrer, Tastenbelegung (01.12.2026, Teil 45)
Ab hier liegt das Projekt im GitHub-Repo **Jaynism/Kraterkrieg**; Updates kommen dort als Commits.
- **Ninja-Seil:** `ropeOk` nur noch bei Wurf-/Abwurfwaffen (Granate, Splittergranate, Dynamit, Landmine, Brandflasche).
  Schrotflinte, Scharfschützengewehr und Flammenpfeil sind am Seil (und am Fallschirm) gesperrt.
- **Kein Schubsen durch eigene Bewegung:** in `unitBumps()` gilt `selfMove = mover === G.cur && !mover.knocked`.
  Dann gibt es keinen „Kegel“-Stoß, die andere Figur wird weder verschoben noch beschleunigt, nur die bewegte Figur wird
  gebremst bzw. herausgeschoben. Getroffene (knocked) Figuren schubsen weiterhin (Kettenreaktionen bleiben).
- **Drehpunkt:** `drawUnit` dreht in der Luft (knocked/Salto/Rutschen) um die Körpermitte `UNIT_PIVOT = -1.5` statt um die
  Füße; Stauchen/Strecken bleibt an den Füßen verankert. Am Boden (Wackeln, Tritt) weiterhin um die Füße.
- **Lenkrakete neu:** `target:true, charge:true`. Schritt 1 Zielmodus (`wTarget()`/`isTargeting()`), Klick bzw. Leertaste
  setzt `G.homeTgt` (in `fireTarget`, kostet nichts). Schritt 2 wie Bazooka (`fire()` → `makeProj(u,'homing',…)`, Wind +
  Schwerkraft). Nach `HOME_DELAY = 0.7` s erfasst sie das Ziel (`p.locked`, Tempo auf 240 gedrosselt), schwenkt mit ≥ 7 rad/s
  ein (nah am Ziel enger), beschleunigt bis 720 und explodiert spätestens am Zielpunkt (auch in der Luft). Waffe neu wählen
  = Ziel verwerfen. Zielmarke `drawHomeMark` (blau beim Zielen, rot sobald gelenkt). Sync: `g.homeTgt`, `PK` += `home`,
  `locked`. KI: Zielphase → `aiHomingAngle()` (steilster freier Winkel) → normales Zielen/Aufladen.
- **Bohrer:** Winkel auf ±45° begrenzt (`BORER_MAX`), beim Zielen und beim Abfeuern; KI-Ausbruch sucht nur noch in diesem Bereich.
- **Tastenbelegung:** `KEYDEF` (Aktion, Text, Standardcode, Gruppe), `KEYS` (aktuell, localStorage `kraterkriegKeys`,
  Beschriftung nach Layout in `kraterkriegKeyLbl`). Panel `#keys` (Menü-Knopf „⌨️ Tastenbelegung …“, im Pause-Menü
  „⌨️ Tasten“). Belegte Taste → Tausch; fest: Ziffern/Shift+Ziffern, Esc, F2, F8, Panik-Taste. `readInput` nutzt
  `kHeld/kJust`, Keydown `keyIs()`. Anzeige: `kl(aktion)`, Waffenleiste `HOTKEY`, HUD-Hilfe über `keyText()`,
  Hilfetabelle über `kbd[data-k]` + `updateKeyHelp()`. Gamepad unverändert.
Tests: tools/t45.py (Seil, Schubsen, Bohrer, Lenkrakete), tools/pivot.py, tools/homacc.py (Trefferquote Lenkung ~85 %),
tools/aihoming.py, tools/lan_homing.py, tools/keys.py.

## Kicken, lange Namen, Waffen-Tooltips, Megabombe mit Atompilz (01.12.2026, Teil 46)
- **Kicken:** Server-Nachricht `{t:'kick', id}` (nur Host, nicht sich selbst) → `leaveRoom(t, true)` (Platz wird frei,
  Chat „… wurde vom Host aus dem Raum geworfen.“), dann `closed` mit Grund an den Gekickten, der in der Raumliste landet.
  Er darf wieder beitreten (kein Bann). Client: `netKick(id)` mit Rückfrage; 👢-Knöpfe hinter jedem Mitglied in der
  Raumleiste und an belegten Plätzen (nur beim Host). Raumplätze haben eine breitere Steuerspalte (`#roomSlots .team`).
- **Namen bis 36 Zeichen:** `NAME_MAX = 36`; Spieler-, Team-, Platz- und Raumnamen (HTML `maxlength`, Server `clean(…, 36)`).
  Team-Leiste unten links: Namensspalte passt sich an (max. 260 px, Schrift notfalls bis 9 px), Balken dahinter.
- **Tooltips:** `WDESC` (Kurzbeschreibung je Waffe), `drawWeaponTip()` zeichnet beim Darüberfahren ein Kästchen mit
  Pfeil über dem Feld: Name + Taste, umbrochene Beschreibung (`wrapText`), Munition/🔒-Runden, ggf. „am Seil nicht einsetzbar“.
- **Megabombe:** Abstandszünder in `stepProj` (`MEGA_AIR = 34` px über Boden/Wasser/Figur) → Luftdetonation.
  `resolveProj` erzeugt danach `mushroomFx()` (Partikel `{mush:true}`, `MUSH_T = 5.5` s) und das Ereignis `{t:'mush'}`
  (LAN-Gäste, LAN-Replay, lokales Replay). `drawMushroom()`: Blitz, Glühen, Staubring, Stiel aus Wülsten, rollende Kappe;
  Farbe glühend → Rauchgrau, blendet am Ende aus. Bei „Grafik: schnell“ weniger Wülste, Pilz wird nie weggekürzt.
Tests: tools/lan_kick.py, tools/tip.py, tools/megadbg.py (Bildfolge des Pilzes), tools/mega.py.

## Realistischerer Atompilz, Röntgen-Skelett (01.12.2026, Teil 47)
- **Atompilz neu** (`drawMushroom`, `MUSH_T = 7` s): weiche Rauchballen mit Licht von oben (`mushPuff`, radiale Verläufe statt
  Comic-Kontur), Farbe von Glut (orange/gelb) zu Rauchgrau (`mix3`). Ablauf: weißgelber Feuerball → Stiel als Säule mit
  nach oben wandernden Wirbeln (unten glüht es länger) → Kappe als rollender Ringwirbel (hinten/Kuppel/vorne) mit Glut an der
  Unterseite → Kondensationsring (Wilson-Wolke) in den ersten 2 s → Bodenwelle aus Staub in Geländefarbe, die nach außen
  rollt. Aufstieg bremst ab, Wind verweht die Kappe leicht (`p.wind`), am Ende löst sich alles auf. Nachts beleuchtet
  der Pilz die Umgebung (`drawMoodOverlay`).
- **Röntgen-Skelett:** `setXray(u, t)` setzt `u.xrayT` (Standard 1,3 s), `xrayOn()` blinkt ca. 6,5×/s; `drawUnit` zeichnet
  dann statt Körper/Hut `drawXray()`: durchscheinender, blau leuchtender Umriss mit zitternden Knochen und Schädel.
  Ausgelöst durch Megabombe (alle im Radius, 1,6 s), Taser-Treffer, Stromschlag in Pfützen, Blitze (Sudden Death,
  Debug) und den Zugriff des Donnervogels. `xrayT` läuft wie `hurtT` ab und ist im Snapshot (`UF`).
Tests: tools/megadbg.py (Bildfolge), tools/xray.py.

## Wiederverbindung, weniger Bandbreite, Replay-Häkchen (01.12.2026, Teil 48)
Ursache des „Crashs“ beim 8-Spieler-Test: Riss die Verbindung des Hosts kurz ab, schloss der Server den Raum sofort für alle
(Spielstand liegt nur beim Host). Dazu kam sehr hoher Datenverkehr (Replays bis ~600 KB/s je Gast).
- **Server – Gnadenfrist:** Jeder bekommt in `welcome` ein `token` (Browser: `sessionStorage.kkToken`). Bricht die Verbindung
  eines Raummitglieds ab (ohne `leave`/Kick), ruft `onClose` `goAway()` auf: Eintrag in `away` (token → id/name/room/host),
  Platz bleibt `GRACE_MS = 60 s` reserviert, Chat-Hinweis, an Gäste `{t:'hostAway', secs}` bzw. an den Host `{t:'memberAway'}`.
  `hello` mit `resume: token` → `resume()`: neue Verbindung übernimmt ID/Namen/Raum (`welcome` mit `resumed:true`), danach
  `hostBack` bzw. `memberBack`. Hängt die alte Verbindung noch (Abbruch nicht bemerkt), wird sie ersetzt (`replaced`).
  Host mit neu geladener Seite (`hasGame:false`) → Raum wird mit Hinweis geschlossen. Nach Ablauf: normales `leaveRoom`.
  Tote Verbindungen: Ping alle 5 s, nach 15 s Stille getrennt (vorher 60 s); App-Lebenszeichen `{t:'ping'}` alle 2 s.
  `roomFull().members[].away` markiert Abwesende; `onClose` löscht nur den eigenen Map-Eintrag.
- **Client:** `ws.onclose` im Raum/Spiel → bis `RECONNECT_S = 58 s` jede Sekunde neu verbinden (`NET.reconnecting`). Kommt
  6,5 s nichts vom Server, wird die Verbindung aktiv neu aufgebaut. Host pausiert solange (`netHold()` in `frameBody` und
  Hintergrund-Worker), nach Rückkehr `sendInit('all')` (Gäste laden Gelände/Stand neu). Gast weg → Host lässt den Computer
  spielen (`t.cpu = true, t.away = true`), bei Rückkehr zurück + `sendInit(id)`. Gast lädt neu → Seite geht automatisch in
  die Lobby (`sessionStorage.kkInRoom`) und landet wieder im Spiel. Host: Warnung beim Schließen/Neuladen (`beforeunload`).
  Banner `drawNetBanner()` (eigene Verbindung weg / Host weg mit Countdown).
- **Bandbreite:** `SNAP_HZ` 40 → 25. `netDelta()`: Figuren (gepacktes Array) und die Teile `STICKY` (p, c, m, f, tx, tr, pm,
  ol, pd, tm) werden weggelassen (`0` bzw. fehlend), wenn sie 3 Stände lang gleich waren; jede Sekunde bzw. nach
  `sendInit` ein Schlüsselbild (`kf`). Gast ergänzt beim Empfang aus `NET.lastRecv`, ohne Vorgänger wartet er aufs nächste
  `kf`. Replay-Bilder per `packFrame()` (Figuren wie `packUnit`, Gast entpackt mit Team/Name/Seed aus `NET.units`).
  `UB` += `grabbed`. Gemessen (8 Teams, 1 Gast): Spiel ~12 KB/s statt ~125 KB/s, Replays ~32 KB/s statt ~600 KB/s.
  `NET_DELAY_MIN` 60 → 80 ms (passend zu 25 Hz).
- **Replay-Häkchen** `#optReplayOn` in der Modus-Zeile (Lobby/Menü): Kurzform für `optReplay` (aus ↔ zuletzt gewählte Art),
  wird mit den Raum-Einstellungen synchronisiert (`syncReplayChk`), für Gäste gesperrt.
Tests: tools/lan_reconnect.py (Gast weg, Host weg, Ersetzen, Neuladen Gast/Host, Häkchen), tools/lan_bw.py, tools/soak8.py.

## Host-Wechsel (01.12.2026, Teil 49)
Ist der Host 15 s weg (`MIGRATE_MS`), übernimmt der dienstälteste noch verbundene Teilnehmer (Beitrittsreihenfolge
`r.members`) als Host; das Spiel läuft ab dem Beginn des unterbrochenen Zugs weiter.
- **Sicherung:** `startTurn()` ruft beim Host zuerst `netBackup()` auf (alles liegt still): `makeBackup()` = Karten-Seed,
  `CARVES`, Einstellungen, alle Figuren/Teams/Kisten/Minen/Öl/Pumpen/Pfützen, `G` (ohne Laufzeit-Verweise), Wasser, Wind.
  Verweise werden als Index gespeichert (`bkClone`/`bkTop`: `{$u|$t|$o|$c: i}`, Infinity `{$inf}`), `bkRevive` stellt sie
  wieder her. Größe ~11–15 KB, 1× pro Zug als `{k:'bk'}` an alle; Gäste merken sich `NET.backup`. `sendInit` schickt die
  letzte Sicherung (`NET.lastBk`) mit, damit auch (wieder) Beigetretene übernehmen können.
- **Server:** `goAway` des Hosts startet `a.mtimer` → `migrateHost(r, a)`: `r.host` = neuer Host, `a.host = false`,
  `{t:'hostChanged', host, name, old, oldName}` an alle, Chat-Hinweis. Lädt der Host die Seite neu (`hello` mit
  `hasGame:false`), wird sofort übergeben (`force`) und er steigt als Gast wieder ein; nur ohne andere Spieler wird der
  Raum geschlossen. Kommt der alte Host später zurück, ist er normaler Spieler (`memberBack` → Team zurück, `sendInit`).
- **Client:** `hostChanged` an mich → `hostTakeover(old)`: Karte neu erzeugen + Geländeänderungen, Stand aus der Sicherung,
  Team des alten Hosts spielt der Computer (`cpu + away`), `startTurn()` (gleiche Mannschaft wie im abgebrochenen Zug),
  `sendInit('all')`. Ohne Sicherung: zurück in den Raum, neuer Host kann neu starten. Alter Host, der als Gast
  zurückkehrt, verwirft sein lokales Spiel und wartet auf `init`.
Tests: tools/lan_migrate.py (Host weg → Anna übernimmt, Spiel läuft weiter, alter Host kommt als Gast zurück),
tools/bkround.py (Sicherung/Wiederherstellung in FFA, Missionen, CTF), tools/lan_reconnect.py (Host lädt neu → Gast übernimmt).

## Debug: Replays aus, Landen auf Figuren (02.12.2026, Teil 50)
- **Debug-Fenster (F2) → Waffen & Zug → „🎬 Replays aus“** (`DBG.noReplay`): `wantReplay()` liefert dann immer false;
  eine gerade laufende Wiederholung wird sofort übersprungen (`dbgReplayToggled`). Bleibt aktiv, auch wenn das
  Debug-Fenster geschlossen wird, bis man es wieder ausschaltet.
- **Abstoßen beim Draufspringen behoben:** In `unitBumps()` kappte „wer oben liegt, rutscht herunter“ die Fallgeschwindigkeit
  schon auf 30, danach wurde die alte Annäherung `vrel` nochmals abgezogen → Trampolin (bis −312 px/s, Landung bis
  136 px daneben). Jetzt wird die Annäherung danach neu berechnet (`vr2`). Zusätzlich: wer auf einer Figur landet
  (nicht getroffen), rutscht höchstens mit 70 px/s herunter (`slideOffT` 0,5 s). Ergebnis: Landung direkt daneben (~21 px).
Tests: tools/dropon.py, tools/dbgreplay.py.

## Abwechslungsreichere Karten (02.12.2026, Teil 51)
- **Neue Kartentypen:** `gipfel` Hochgebirge (`genPeaks`: 3–7 sehr hohe, leicht schiefe Spitzen bis ~650 px, gezackter Grat,
  Felsvorsprünge an den Flanken, Höhlen) und `canyon` Canyon & Tafelberge (`genCanyon`: Hochebene, Tafelberge mit Stufe,
  Schluchten bis ans Wasser, Felsbögen darüber, Überhänge). In `MAPTYPES`, Menü und Zufallsauswahl; Hintergrund „spitz“.
- **Zusatzformen** `addFeatures(type)` auf allen offenen Karten (nicht Höhle/CTF): spitze Felsnadeln (teils mit Nebennadel,
  nur auf ebenem Grund) und Felsnasen/Überhänge an Kanten.
- **Mehr Objekte:** Deko-Dichte W/95 → W/62, neue Kleinobjekte `drawDeco2` (Pilze, Zaun, Blumen, Schädel, Amphoren, Eiskristalle,
  Lavarisse, Flaggen, Antennen …) und 1–3 **Bauwerke** je Karte `drawStructure` (Säulenruine, Wachturm, Stufenpyramide,
  Obelisk, Iglu, Eiskristall, Basaltsäulen, Antennenschüssel, Landefähre, Maya-Tempel, Urwaldriese, Holzhütte, Riesenlolli,
  Lebkuchenhaus, Stelzenhütte, Riesenpilz) – wie Deko fester, zerstörbarer Untergrund mit Comic-Kontur.
- **Neue Welten:** Dschungel (Regen häufig, Glühwürmchen `motes`), Herbstwald (fallendes Laub `leaves`), Süßwarenland
  (Zuckerguss, Schokoladenfels mit Streuseln `sprinkles`, Schokosee), Giftsumpf (meist Nebel, Giftsporen `spores`).
  Wetterlisten in `WOK` (unbekannte Welt → klar).
Alles läuft im Karten-Zufall (`mulberry32`), Gäste erzeugen dieselbe Karte (geprüft per Masken-Hash).
Tests: tools/mapsheet.py (Übersichtsbilder), tools/mapgame.py (Bot-Partien je Kombination), tools/lan_maps.py.

## Organischere Karten (02.12.2026, Teil 52)
- **`organicPass(amp)`** nach Grundform + Zusatzformen (nicht CTF, damit gespiegelt/fair): Domain-Warp des Geländes mit
  glattem Wertrauschen (zwei Gitter 70 px / 23 px, bilinear + smoothstep; Versatz amp, vertikal 70 %), danach
  Abrunden per Kastenweichzeichner r = 3 über Summentabelle + Schwelle, unterste 30 Zeilen bleiben zu. Zum Schluss werden
  Fels- und Lochkrümel unter 350 px entfernt (Flood-Fill). Stärke: Höhle 6, Schwebende Inseln 4, Canyon/Hochgebirge 9, sonst 8.
  Kosten ~0,4–0,8 s pro Kartenerzeugung.
- Hochgebirge: Gipfelprofil Kosinus-Glocke statt Dreieck, Unebenheit aus Wellen statt Sägezahn, Felsvorsprünge als
  rundliche Wülste aus der Flanke. Felsnadeln als Hoodoo (breiter Fuß, Wülste, nach oben gebogen, runde Kuppe),
  Überhänge als Wülste. Canyon: Wände und Tafelberg-Stufen flacher auslaufend, Felsbögen breiter.
Tests: tools/mapsheet.py, tools/mapgame.py, tools/lan_maps.py (Host/Gast identisch).

## Vertikale Vielfalt, neue Inselgruppe (02.12.2026, Teil 53)
- **`addLayers(type)`** für offene Karten (nicht Höhle/Schwebend/CTF): gewundene Wurmgänge im Gestein mit Kammern (zweite
  Ebene unter der Oberfläche, Eingänge entstehen von selbst), Felsgruppen hoch in der Luft (dritte Ebene, nur wo ≥ 380 px
  Luft ist) und Terrassen an steilen Hängen. Läuft vor `organicPass`.
- **Inselgruppe neu** (`genIslands`): jede Insel hat einen Typ – Vulkankegel (mit Krater/Höhle), Doppelgipfel, Atoll mit
  Lagune, Felsbogen-Insel (Durchgang), Klippeninsel mit Grotte; dazwischen Brandungspfeiler mit runder Kappe oder flache
  Felsen; schwebende Inseln in verschiedenen Höhen.
- Felsnadeln (`addFeatures`) nur noch auf massivem Grund (nicht auf schwebenden Inseln).

## Atompilz sitzt auf dem Boden (02.12.2026, Teil 55)
- `resolveProj` (Megabombe): Pilzfuß = `groundBelow(p.x, p.y)` **nach** dem Krater (vorher Zündpunkt + 40 px → schwebte über
  dem frisch gesprengten Krater). Test: tools/megaground.py (Pilzfuß ≈ Boden).

## Sudden Death „Vulkanausbruch“ (02.12.2026, Teil 54)
- Neues Spektakel `eruption` (`SD_NAMES`, Auswahl „🌋 Vulkanausbruch“, im Zufall enthalten, Debug-Knöpfe „🌋 Vulkanausbruch“
  und „🪨 Lavabrocken“). Wie Gewitter/Blutregen ohne „alle auf 1 LP“ (`SD_DMG`).
- **Brocken:** `sdStep` → etwa alle 30 s Zugzeit (26–34 s) (`G.sdRockT`, läuft über Züge) eine Salve aus 1–3 `spawnLavaRock()`: Projektil
  `lavarock` fällt schräg von oben (oft in der Nähe der aktiven Figur), Feuerschweif/Rauch, Aufprall = Explosion r 30 /
  22 Schaden (`LAVAROCK`) + 5 kleine Flammen (`flame`) → mittlerer Schaden (~20 pro Brocken). Gezeichnet in `drawProj`.
- **Lava statt Wasser:** `lavaWaterK` blendet in `drawWater` ein (Glutverlauf, Krusten, Blasen, heller Rand), Spritzer orange
  (`splashCol`), Text „… verglüht in der Lava“. Das Wasser steigt wie bei jedem Sudden Death.
- **Hintergrund:** `drawEruptionBg` (vor den Parallax-Ebenen): großer Vulkan mit Lavaflüssen, Krater, Lavafontäne
  (`eruptBlobs`, stärker während Brocken fallen), Aschewolke, Glut. Himmel (`skyCols`), Ebenen (`layerCol`) und Wolken
  werden dunkel-rot/aschgrau; Bildschirm-Ebene: roter Dunst, fallende Asche, aufsteigende Funken (`drawSdAmbient`).
- **Eröffnung:** Vulkan wächst in der Bildmitte, zwei Explosionen mit Blitz und Lavabrocken in Bögen, Grollen/Donner.
Alles läuft über die bestehenden Wege (Projektile im Snapshot, `G.sdKind`), Gäste sehen es identisch.
Tests: tools/erupt.py, tools/erupt2.py, tools/lan_erupt.py.

## Sudden Death „Die Tiefe erwacht“ (02.12.2026, Teil 56)
Eigenes Monster (gepanzerter Stein-Aal mit rundem Steinzahn-Maul und zwei glühenden Augen) – bewusst kein Film-Design.
- `deep` in `SD_NAMES`/Auswahl/Zufall/`SD_DMG`, Debug „🕳️ Die Tiefe erwacht“ und „🐍 Monster jetzt“.
- `sdStep`: `G.deepT` etwa alle 30 s Zugzeit (26–34 s, erstes Mal nach ~6 s, nie zwei gleichzeitig) → `spawnDeep()`.
- **Opferwahl** `deepTarget()`: Gewicht 0,3 + `u.noise`. Lärm entsteht durch Bewegung (Laufen/Fliegen, im Unit-Update,
  klingt langsam ab) und Explosionen in 260 px (+2). Wer auf einem Bauwerk steht (`decoMask` unter den Füßen): ×0,25.
  Test: laute Figur 82 % gegen stille 3 %.
- **Foe `deep`:** Phase Bodenwelle (`DEEP_WAVE` 2,8 s) folgt dem Opfer unter der Erde (`deepGround`), Staub/Steinchen,
  leichtes Beben, zuletzt „!“; Ausbruch (`DEEP_UP`) sprengt ein Loch (r 30) und setzt `f.y` auf den Lochboden (sonst schwebte der Aal), Schnappen (`DEEP_BITE`): 25 Schaden an allen
  Figuren nahe dem Maul (auch wer ins Loch gerutscht ist) und Wegschleudern, „HAPPS!“; danach taucht er ab (`DEEP_END`).
  Gezeichnet in `drawDeep` (1,35-fach, unter der Erde abgeschnitten), synchron über `f.t`.
  Kopf detailliert: Hornstacheln, Schädel mit Verlauf, Panzerschuppen, Narben/Seepocken, glühende Augen mit Schlitzpupille,
  Glanzpunkt, Brauenwulst und Blinzeln, zitternde Sinnesfühler, Nasengruben, Saugmaul mit Lippe, Zahnfleisch, tiefem Rachen,
  zwei Zahnreihen und Sabberfäden. Nahaufnahme-Test: tools/deephead.py.
- Bildschirm: erdiger Dunst, rieselnder Staub. Eröffnung: Risse laufen über den Schirm, Staub, Beben, dann reißt ein
  riesiges Steinzahn-Maul von unten auf.
Tests: tools/deep.py, tools/deepdbg.py, tools/deepsoak.py, tools/lan_deep.py.

## Neue Waffen: Tommygun, Bohrmine, Torpedo (02.12.2026, Teil 57)
Alle drei stehen in `WEAPONS` vor den Geheimwaffen, eigene Symbole (`drawTommyIcon`/`drawDrillMineIcon`/`drawTorpedoIcon`),
Tooltips in `WDESC_NEW`, in Kisten und in Missionen (`MS_WEAPONS`). Die KI benutzt sie (noch) nicht.
- **Tommygun** (Munition 2, ab Runde 2): `G.tommyT` = 1,6 s Salve, `tommyStep()` schießt alle 0,075 s einen Hitscan-Schuss
  (±3° Streuung, `TOMMY_DMG` 3, kleiner Rückstoß, kleine Krater, Tracer, Mündungsfeuer). ↑↓ zielt während der Salve nach
  (`control()`). Im Test ~45–60 Schaden auf 180 px, wenn fast alles trifft.
- **Bohrmine** (Munition 1, ab Runde 3): Projektil `drillmine` mit `mode` drop → drill → buried. Liegt sie 5 s (`dfuse`,
  Zahl über der Mine), bohrt sie mit `DMINE_V` 70 px/s senkrecht bis `DMINE_MAX` 300 px tief (`dmineStep`, Staub). Bricht sie
  in einen Hohlraum durch, wird `mode` = cave: kurzes Loch, dann normale Physik, bis sie auf dem Höhlenboden liegt – gedacht
  gegen Gegner, die in Höhlen sitzen. Danach bleibt sie mit blinkender Lampe und gestrichelter Schacht-Markierung liegen. Der Zug läuft weiter (`G.retreat = -1`), man kann weglaufen. Leertaste erneut → `dmineBoom()`
  (r 58, 55 Schaden) und 3 s Rückzug. Spätestens beim Zugende (Zeit um, Figur tot, Kontrollverlust) geht sie automatisch hoch.
  Achtung: bewusst nicht `fuse`, sonst zündet der allgemeine Zünder in `stepProj` nach 5 s.
- **Torpedo** (Munition 2, ab Runde 3): Projektil `torpedo` mit `nograv` (keine Schwerkraft), ohne `wind`, `sub`
  (fliegt auch unter Wasser weiter), `contact`, konstante Geschwindigkeit `TORPEDO_V` 470, r 46 / 48 Schaden, nach 4,5 s
  Selbstzerstörung. Blasen unter Wasser, Rauch in der Luft.
- Netz: neue Felder `dep`/`dfuse` in `PK`, `tommyT`/`dmine` im Snapshot `g`. Fernzünden läuft wie beim Bohrer über `firePressed`.
Tests: tools/newweap.py (lokal), tools/dmcave.py (Höhle/300 px), tools/lan_newweap.py (Gast sieht alles, Masken gleich).

## Waffen in der Hand detailreicher (02.12.2026, Teil 58)
- Alle gehaltenen Waffen neu gezeichnet in `drawHeldWeapon(id)` (vorher eine lange if-Kette in `drawUnit`). Helfer `hR`/`hP`
  (Pfade für `cel`), `hF`/`hC`/`hL` (Detail-Rechteck/-Kreis/-Linie), `muzzleFlash`.
- Details u. a.: Bazooka mit Trichter, Warnringen, Visier, Griff und herauslugender Raketenspitze; Lenkrakete mit
  Zielelektronik (blinkender Schirm, Antenne); Scharfschützengewehr mit Zielfernrohr (Linsen, Turm), Kammerstängel,
  Mündungsbremse und Zweibein; Schrotflinte mit Röhrenmagazin und Pumpe; Tommygun mit Kühlrippen, Trommel, Kimme/Korn;
  Handgranate mit Rillen, Bügel und Sicherungsring; Dynamitbündel mit Klebeband und Funken; Enterhaken am Seil;
  Molotow mit Etikett und Lappen; Mörser mit Bodenplatte und Zweibein; Presslufthammer, Fallschirm-Rucksack,
  Fernbedienung (Erdbeben/Figurenwechsel). Bisher „grüne Kugel“-Waffen haben jetzt eigene Zeichnungen.
- Blickrichtung links: die Waffe wird jetzt gespiegelt (`scale(-1, 1)` + `rotate(-aim)`) statt um 180° gedreht –
  vorher hingen Griffe und Zielfernrohr nach links schauend auf dem Kopf. Der Schläger dreht deshalb ohne `f`.
Tests: tools/heldgal.py (Übersicht aller Waffen), tools/heldgal_l.py (nach links).

## Eröffnung „Die Tiefe erwacht“ neu (02.12.2026, Teil 59)
- Statt des flachen Kreis-Mauls: Erdschicht am unteren Rand (Querschnitt), eine Bodenwelle wühlt sich von links zur
  rechten Bildhälfte (hüpfende Steinchen, „!“), bei `DEEP_INTRO_BURST` (2,1 s) bricht der Boden auf (Lichtblitz, Staubwolke,
  fliegende Erdbrocken), und der **echte Aal aus dem Spiel** (`drawDeep` mit Schein-Foe, groß skaliert) schießt heraus,
  beugt sich über den Titel, schnappt zu („HAPPS!“) und taucht wieder ab – Zeitachse über `ft` auf die Spielphasen gemappt.
- Aal, Brocken und „HAPPS!“ werden über `fg` **nach** dem Titel gezeichnet (Vordergrund). Ton: Rumpeln, Ausbruch, Schnappen.
Test: tools/deepintro.py (Bildfolge).

## Architektur – das Wichtigste

### Spiel (`kraterkrieg.html`)
- Globale Zustände: `state` (`menu`/`play`/`pause`/`replay`/`over`/`net`), `G` (aktueller Zug), `teams`, `units`, `projs`, `crates`, `mines`, `parts`, `texts`, `settings`.
- Hauptschleife `frame()` → `update(dt, inp)` → `updateCamera()` → `render()`.
- Zugablauf: `startTurn()` → Phase `drop`/`turn` → `settle` → `finishTurn()` (ggf. Replay) → nächster Zug.
- Waffen: Tabelle `WEAPONS` (Felder `charge`, `target`, `ammo`, `delay`, `ropeOk`, `crate`, `noCave`), Auslösen in `fire()` / `fireTarget()`, Projektile in `stepProj()` / `stepSheep()` / `stepFlame()`, Explosion `explode()`.
- Replays: `startRecording()` speichert pro Frame Kopien + Ereignisse (`recEv`), `startReplay`/`replayStep`/`renderReplay`.
- Sounds: alles synthetisch (`tone`, `noise`, `SFX`, `rawVoice`), keine Audiodateien.

### Netzwerk
- **Host-autoritativ:** Der Browser des Raum-Erstellers rechnet das Spiel. Mitspieler schicken nur Eingaben (`{k:'in'}`), der Host wendet sie über `turnInput()` / `remoteInput()` an.
- Host sendet: `init` (Seed, Einstellungen, Teams, Geländehistorie `CARVES`), Ereignisse `e` (zuverlässig, mit Zeitstempel) und kompakte Spielstände `s` mit 40 Hz (verlustbehaftet). Bei Replays sendet er `r`.
- Clients puffern die Spielstände ~70 ms und interpolieren (`clientTimeline`, `applyNetState`). Ereignisse werden zeitgleich abgespielt.
- Relay-Format im WebSocket: `R|ziel|json` (zuverlässig) bzw. `L|ziel|json` (wird bei Rückstau verworfen). Ziel ist `host`, `all` oder eine Spieler-ID.
- Server-Nachrichten (JSON): `hello`, `create`, `join`, `leave`, `rename`, `settings`, `state`, `slotSet`, `slotClaim`, `slotFree`, `chat` → Antworten: `welcome`, `rooms`, `joined`, `roomState`, `chatHistory`, `chat`, `memberJoined`, `memberLeft`, `closed`.

## Testen
Alles wurde mit Playwright (Chromium, headless) getestet: komplette CPU-Partien, alle Kartentypen, Waffen, Seil, Replays, sowie Mehrspieler mit 3 Browsern (gleiches Gelände per Hash-Vergleich der Maske, Eingaben, Replays, Zuschauer, Chat, Verbindungsabbruch).

## Hinweise für die Weiterentwicklung
- Figuren und Name sind bewusst eigene Designs, keine Originalfiguren aus bekannten Spielen.
- Neue Waffe: Eintrag in `WEAPONS`, Logik in `fire()`/`fireTarget()`, ggf. Zeichnung in `drawProj()`, KI-Bewertung in `planShot()`. Netzwerk funktioniert automatisch, solange neue Projektil-Felder in `PK` (Liste der übertragenen Felder) stehen.
- Neue Figuren-Zustände im Netz: Felder in `UF`/`UB` ergänzen.
- Neue Falle: Eintrag in `TRAPS`/`TRAP_NAMES`, Start in `startTrap()`, Verhalten in `stepFoes()`, Zeichnung in `drawFoe()`. Zusätzliche Felder, die Clients zum Zeichnen brauchen, im Snapshot `f` und in `recordFrame()` ergänzen.
- Ideen, die noch offen sind: Internet-Spiel (statt nur LAN), Statistiken/Bestenliste, Karten-Editor, Teamfarben frei wählbar.

## Startprompt für einen neuen Chat
> Ich arbeite an „Kraterkrieg“, einem Browser-Artillerie-Spiel mit LAN-Mehrspieler. Im Anhang sind `kraterkrieg.html`, `server.js` und `UEBERGABE.md` mit allen Details zum aktuellen Stand. Bitte lies zuerst die Übergabe und dann den Code. Als Nächstes möchte ich: …

## Sudden Death „Spinnenwald“ (02.12.2026, Teil 60)
Sechstes Spektakel (`sdKind` 'spider', Lobby-Auswahl 🕷️ Spinnenwald, auch im Zufall; zählt zu `SD_DMG`, also kein „alle auf 1 LP“).
- **Netze auf der Karte** (`webs`, je `{id, x, y, r, a}` mit 9 Speichen als relative Endpunkte): `webSpot()` sucht Stellen über
  dem Boden, wo möglichst viele Speichen an Fels verankert sind (Höhlen, Überhänge). Zu Beginn `webMax()` Netze (5–12 je nach
  Kartenbreite), danach zu jedem Zugbeginn mit 65 % ein neues (bis Max + 3). `drawWebs` zeichnet nach den Figuren (Speichen,
  durchhängende Spiralbögen, Tautropfen, wackelt, wenn jemand drinhängt), Einblenden über `WEB_SEEN`.
- **Festkleben**: `webStep()` nach der Figurenphysik – wer in den Kern (0,72·r) gerät, bekommt `u.webbed` (Physik steht, kein
  Laufen/Springen/Seil/Fallschirm, schießen geht). `settled()` zählt festhängende Figuren als ruhig. Zu Beginn des **nächsten
  Zuges** (`websNewTurn` in `startTurn`) reißen sich alle los, das Netz zerreißt. Explosionen zerfetzen Netze (`explode`).
  Teleport o. Ä. aus dem Netz heraus löst `webbed` automatisch.
- **Riesenspinne**: beim Festkleben mit `SPIDER_P` 20 % (nie die letzte Figur eines Teams, nie zwei gleichzeitig) → Foe
  'spider': seilt sich ab (`SP_DOWN` 1,4 s), spinnt ein (`SP_WRAP` 1,9 s, `f.a` = Kokon-Fortschritt, Fäden, `drawCocoon`),
  zieht den Kokon nach oben weg (`SP_UP` 1,8 s) → Figur ist raus („… wurde eingesponnen!“, wie beim Gefressenwerden über
  `eaten`/`drowned`). Opfer ist dabei `grabbed`; ist es die aktive Figur, endet der Zug. `drawGiantSpider` (Hinterleib mit
  roter Sanduhr und Borsten, 8 Gelenkbeine, 2 große + 6 kleine glühende Augen, Kieferklauen).
- **Hintergrund**: dunkler grünlicher Himmel/Ebenen, fahler Mond mit Spinne am Faden (`drawSpiderSky`), auf allen drei
  Hügelebenen knorrige tote Bäume mit Spinnweben in den Astgabeln, kleine Spinnen am Faden, rote Augenpaare
  (`drawSpiderForest`, Sprites in `SPIDER_SPR` mit festen Farben – sonst würden sie während des Einblendens jedes Bild neu
  gebaut). Overlay: Bodennebel, Sporen, Spinnweben in den oberen Bildecken (`drawCornerWeb`).
- **Eröffnung**: Bäume an den Rändern, Netze wachsen aus den Ecken, rote Augen öffnen sich, Herzschlag; bei 2,35 s fällt die
  Riesenspinne vor dem Titel am Faden herab, federt nach und faucht („SSSSS!“). Neue Töne `SFX.hiss`, `skitter`, `webstick`.
- Netz: `webbed` in `UB`, Netze als Snapshot-Teil `wb` (STICKY), Spinne über die normalen Foe-Felder; Wiederholungen
  zeichnen die Netze mit. Debug-Menü: 🕷️ Spinnenwald, 🕸️ Netz vor Figur, 🕷️ Spinne holt Figur.
Tests: tools/spintro.py, spgame.py, spcap.py, lan_spider.py, spsoak.py, spfps.py.

## Kamera bei Sudden Death, Vulkan, KI-Wegfindung, Spinnenwald-Gelände (02.12.2026, Teil 61)
- **Kamera**: Sudden-Death-Ereignisse (`SD_FOES`: bolt, sdspike, sdtent, deep, spider; Projektile über `envProj`: Lavabrocken
  und ihre Glut mit `env: 1`, Feld `env` in `PK`) ziehen die Kamera nicht mehr an sich. Kommt eins neu ins Sichtfeld
  (`sdEvents`, Zähler `cam.envVis`), schwenkt sie 1,3 s lang halb in seine Richtung und zurück (`cam.glance`, Sinusbogen,
  Pause `cam.glCD` 3 s, nicht während eigener Geschosse/manueller Kamera). Eigene Geschosse (`ownProj`) bleiben im Fokus.
- **Vulkan** (`drawEruptionBg`, neu): kleiner (Krater bleibt im Bild) und zentriert, glühender Himmel, Aschesäule aus
  Rauchballen mit Kontur, unten von der Lava angestrahlt, Vulkanblitze in der Wolke (`eruptBolt`), rauchender Nebenkegel,
  zackiger Kraterrand, Cel-Schatten, Felsrippen/Schluchten, Gesteinsschichten, verzweigte Lavaflüsse mit fließendem Glanz und
  Krustenschollen, Lavasee am Fuß, brodelnder Krater, bei jeder neuen Brocken-Salve großer Ausbruch (`eruptBurst`:
  Schockwelle, Lichtball, dichtere Fontäne), Brocken mit Rauchschweif.
- **KI-Wegfindung**: neue Stellungssuche (`aiScoutStart`/`aiScoutEval`, Phase 'scout'): ist der beste Schuss schwach
  (< 30), werden Plätze im 45-px-Raster links/rechts (Reichweite nach Zugzeit, max. 460 px) bewertet – pro Bild einer, da
  `planShot` ~10 ms kostet: Weg per `aiWalkPath` (jetzt auch Minen und Spinnennetze als Hindernis), Figur probeweise
  hinstellen, `planShot`, minus Laufzeit/Kletterei/Gegnernähe/Wasserkante. Lohnt es sich (> +8), läuft sie hin (Phase
  'goto') mit `aiGoStep`: Sprung, Salto mit Anlauf, Ninja-Seil, Abbruch bei Wasser/Mine/Netz voraus. Findet sich nichts,
  läuft sie nicht mehr planlos los. Auch die alte Phase 'walk' (Flagge, Mission) nutzt jetzt `aiGoStep`.
  Messung tools/aibench.py (6 Kartentypen, KI gegen KI, je 24 Züge): Schaden pro Zug 14,4 → 25,8, Aussetzen 17 % → 4 %.
- **Spinnenwald auf der Karte**: Gelände fahl-violett (`drawTerrainTint`: Kopie des Geländes entsättigt + multipliziert,
  nur bei Geländeänderung neu gebaut – Schlüssel `CARVES.length`), gruselige Bäume wachsen aus dem Boden
  (`drawSpiderMapTrees`, Standorte aus `MAP.bgSeed` → bei allen gleich, reine Optik, sacken nach, wenn der Boden
  weggesprengt wird).
Tests: tools/camsd.py, volcbg.py, aibench.py, tint.py.

## Bäume als Hindernis, Bohrer nur am Fels, KI mit Lenkrakete/Super-Schaf, Kamera bei Zielwaffen (02.12.2026, Teil 62)
- **Gruselbäume (Spinnenwald) sind festes Gelände**: Host legt beim Start `sptrees` an (Zufallsplätze auf Oberflächen, nicht
  bei Figuren), sie wachsen 2,5 s sichtbar (`stepSpiderTrees` im `sdStep`, Snapshot-Teil `st`, STICKY), ausgewachsen →
  `placeTree`: ins Gelände gemalt (`treeCanvas`), Kollisionsmaske aus der Holz-Variante des Sprites (`spiderTreeSprite(…, bare)`,
  `treeMaskData`, Alpha > 110), neuer Gelände-Eintrag `CARVES ['t', x, y, n, k, dir]` bzw. Ereignis `tree` – überall
  ergänzt, wo Träger/Knochen behandelt werden (Gäste, Sicherung/Host-Wechsel, Wiederholung). Stünde der Baum in einer Figur
  (`treeHits`), wartet er (max. 8 s). Äste sind begehbar; Explosionen sprengen Bäume wie Fels.
- **Bohrer**: setzt nur an, wenn direkt vor der Spitze Fels ist (`borerRock`, 6–24 px, sonst „Kein Fels zum Bohren!“, keine
  Munition verbraucht); bricht er durch (vor der Spitze nur Luft, > 0,12 s), hört er auf – kein Bohren/Aufsteigen durch die
  Luft mehr. KI-Ausbruch (`aiEscapePlan`) wählt nur Richtungen mit Fels vor der Spitze.
- **KI Lenkrakete**: `aiHomingPlan` simuliert die Rakete (Ballistik bis `HOME_DELAY`, dann Lenkung) über Richtung/Winkel/Kraft
  und nimmt nur Schüsse, die nahe ans Ziel kommen; Winkel und Kraft werden genau so abgefeuert. **KI Super-Schaf**: hebt
  sofort ab und wird geflogen (`sheepSteer`: Kurs aufs Ziel, bei versperrtem Weg freieste Richtung nahe dem Kurs; zündet nah
  am Ziel); `aiSheepSim` fliegt das vorher probeweise. Beides nur für die 3 nächsten Gegner, in der Stellungssuche aus
  (`AI_FAST`). Messung tools/aiweap.py (6 Karten × 2): Lenkrakete vorher 1 Treffer bei 10 Einsätzen → jetzt 4/4,
  Super-Schaf vorher 0/2 → 6/6.
- **Kamera bei Zielwaffen** (Luftschlag, Lenkrakete-Zielwahl, Buddha, Teleporter …): springt nicht mehr zur Figur zurück,
  solange die Waffe gewählt ist; Zielkreuz (Pfeiltasten) oder Maus am Bildrand schiebt die Kamera weiter (`tgtMode` in
  `updateCamera`; mit der Maus wandert der Zielpunkt mit).
Tests: tools/trees.py, borer2.py, aiweap.py, aitime2.py, camtgt.py.

## Lobby: Minen zu Beginn (02.12.2026, Teil 63)
- Neue Einstellung `optMines` („Minen zu Beginn“: aus / wenig / mittel / viel → `settings.mines` 0–3), gespeichert wie die
  anderen Lobby-Werte und im LAN über `OPT_IDS` an die Gäste verteilt (dort gesperrt).
- `placeStartMines()` in `newGame` nach `placePumps`: `START_MINES` = 2 / 4 / 7 Minen je 1000 px Kartenbreite (mittlere
  Karte 2600 px: 5 / 10 / 18), zufällig auf beliebigen Oberflächen (auch in Höhlen), mind. 85 px von Figuren, 45 px
  voneinander, nicht an Pumpen; fallen beim Start auf den Boden und sind sofort scharf. Gäste sehen sie über den Snapshot.
Tests: tools/mines0.py, lan_mines.py.

## Blutregen: die vier apokalyptischen Reiter (02.12.2026, Teil 64)
- Foe 'rider' (Typ in `f.cats`, damit er ohne neue Snapshot-Felder zu den Gästen kommt): `RIDERS` = Krieg (rotes Pferd,
  Flammenschwert, 22 Schaden, schleudert weit, legt brennende Hufspur und Feuer am Opfer – Flammen mit `env`), Hunger
  (schwarzes Pferd, Waage, 18, verschlingt Kisten), Pest (weißes Pferd, Krone, Bogen, 16, Seuchenwolke), Tod (fahles
  Skelettpferd mit Rippen, Totenschädel, Sense, 30). Schaden über `sdHurt` (kann töten).
- Ablauf (`spawnRider`/`stepRider`): eigene Uhr `G.sdRiderT` (erstmals nach 12 s Zugzeit, dann 40–55 s), Reihenfolge aus
  gemischtem Beutel (`G.riderBag`, alle vier kommen dran). Herabstieg 1,7 s im Bogen aus dem Himmel mit Feuerbahn, Landung
  mit Krater/Funken/Knall hinter einer zufälligen Figur, dann Galopp (330 px/s) über die Oberfläche (`deepGround`; Hügel
  hinauf, Abgründe hinunter, nie ins Wasser) – trifft jede Figur einmal; Minen im Weg gehen hoch, Kisten explodieren bzw.
  werden verschlungen. Nach 7,3 s steigt er wieder in den Himmel. `drawRider`: Pferd wie beim Ritter, aber mit Flammenmähne/
  -schweif, glühenden Augen und Hufen, Aura; Reiter mit Umhang, je eigener Kopf und Waffe. Kamera: in `SD_FOES` (nur kurzer
  Schwenk). Debug-Menü: 🐎 Reiter Krieg/Hunger/Pest/Tod.
Tests: tools/rider.py (alle vier, Bilder + Treffer), lan_rider.py.
- Teil 64b: Reiter neu gezeichnet (größer, Faktor 1,25): muskulöser Pferderumpf, langer Schädel mit aufgerissenem Maul,
  Zähnen, glühendem Schlund und Dampf aus den Nüstern, zweigliedrige Beine mit brennenden Fesseln, Flammenmähne/-schweif;
  Krieg mit Rossharnisch und Dornen, Hunger ausgemergelt (Rippen, Hüftknochen), Pest mit Beulen, Eiter und Fliegenschwarm,
  Tod als vollständiges Skelettpferd mit glühendem Inneren. Reiter mit zerfetztem, flatterndem Umhang, Dornen-Schulterpanzern,
  Köpfen (Hörnerhelm mit glühendem Sehschlitz / schwarze Kapuze mit Augen / gekrönter Schädel / Schädel unter Kapuze),
  Rauchschwaden, dunkle Aura, versengter Boden; Waffen: Flammen-Zweihänder, rostige Waage mit Knochen, Knochenbogen mit
  Giftpfeil, riesige glimmende Sense. Trefferbereich an die Größe angepasst.

## Fehler behoben: Gäste konnten im LAN nicht mehr steuern (03.12.2026, Teil 66)
- Ursache (seit Teil 62, 02.12.): Der Snapshot-Teil für die wachsenden Spinnenwald-Bäume hieß `st` – derselbe Schlüssel
  wie der Spielzustand des Hosts (`st: state`). Der spätere Eintrag überschrieb den Zustand, beim Gast war `NET.hostState`
  dadurch ein Array statt 'play', und `clientFrame` schickte keine Eingaben mehr an den Host. Nur der Host (Spieler 1)
  konnte noch steuern. Jetzt heißt der Baum-Teil `spt`. **Merke: neue Snapshot-Schlüssel immer gegen die vorhandenen in
  `netSnapshot` prüfen.**
- Neuer Test tools/lan_ctrl.py: Host und Gast drücken in ihren Zügen Tasten, geprüft wird, ob sich die Figur beim Host bewegt.
## Impressum & Datenschutz (03.12.2026, Teil 65)
- Neues Panel `#legal` (Aufbau wie prompt-paradise.com/impressum.html: Offenlegung nach § 25 MedienG; Datenschutz mit
  Verantwortlich, keine Cookies/kein Tracking, Speicherung im Browser (localStorage/sessionStorage, § 165 Abs. 3 TKG 2021),
  Hosting und Server-Protokolle, Online-Mehrspieler, Fehlerprotokoll F8, E-Mail-Kontakt, Rechte/DSB, Stand).
- **Pflichtangaben in `LEGAL`** (name, ort, mail, host, stand) im Skript eintragen – leere Felder erscheinen rot als
  Platzhalter. Link „Impressum & Datenschutz“ unten in jedem Menü (`#legalLink`, auch in der Pause), Direktlinks
  `…/#impressum`, `…/#datenschutz`; der Server leitet `/impressum`, `/impressum.html`, `/datenschutz` dorthin um.
  Öffnen aus dem laufenden Spiel pausiert, „Zurück“ kehrt ins vorherige Menü zurück (`openLegal`/`closeLegal`).
- server.js: Protokolle (`logs/`, enthalten Spielernamen und IP-Adressen, auch F8-Protokolle) werden nach `LOG_DAYS` = 14
  Tagen automatisch gelöscht (beim Start und alle 6 h) – so steht es auch im Datenschutztext.
Test: tools/legal.py.

## Impressum ausgefüllt, Server-Protokoll entfernt (03.12.2026, Teil 67)
- `LEGAL`: Alexander Janisch, Weiz, Österreich; E-Mail verschleiert angezeigt („[ät]/[punkt]“), der Link setzt die Adresse
  erst beim Klick zusammen (`fillLegal`); Hosting: eigener Server des Medieninhabers (kein Auftragsverarbeiter genannt).
- **Kein Datei-Protokoll mehr** (Wunsch: Server soll nicht vollgeschrieben werden): `slog()` in server.js ist leer, kein
  `logs/`-Ordner, keine Löschroutine nötig; Nachricht 'log' (F8-Protokoll vom Spieler) wird ignoriert. F8 speichert das
  Protokoll nur noch als Download auf dem eigenen Gerät. Konsolenausgaben des Servers bleiben (wenige Zeilen je Verbindung/Raum).
  Datenschutztext entsprechend angepasst (keine Protokolldateien, F8 nur lokal).

## Versionierung (03.12.2026, Teil 68)
- Ab jetzt hat jede veröffentlichte Fassung eine Version: `KK_VERSION` (MAJOR.MINOR.PATCH) und `KK_BUILD_NO` (laufende Nummer)
  oben im Skript; Verlauf in **CHANGELOG.md**. **Bei jeder Änderung beides hochzählen und einen CHANGELOG-Eintrag schreiben.**
- Anzeige `#buildTag` unten links (klein, halbtransparent, auch im Spiel; „· lokal“, wenn die Datei ohne Server geöffnet wird).
  Die Teamleisten im Spiel sitzen dafür 12 px höher. Version steht auch in der ersten Zeile des F8-Protokolls.

## Menümusik (03.12.2026, Teil 69 · v1.1.0 Build 33)
- `music/menu.mp3` (vom Nutzer geliefertes „Wild Canyon“, auf 128 kbit/s neu kodiert, Coverbild entfernt, 3,2 MB).
- `MUSIC`/`musicTick()` (alle 100 ms): HTML-Audio mit Schleife, Ziel-Lautstärke 0,4 in den Menü-Panels (`musicWanted`),
  sonst 0 mit ~1 s Überblendung, dann Pause. Erst nach erster Nutzeraktion (`MUSIC.unlocked`). Stumm/Panik → 0.
  Impressum aus der Spielpause heraus → keine Musik.
- server.js: Route `/music/menu.mp3` mit Range-Unterstützung (206). **Beim Hochladen auf den Server den Ordner `music/`
  mitkopieren.**
Test: tools/music.py.
- Teil 69b (v1.1.1 Build 34): Datei heißt jetzt `music/menu-wildcanyon-1.mp3` (Konstante `MENU_TRACK`); Server-Route
  `/music/<name>.mp3` mit `Cache-Control: public, max-age=31536000, immutable`, ETag/Last-Modified (304 bei
  `If-None-Match`), Range/If-Range. **Neuer Track = neuer Dateiname**, sonst behalten Browser ein Jahr lang den alten.

## „Alle auf 1 LP“ bei allen Spektakeln (03.12.2026, Teil 70 · v1.1.2 Build 35)
- Die Ausnahmeliste `SD_DMG` ist entfernt: Mit Sudden-Death-Art „Alle auf 1 LP + Wasser“ setzt `startSuddenDeath` jetzt
  immer alle lebenden Figuren auf 1 LP, egal welches Spektakel kommt; der Hinweis steht in jeder Eröffnung. Test: tools/onehp.py.

## Lautstärke-Regler und Sound-Ordner (03.12.2026, Teil 71 · v1.2.0 Build 36)
- Web-Audio hat jetzt zwei Busse unter `MASTER`: `SFXBUS` (alles aus `tone`/`noise`) und `VOXBUS` (`rawVoice`).
  `VOL` = {music, voice, sfx} (0–1, localStorage `kk_vol`), `setVol` stellt die Bus-Gains; Musik = `MUSIC.MAX * VOL.music`.
- 🔊-Knopf öffnet `#volPanel` (drei Regler + „Alles stumm“), Klick daneben schließt; Taste M wie bisher (`setMuted`).
- `sounds/` mit Unterordnern laut Soundliste (`effekte/{waffen,figuren,welt,oberflaeche}`, `stimmen`,
  `atmo/{wetter,tageszeit,welten}`, `suddendeath/{allgemein,wasser,gewitter,blutregen,schneesturm,vulkan,tiefe,spinnenwald}`,
  jeweils `.gitkeep`) und `sounds/README.md` (Namensschema `<kennung>_<nr>.ogg`). Server-Route
  `/(music|sounds)/…` für mp3/ogg/wav. **Noch offen:** Laden und Abspielen der Dateien (Kennung → Datei, Varianten zufällig,
  Rückfall auf die synthetischen Töne) – kommt, sobald die ersten Dateien da sind; Atmosphären/Sudden Death dann über `SFXBUS`.
Test: tools/vol.py.


## Mobile Version / Touch (03.12.2026, Teil 72 · v1.3.0 Build 37)
- `TOUCH` (direkt nach `pollPads`): erkannt per `matchMedia('(pointer: coarse)')` oder beim ersten `touchstart` → `body.touch`.
  Die Knöpfe in `#touchUI` (data-k = left/right/up/down/fire/jump/flip/sw) schreiben in `TOUCH.cur`; `pollTouch()` wird in
  `pollPads()` eingemischt – das Spiel sieht sie also wie ein Gamepad (gilt auch für LAN-Gäste, Eingaben laufen normal über `readInput`).
  jump/flip/sw sind Tipp-Knöpfe (nur ein Bild lang gedrückt).
- `updateTouchUI()` (jedes Bild am Ende von `frame`): zeigt die Knöpfe nur bei eigenem, menschlichem Zug (`body.tplay`),
  setzt `body.ingame` (für den Hochformat-Hinweis `#rotateHint`) und `body.wbar`.
- Waffenleiste auf Touch nur bei `TOUCH.wbar` (🎒-Knopf); `drawHud` prüft das vor dem Zeichnen. Tippen auf eine Waffe wählt sie
  und schließt die Leiste, Tippen daneben schließt nur.
- Gesten auf `cv`: 1 Finger > 12 px = Kamera schieben (`cam.manual = 3`), 2 Finger = `userZoom`, kurzer Tipp = synthetisches
  mousemove + mousedown (dadurch funktionieren Zielwaffen, Replay-Überspringen usw. ohne Sonderwege).
- Hilfetexte auf Touch: `touchHelp()` (leer = kein Text). Teamleisten bei Touch oben links.
Tests: tools/touch.py (Telefon: laufen, zielen, springen, Waffe wählen, schieben, zoomen, schießen), tools/mob.py (Screenshots
Telefon/Tablet/Hochformat), tools/lan_touch.py (LAN-Gast steuert per Touch).

## Favicon, App-Icons und Manifest (03.12.2026, Teil 73 · v1.3.1 Build 38)
- Quelle ist `icons/favicon.svg`; daraus mit `rsvg-convert` die PNGs (192, 512, Apple 180 und maskable 512 ohne runde Ecken) und
  mit ImageMagick `favicon.ico` (16/32/48). Neu erzeugen nach Änderung am SVG.
- `server.js`: Route für `/favicon.ico`, `/manifest.webmanifest` und `/icons/<name>.(png|svg)` (keine Unterordner, kein `..`).
- Dockerfile: `COPY ... favicon.ico manifest.webmanifest ./` und `COPY icons ./icons`.

## Waffen-Knopf verschoben (03.12.2026, Teil 74 · v1.3.2 Build 39)
- `#tWeap` oben rechts (top 70px), `#tChat` darunter (top 124px); die Sonderposition bei offener Leiste (`body.wbar #tWeap`) entfällt.

## Startseite aktualisiert (03.12.2026, Teil 75 · v1.3.3 Build 40)
- `#start`: Merkmal-Leiste `.feat`, neue Knopftexte, `#touchHint` (nur `body.touch`), Text in `initStartScreen()` angepasst. Test: tools/start.py.

## Sounddateien (03.12.2026, Teil 76 · v1.4.0 Build 41)
- Dateien: `sounds/<gruppe>/kk_<kennung>_<nr>.ogg` (Gruppen waffe, figur, welt, ui, atmo, sd). Liste `SND_FILES` (Kennung → Varianten)
  steht zwischen `// SND_FILES-BEGIN/END` und wird mit `python3 tools/sounds_manifest.py` neu erzeugt.
- Abspielen: `sndPlay(id, {v, r, d, gap})` (lokal) bzw. `SFX.snd(id, ersatzSynth, opt)` (geht wie alle SFX als Ereignis an Gäste und
  ins Replay). `'~id'` = „von dieser Datei/diesem Loop abgedeckt“ → stumm, sonst Ersatz-Synth (z. B. periodische Bohrgeräusche,
  die jetzt ein Loop übernimmt). Fehlt/lädt die Datei, spielt der alte Synth.
- Loops: `audioWanted()` ermittelt aus dem Spielzustand (projs, foes, crates, G.*, MAP, wind, G.sd …) was laufen soll,
  `audioTick()` (alle 100 ms) blendet per `loopTo()` ein/aus. Läuft auf Host und Gästen unabhängig aus dem jeweiligen Zustand.
- SD-Intros: `sdIntroStep` spielt bei vorhandener Datei nur `sd_<modus>_intro` + `sd_titel_stempel`, sonst die alte Synth-Folge.
- Pause: Tiefpass `sndLp` zwischen SFXBUS und MASTER. Docker: `.dockerignore` schließt `sounds/**/*.wav|mp3` aus.
Tests: tools/snd.py (laden, Loops, Zählung Datei/Synth), tools/snd2.py (Waffen-Loops), tools/lan_snd.py (Gast hört Ereignisse + Loops).

## Lobby umbenannt (03.12.2026, Teil 77 · v1.4.1 Build 42)
- `#lobby h1`: „MEHRSPIELER-LOBBY“; @media (max-width:560px) verkleinert die Überschrift. Test: tools/lobby.py.
