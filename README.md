# Doom Klon – Python Raycaster  (Version 2.0)

## Verzeichnis-Layout

```
doom_clone/
├── __init__.py
├── main.py          ← Hauptdatei
├── textures.py      ← 6 prozedurale Wandtexturen
├── editor.py        ← 2D-Karten-Editor
├── weapons.py       ← Waffen mit Magazin + Reserve-Munition
├── enemies.py       ← 9 Gegnertypen + Boss
├── sprites.py       ← Sprite-Renderer & Gegner-Grafiken
├── raycast.py       ← DDA-Raycasting
└── sounds.py        ← Prozedurale Synthesizer-Sounds
```

## Starten

```bash
pip install pygame
python -m doom_clone.main
# oder direkt:
python doom_clone/main.py
```

## 10 Level

| # | Name                   | Besonderheit          |
|---|------------------------|-----------------------|
| 1 | E1M1: Hangar           | Einstieg              |
| 2 | E1M2: Deimos Lab       | Mehr Gänge            |
| 3 | E1M3: Toxin Refinery   | Tür-Rätsel            |
| 4 | E2M1: Phobos Anomaly   | Größere Karte         |
| 5 | E2M2: Deimos Anomaly   | Fernkampf-Gegner      |
| 6 | E2M3: Command Center   | Arch-Vile erscheint   |
| 7 | E3M1: Slough of Despair| Mancubus & Flammen    |
| 8 | E3M2: Pandemonium      | Mehrere Bosse         |
| 9 | E3M3: Dis              | Vor dem Boss          |
|10 | BOSS: Icon of Sin      | CyberDemon Boss!      |

## Gegnertypen

- **Imp** – Schnell, Nahkampf
- **Demon / Pinky** – Stampft, breiter Körper
- **Baron of Hell** – Stark, Ziegenläufe
- **Cacodemon** – Schwebt, Nah + Fern
- **Revenant** – Skelett, Raketenwerfer
- **Mancubus** – Massiv, Flammenwerfer
- **Arch-Vile** – Feuer-Aura, gefährlich
- **CyberDemon** – Boss: 3 Phasen, Gesundheitsbalken

## Waffen (1–5 / Q zum Wechseln)

| Taste | Waffe           | Bes. Feature           |
|-------|-----------------|------------------------|
| 1     | Pistole         | Schnell, präzise       |
| 2     | Schrotflinte    | 7 Projektile, breit    |
| 3     | Gewehr          | Halbautomatisch        |
| 4     | Plasma Rifle    | Sehr schnell           |
| 5     | Raketenwerfer   | Explosion + Rocket Jump|

**R** = Manuell nachladen (zieht aus Reserve)  
Leeres Magazin lädt automatisch nach.

## Pickups (leuchten auf dem Boden)

- 🟥 **Gesundheit** – HP wiederherstellen
- 🟨 **Munition** – Füllt Reserve aller Waffen
- 🟩 **Waffe** – Füllt Reserve der entsprechenden Waffe

## Steuerung

| Taste         | Aktion                  |
|---------------|-------------------------|
| W/S/A/D       | Bewegen / Strafen       |
| ←/→           | Drehen                  |
| ↑/↓ / Mausrad | Hoch / runter schauen   |
| Home / Numpad 5 | Blick zentrieren       |
| Mausklick L   | Schießen                |
| Rocket Jump   | Mit Raketenwerfer nah vor dich/auf Wand schießen |
| R             | Nachladen               |
| 1–5 / Q       | Waffe wechseln          |
| F             | Tür öffnen              |
| T             | Texturen an/aus (FPS)   |
| H             | Hitbox-Debug            |
| E             | Karten-Editor           |
| ESC           | Beenden                 |

Unten in der Statusleiste zeigt ein Doom-artiges Gesicht deinen Zustand: gesund, verletzt, in Bewegung, getroffen oder raketenfreudig.

## Sounds (keine externen Dateien)

Alle Sounds werden live aus Sinus-/Sägezahn-Wellen synthetisiert:
- Jede Waffe hat einen mehrschichtigen Klang mit Knall, Körper und mechanischem Tail
- Jede Welt hat ein eigenes synthetisches Musikprofil
- Boss-Level: bedrohlichere, tiefere Musik + Gebrüll
