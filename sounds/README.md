# Sounds für Kraterkrieg

Hier kommen die fertigen Sounddateien hinein. Welche Sounds es braucht, steht in der Soundliste
(Claude-Dokument „Kraterkrieg – Soundliste“): jede Zeile hat eine **Kennung**, die den Dateinamen bestimmt.

## Ordner

| Ordner | Inhalt (Abschnitt der Soundliste) |
| --- | --- |
| `effekte/waffen/` | Waffen und Explosionen |
| `effekte/figuren/` | Figuren: Bewegung |
| `effekte/welt/` | Spielwelt, Kisten, Fallen und Monster |
| `effekte/oberflaeche/` | Oberfläche und Spielablauf |
| `stimmen/` | Figuren: Stimmen |
| `atmo/wetter/` · `atmo/tageszeit/` · `atmo/welten/` | Wetter, Tageszeit und Welten (Loops) |
| `suddendeath/allgemein/` | gemeinsame Sudden-Death-Sounds (Titel-Stempel, Wasser steigt) |
| `suddendeath/<modus>/` | `wasser`, `gewitter`, `blutregen`, `schneesturm`, `vulkan`, `tiefe`, `spinnenwald`: Intro, Loop und Ereignisse |
| `../music/` | Musik (Menütrack liegt schon dort) |

## Dateinamen

`<kennung>_<nr>.ogg` – nur Kleinbuchstaben, Ziffern, `_` und `-`, keine Umlaute oder Leerzeichen.
Beispiele: `effekte/waffen/bazooka_abschuss_1.ogg`, `stimmen/stimme_aua_3.ogg`, `suddendeath/vulkan/sd_vulkan_intro_1.ogg`.
Varianten werden durchnummeriert (`_1`, `_2`, …); das Spiel wählt zufällig.

Format: OGG Vorbis (zusätzlich gern WAV-Master separat), Effekte und Stimmen mono, Loops und Musik stereo,
Spitze höchstens −1 dBFS, keine Stille am Anfang.

Die Lautstärke regeln die Spieler getrennt für **Musik**, **Stimmen** und **Effekte** (🔊-Knopf oben rechts);
Atmosphären-Loops und Sudden-Death-Sounds laufen über „Effekte“.
