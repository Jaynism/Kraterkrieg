# Sounds für Kraterkrieg

Alle Effekte und Atmosphären als **OGG Vorbis**, abgelegt nach Gruppe:

| Ordner | Inhalt |
| --- | --- |
| `waffe/` | Waffen, Explosionen, Aufladen, Flug-Loops |
| `figur/` | Schritte, Sprung, Landung, Treffer, Platsch, Tod, Netz, Röntgen … |
| `welt/` | Kisten, Fallen (Katzenlady, Ritter, Tentakel), Öl, Pfützen, Gelände, Wasser |
| `ui/` | Menü, Zugbeginn, Zeit, Sieg, Lobby, Chat, Replay |
| `atmo/` | Loops für Welten, Wetter, Tageszeit, Wind, Höhle |
| `sd/` | Sudden Death: Intros, Loops und Ereignisse aller Spektakel |

Dateiname: `kk_<gruppe>_<name>_<nr>.ogg` (z. B. `waffe/kk_waffe_bazooka_abschuss_2.ogg`).
Varianten `_1`, `_2`, … wählt das Spiel zufällig (nie zweimal dieselbe hintereinander).

**Neue oder zusätzliche Dateien:** in den passenden Ordner legen und im Spielordner
`python3 tools/sounds_manifest.py` ausführen – das trägt die Liste (Kennung → Anzahl Varianten) in
`kraterkrieg.html` ein. Welche Kennung wo erklingt, steht im Skript bei `SFX.snd('…')` bzw. in `audioWanted()` (Loops).

WAV-Master gehören nicht hierher (werden auch nicht ins Docker-Image kopiert, siehe `.dockerignore`).
Stimmen gibt es noch keine Dateien – sie bleiben vorerst synthetisch.
