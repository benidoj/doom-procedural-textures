"""
cutscenes.py – Original + neue Welten-Cutscenes.
"""
import time
import math
import pygame

CUTSCENES = {
    # ── Original Hell-Cutscenes ────────────────────────────────────────────
    "intro": {
        "title": "// UNION AEROSPACE CORPORATION //",
        "text": [
            "Jahr 2145. Die UAC-Forschungsstation auf dem Phobos-Mond",
            "sendet seit 6 Stunden keine Lebenszeichen mehr.",
            "",
            "Letzte Meldung vom Kommandanten:",
            "  'Sie kommen durch die Portale... überall... Gott steh uns bei.'",
            "",
            "Dein Auftrag: Rein. Überprüfen. Lebende retten.",
            "Inoffiziell: Überleg dir gut, ob du wirklich willst.",
            "",
            "Du lädst deine Pistole.",
            "Die Schleuse öffnet sich.",
        ],
        "bg_color": (10, 5, 5), "text_color": (200, 180, 160),
        "accent": (220, 50, 50),
        "ascii_art": r"""
      .--.      .--.
     /    \    /    \
    | UAC  |  |  UAC |
     \    /    \    /
      '--'  ()  '--'
          /----\
         | DOOM |
          \----/
""",
        "skip_hint": "[ ENTER / LEERTASTE ]  Bereit? Dann los.",
    },
    "e1_end": {
        "title": "// EPISODE I: ABGESCHLOSSEN //",
        "text": [
            "Der Hangar liegt hinter dir. Dämonenknochen unter deinen Stiefeln.",
            "", "Aber das war erst der Anfang.",
            "", "Die Portale im Deimos-Labor sind noch offen.",
            "Etwas Großes wartet auf der anderen Seite.",
            "", "Du überprüfst deine Munition.",
            "Nicht genug. Aber genug, um weiterzugehen.",
        ],
        "bg_color": (5, 5, 15), "text_color": (180, 180, 220),
        "accent": (80, 120, 255),
        "ascii_art": r"""
    * . . * . . . * . *
   . * . . . * . . . .
  . . *** DEIMOS *** . .
   . * . . . * . . . .
    * . . * . . . * . *
""",
        "skip_hint": "[ ENTER ]  Weiter nach Deimos...",
    },
    "e2_end": {
        "title": "// EPISODE II: ABGESCHLOSSEN //",
        "text": [
            "Deimos... ist verschwunden.",
            "", "Der gesamte Mond wurde in eine andere Dimension gezogen.",
            "Du hast überlebt. Irgendwie.",
            "", "Was du jetzt siehst: Die Hölle selbst.",
            "Keine Evakuierung. Kein Funkkontakt. Nur du.",
            "", "Manche würden aufgeben.",
            "Du lädst nach.",
        ],
        "bg_color": (15, 5, 0), "text_color": (220, 160, 120),
        "accent": (255, 100, 0),
        "ascii_art": r"""
   /\  INFERNO  /\
  /  \  _____  /  \
 / /\ \|     |/ /\ \
/ /  \_|     |_/  \ \
\/    |_______|    \/
""",
        "skip_hint": "[ ENTER ]  Die Hölle wartet...",
    },
    "boss_intro": {
        "title": "// ICON OF SIN //",
        "text": [
            "Du spürst es bevor du es siehst.",
            "", "Eine uralte Präsenz. Eine Macht, die Welten verschlingt.",
            "", "Der CyberDemon – Wächter des Portals – steht zwischen dir",
            "und dem Weg zurück in die Wirklichkeit.",
            "", "Keine Tricks mehr. Keine Verstecke.",
            "", "NUR DU. NUR ER.",
        ],
        "bg_color": (20, 0, 0), "text_color": (255, 80, 60),
        "accent": (255, 30, 0),
        "ascii_art": r"""
     )
    ) \
   / ) (
   \(_)/    C Y B E R D E M O N
   .-'-.         IS WAITING
  /|6 6|\
 | | ^ | |
  \  W  /
   '---'
""",
        "skip_hint": "[ ENTER ]  Kämpf. Stirb. Ruhm.",
    },
    "victory": {
        "title": "// DU HAST GEWONNEN //",
        "text": [
            "Der CyberDemon fällt.",
            "Das Portal schließt sich mit einem Donnerschlag.",
            "", "Irgendwo weit entfernt: Erde. Sonne. Stille.",
            "", "Du weißt: Es gibt andere Dimensionen.",
            "Andere Portale. Andere Dämonen.",
            "", "Aber heute... heute hast DU gewonnen.",
            "", "            GLORY  KILL  ETERNAL.",
        ],
        "bg_color": (0, 10, 5), "text_color": (180, 255, 180),
        "accent": (80, 255, 120),
        "ascii_art": r"""
    \  |  /
   --( * )--    D O O M E D
    /  |  \     NO MORE.
      [V]
""",
        "skip_hint": "[ ENTER ]  Zurück zum Menü.",
    },
    "game_over": {
        "title": "// GAME OVER //",
        "text": [
            "Die Dämonen haben gewonnen.",
            "", "Dein letzter Gedanke:",
            "  'Ich hätte nachladen sollen.'",
            "", "Die Hölle wartet auf deine Rückkehr.",
        ],
        "bg_color": (15, 0, 0), "text_color": (200, 80, 80),
        "accent": (255, 40, 40),
        "ascii_art": r"""
  _____
 /     \
| R. I. |
| P.    |
 \_____/
   |||
""",
        "skip_hint": "[ ENTER ]  Nochmal versuchen.",
    },

    # ══════════════════════════════════════════════════════════════════════
    #  WELT 2: WELTALL-STATION
    # ══════════════════════════════════════════════════════════════════════
    "space_intro": {
        "title": "// OMEGA-SEKTOR: TIEFRAUM-STATION //",
        "text": [
            "Die KI-gesteuerte Raumstation Omega-7 hat die Kontrolle verloren.",
            "",
            "Ihre Roboter-Verteidigungssysteme sind ausgerastet.",
            "Die Besatzung: 847 Personen. Funkkontakt: unterbrochen.",
            "",
            "Deine Mission: Eindringen. KI abschalten. Überleben.",
            "",
            "Die Station dreht sich stumm im Orbit der Erde.",
            "Von hier aus sieht sie friedlich aus.",
            "",
            "Das täuscht.",
        ],
        "bg_color": (0, 5, 20), "text_color": (160, 220, 255),
        "accent": (0, 180, 255),
        "ascii_art": r"""
    ___[===]___
   /   |   |   \
  |----+---+----|
  |  OMEGA-7    |
  |----+---+----|
   \   |   |   /
    ---[===]---
       [===]
""",
        "skip_hint": "[ ENTER ]  Andocken.",
    },
    "space_mid": {
        "title": "// REAKTORKERN GESICHERT //",
        "text": [
            "Der Reaktor ist stabilisiert. Vorläufig.",
            "",
            "Die KI hat ihre Primär-Verteidigungseinheiten aktiviert.",
            "Schwerere Roboter. Bessere Waffen. Schlimmere Absichten.",
            "",
            "Du hörst Metall auf Metall.",
            "Etwas Großes bewegt sich durch die Korridore.",
            "",
            "Weiter zur Kommandozentrale.",
        ],
        "bg_color": (0, 10, 25), "text_color": (150, 210, 255),
        "accent": (0, 200, 255),
        "ascii_art": r"""
   ___________
  |  WARNING  |
  | REACTOR   |
  | CRITICAL  |
  |___________|
    |||   |||
""",
        "skip_hint": "[ ENTER ]  Weiter zum Boss...",
    },
    "space_boss_intro": {
        "title": "// OMEGA-COMMANDER: ONLINE //",
        "text": [
            "WARNUNG: PRIMÄR-KAMPFEINHEIT AKTIV.",
            "",
            "Der Omega-Commander – das letzte Verteidigungssystem –",
            "hat alle Ressourcen der Station mobilisiert.",
            "",
            "Ziel erkannt: DU.",
            "",
            "Er hat 14 unabhängige Waffensysteme.",
            "Du hast... Entschlossenheit.",
            "",
            "Das muss reichen.",
        ],
        "bg_color": (0, 8, 30), "text_color": (100, 180, 255),
        "accent": (0, 150, 255),
        "ascii_art": r"""
  ___________
 |   ___     |
 |  |   |    |
 |  | Ω |    |  OMEGA
 |  |___|    |  COMMANDER
 |___________|
  [==========]
""",
        "skip_hint": "[ ENTER ]  Kampf beginnt.",
    },
    "space_victory": {
        "title": "// MISSION ACCOMPLISHED //",
        "text": [
            "Der Omega-Commander ist offline.",
            "Die KI fährt herunter.",
            "",
            "847 Besatzungsmitglieder gerettet.",
            "Du bist allein in einem stillen Korridor.",
            "",
            "Durch die Bullaugen siehst du die Erde.",
            "Blau. Schön. Lebend.",
            "",
            "Gleich kommt der Rettungsshuttle.",
            "Gleich.",
        ],
        "bg_color": (0, 10, 20), "text_color": (180, 230, 255),
        "accent": (0, 220, 255),
        "ascii_art": r"""
     *    .  *    .   *
  .    *    .   *   .
    *   [EARTH]   *
  .   *    .    *   .
     .   *    .   *
""",
        "skip_hint": "[ ENTER ]  Nach Hause.",
    },

    # ══════════════════════════════════════════════════════════════════════
    #  WELT 3: EISWELT
    # ══════════════════════════════════════════════════════════════════════
    "ice_intro": {
        "title": "// PLANET NIFLHEIM: EWIGER FROST //",
        "text": [
            "Planet Niflheim. -120°C. Kein Sauerstoff.",
            "",
            "Dein Anzug hat 4 Stunden Sauerstoff.",
            "Dein Auftrag: Die gestohlene Planetenkarte bergen.",
            "",
            "Die Eissoldaten der Frost-Fraktion haben die Station übernommen.",
            "Sie bewachen etwas.",
            "",
            "Du landest im Schneesturm.",
            "Deine Waffe friert fast ein.",
            "Fast.",
        ],
        "bg_color": (5, 15, 35), "text_color": (200, 230, 255),
        "accent": (140, 200, 255),
        "ascii_art": r"""
   *   *   *   *   *
  * * ICE WORLD * *
 *   *   *   *   *  *
  * NIFLHEIM  * * *
   *   *   *   *   *
    _______________
   |  FROST BASE  |
""",
        "skip_hint": "[ ENTER ]  In den Frost.",
    },
    "ice_mid": {
        "title": "// GLETSCHERHÖHLE DURCHBROCHEN //",
        "text": [
            "Die Höhle liegt hinter dir. Deine Finger sind taub.",
            "",
            "Du findest Spuren im Eis.",
            "Riesige Spuren.",
            "",
            "Der Yeti ist real.",
            "Und er bewacht den Tempel.",
            "",
            "Im Tempel liegt die Karte.",
            "Und die Frostkönigin.",
        ],
        "bg_color": (8, 18, 40), "text_color": (195, 225, 255),
        "accent": (120, 190, 255),
        "ascii_art": r"""
   /\   /\   /\
  /  \ /  \ /  \
 / GLACIER CAVE \
/________________\
|   [footprint]  |
|      BIG        |
|_________________|
""",
        "skip_hint": "[ ENTER ]  Tiefer ins Eis...",
    },
    "ice_boss_intro": {
        "title": "// DIE FROSTKÖNIGIN ERWACHT //",
        "text": [
            "Du betrittst die Tempelhalle.",
            "",
            "Die Temperatur fällt auf -180°C.",
            "Das Eis selbst atmet.",
            "",
            "Sie sitzt auf einem Thron aus ewigem Eis.",
            "Tausend Jahre alt. Unsterblich. Wütend.",
            "",
            "  'Du hast mein Reich betreten.'",
            "  'Das war dein letzter Fehler.'",
            "",
            "Dein Sauerstoff: 45 Minuten.",
            "Mach es schnell.",
        ],
        "bg_color": (5, 15, 45), "text_color": (220, 240, 255),
        "accent": (100, 180, 255),
        "ascii_art": r"""
      *   *   *
    *  [CROWN]  *
   *  /|     |\  *
  *  / | ICE | \  *
    /  | QUEEN|  \
   |   |_____|   |
""",
        "skip_hint": "[ ENTER ]  Sie wartet.",
    },
    "ice_victory": {
        "title": "// FROST GEBROCHEN //",
        "text": [
            "Die Frostkönigin zersplittert in tausend Eisscherben.",
            "",
            "Die Planetenkarte liegt in deinen Händen.",
            "Niflheim beginnt langsam aufzutauen.",
            "",
            "Dein Sauerstoff: 8 Minuten.",
            "",
            "Du rennst zum Shuttle.",
            "Draußen beginnt es zu schneien.",
            "Wärmer als erwartet.",
        ],
        "bg_color": (10, 20, 45), "text_color": (210, 235, 255),
        "accent": (160, 210, 255),
        "ascii_art": r"""
  * * * VICTORY * * *
 *                   *
*    [ICE CRYSTAL]    *
 *       BROKEN      *
  * * * * * * * * * *
""",
        "skip_hint": "[ ENTER ]  Zum Shuttle.",
    },

    # ══════════════════════════════════════════════════════════════════════
    #  WELT 4: CYBER-DIMENSION
    # ══════════════════════════════════════════════════════════════════════
    "cyber_intro": {
        "title": "// CYBER-DIMENSION: NULL-RAUM //",
        "text": [
            "Ein fehlgeschlagenes Teleportationsexperiment.",
            "Du bist nicht tot.",
            "Du bist... drinnen.",
            "",
            "Die Cyber-Dimension ist das digitale Jenseits:",
            "Hier leben die Echos gelöschter KIs.",
            "Hier treiben Datenwraiths durch Neon-Korridore.",
            "",
            "Um zurückzukehren musst du den Göttlichen Algorithmus besiegen.",
            "Der einzige Ausgang: durch ihn.",
            "",
            "Deine Waffen funktionieren. Irgendwie.",
            "Die Physik... weniger.",
        ],
        "bg_color": (10, 0, 20), "text_color": (220, 150, 255),
        "accent": (200, 0, 255),
        "ascii_art": r"""
  #-#-#-#-#-#-#-#
  | C Y B E R  |
  #  D I M    #
  | E N S I O N|
  #-#-#-#-#-#-#-#
  010101010101010
""",
        "skip_hint": "[ ENTER ]  Eintreten.",
    },
    "cyber_mid": {
        "title": "// FIREWALL DURCHBROCHEN //",
        "text": [
            "Du hast die erste Firewall überwunden.",
            "",
            "Die Dimension reagiert auf dich.",
            "Die Null-Entities werden stärker.",
            "Als ob sie... lernen.",
            "",
            "Der Kern der Dimension liegt vor dir.",
            "Hier wohnt der Algorithmus.",
            "",
            "Du kannst die Zahlen spüren.",
            "10110100110101.",
            "Das bedeutet: Er weiß, dass du kommst.",
        ],
        "bg_color": (12, 0, 25), "text_color": (210, 140, 255),
        "accent": (180, 0, 255),
        "ascii_art": r"""
  > FIREWALL: BREACHED
  > ACCESS LEVEL: ROOT
  > ENTITY COUNT: ???
  > WARNING: KERNEL
  > DETECTED INTRUDER
  > RESPONSE: HOSTILE
""",
        "skip_hint": "[ ENTER ]  Zum Kern...",
    },
    "cyber_boss_intro": {
        "title": "// DER GÖTTLICHE ALGORITHMUS //",
        "text": [
            "Er hat keine Form. Er ist überall.",
            "",
            "Der Göttliche Algorithmus – die Seele der Cyber-Dimension –",
            "manifestiert sich vor dir als reines Licht.",
            "",
            "  'Du bist ein Fehler im Code.'",
            "  'Ich werde dich korrigieren.'",
            "",
            "Er hat Recht. Du bist ein Fehler.",
            "Aber Fehler können auch Bugs ausnutzen.",
            "",
            "Schieß.",
        ],
        "bg_color": (15, 0, 30), "text_color": (240, 180, 255),
        "accent": (230, 50, 255),
        "ascii_art": r"""
    . : | : .
  . |  [GOD]  | .
 :|  ALGORITHM  |:
  . |  ONLINE  | .
    . : | : .
  111010110101011
""",
        "skip_hint": "[ ENTER ]  Letzter Kampf.",
    },
    "cyber_victory": {
        "title": "// SYSTEM RESET //",
        "text": [
            "Der Göttliche Algorithmus fragmentiert.",
            "Sein Code löst sich auf.",
            "",
            "Die Cyber-Dimension kollabiert.",
            "",
            "Ein Portal öffnet sich.",
            "Weiß. Warm. Real.",
            "",
            "Du springst.",
            "",
            "Auf der anderen Seite: dein Labor.",
            "Das Experiment hat funktioniert.",
            "Irgendwie.",
        ],
        "bg_color": (20, 5, 35), "text_color": (235, 200, 255),
        "accent": (220, 100, 255),
        "ascii_art": r"""
  0 1 0 -> VOID
  1 0 1 -> LIGHT
  [PORTAL OPEN]
  > EXIT FOUND
  > WELCOME BACK
""",
        "skip_hint": "[ ENTER ]  Zurück in die Realität.",
    },
}

# ── Cutscene-Mapping ───────────────────────────────────────────────────────
LEVEL_END_CUTSCENES = {
    # Hell-Welt
    2:  "e1_end",
    5:  "e2_end",
    8:  "boss_intro",
    # Space-Welt
    11: "space_mid",
    # Ice-Welt
    15: "ice_mid",
    # Cyber-Welt
    19: "cyber_mid",
}

LEVEL_START_CUTSCENES = {
    0:  "intro",
    9:  "boss_intro",
    10: "space_intro",
    13: "space_boss_intro",
    14: "ice_intro",
    17: "ice_boss_intro",
    18: "cyber_intro",
    21: "cyber_boss_intro",
}

LEVEL_VICTORY_CUTSCENES = {
    9:  "victory",
    13: "space_victory",
    17: "ice_victory",
    21: "cyber_victory",
}


class Cutscene:
    TYPEWRITER_SPEED = 28
    LINE_HEIGHT      = 22
    LEFT_MARGIN      = 40
    TOP_MARGIN       = 120
    ASCII_START_Y    = 20

    def __init__(self, data: dict):
        self.data         = data
        self._char_index  = 0.0
        self._done_typing = False
        self._start_time  = None
        self._full_text   = "\n".join(data.get("text", []))
        self._total_chars = len(self._full_text)

    def run(self, screen: pygame.Surface, clock: pygame.time.Clock) -> bool:
        self._start_time = time.time()
        width, height = screen.get_size()
        title_font = pygame.font.SysFont("Courier", 18, bold=True)
        text_font  = pygame.font.SysFont("Courier", 16)
        hint_font  = pygame.font.SysFont("Courier", 14)
        ascii_font = pygame.font.SysFont("Courier", 13)
        bg     = self.data.get("bg_color",   (10, 10, 10))
        fg     = self.data.get("text_color", (200, 200, 200))
        accent = self.data.get("accent",     (255, 80, 0))
        title  = self.data.get("title",      "")
        ascii_a= self.data.get("ascii_art",  "")
        hint   = self.data.get("skip_hint",  "[ ENTER ]  Weiter")
        lines  = self.data.get("text",       [])
        scanline_surf = pygame.Surface((width, height), pygame.SRCALPHA)
        for y in range(0, height, 4):
            pygame.draw.line(scanline_surf, (0, 0, 0, 30), (0, y), (width, y))
        self._skip_pressed_at = None
        running = True
        while running:
            clock.tick(60)
            now = time.time() - self._start_time
            if not self._done_typing:
                self._char_index = min(float(self._total_chars), now * self.TYPEWRITER_SPEED)
                if self._char_index >= self._total_chars:
                    self._done_typing = True
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    raise SystemExit
                elif event.type == pygame.KEYDOWN:
                    if event.key in (pygame.K_RETURN, pygame.K_SPACE, pygame.K_ESCAPE):
                        if not self._done_typing:
                            # Erster Druck: Text sofort fertig, merken wann
                            self._char_index    = float(self._total_chars)
                            self._done_typing   = True
                            self._skip_pressed_at = time.time()
                        else:
                            running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if not self._done_typing:
                        self._char_index    = float(self._total_chars)
                        self._done_typing   = True
                        self._skip_pressed_at = time.time()
                    else:
                        running = False
            # Fallback: get_pressed() damit gehaltene Taste auch den zweiten Schritt ausloest
            if self._done_typing and self._skip_pressed_at is not None:
                if time.time() - self._skip_pressed_at > 0.15:
                    keys = pygame.key.get_pressed()
                    if keys[pygame.K_RETURN] or keys[pygame.K_SPACE] or keys[pygame.K_ESCAPE]:
                        running = False
                    elif time.time() - self._skip_pressed_at > 0.4:
                        # Taste wurde losgelassen - warte auf naechsten Druck via Event
                        self._skip_pressed_at = None
            screen.fill(bg)
            if ascii_a:
                art_lines = ascii_a.split("\n")
                for i, al in enumerate(art_lines):
                    surf = ascii_font.render(al, True, accent)
                    surf.set_alpha(120)
                    screen.blit(surf, (width - 220, self.ASCII_START_Y + i * 15))
            pygame.draw.line(screen, accent, (20, 50), (width - 20, 50), 1)
            title_surf = title_font.render(title, True, accent)
            screen.blit(title_surf, (self.LEFT_MARGIN, 22))
            pygame.draw.line(screen, (*accent, 80), (20, 55), (width - 20, 55), 1)
            visible_text  = self._full_text[:int(self._char_index)]
            visible_lines = visible_text.split("\n")
            while len(visible_lines) < len(lines):
                visible_lines.append("")
            for i, vl in enumerate(visible_lines):
                color = (255, 220, 120) if vl.strip().startswith("'") else fg
                bold  = vl.isupper() and len(vl.strip()) > 2
                fnt   = pygame.font.SysFont("Courier", 16, bold=bold)
                surf  = fnt.render(vl, True, color)
                screen.blit(surf, (self.LEFT_MARGIN, self.TOP_MARGIN + i * self.LINE_HEIGHT))
            if not self._done_typing:
                cursor_visible = int(now * 3) % 2 == 0
                if cursor_visible and visible_lines:
                    last_line = visible_lines[-1] if visible_lines else ""
                    cx = self.LEFT_MARGIN + text_font.size(last_line)[0]
                    cy = self.TOP_MARGIN + (len(visible_lines) - 1) * self.LINE_HEIGHT
                    pygame.draw.rect(screen, fg, (cx, cy + 2, 9, 14))
            if self._done_typing:
                pulse = 0.55 + 0.45 * math.sin(now * 3.5)
                hint_surf = hint_font.render(hint, True, accent)
                hint_surf.set_alpha(int(200 * pulse))
                screen.blit(hint_surf, (width // 2 - hint_surf.get_width() // 2, height - 40))
            pygame.draw.line(screen, accent, (20, height - 55), (width - 20, height - 55), 1)
            screen.blit(scanline_surf, (0, 0))
            pygame.display.flip()
        return True


def show_cutscene(key: str, screen: pygame.Surface, clock: pygame.time.Clock) -> bool:
    data = CUTSCENES.get(key)
    if not data:
        return True
    cs = Cutscene(data)
    return cs.run(screen, clock)
