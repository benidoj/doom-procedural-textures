"""
main.py  –  Python Doom-Klon
4 Welten: Hölle (10 Level), Weltall-Station (4 Level),
          Eiswelt (4 Level), Cyber-Dimension (4 Level).
"""
import math
import os
import random
import sys
import time
# SDL-Hints: erzwing pygame auf Hauptmonitor (Windows 11 Multi-Monitor Problem)
# SDL_VIDEO_CENTERED: Fenster in Bildschirmmitte (nicht oben-links)
os.environ["SDL_VIDEO_CENTERED"] = "1"
os.environ["SDL_VIDEO_CENTERED"] = "1"
import pygame
pygame.init()

try:
    import numpy as np  # für schnelle Texture-Strip-Rendering
except ImportError:
    np = None  # Fallback auf langsameren Weg

try:
    import doom_clone.textures as textures
    import doom_clone.sprites  as sprites
    import doom_clone.raycast  as rc
    import doom_clone.sounds   as sounds
    import doom_clone.particles as _p_mod
    import doom_clone.gfx_utils as gfx
    from doom_clone.weapons   import make_pistol, make_shotgun, make_rifle, make_plasma, make_rocket as mk_rocket
    import doom_clone.weapons as _wmod
    from doom_clone.editor    import Editor
    from doom_clone.enemies   import spawn_enemies
    from doom_clone.cutscenes import (show_cutscene, LEVEL_END_CUTSCENES,
                                      LEVEL_START_CUTSCENES, LEVEL_VICTORY_CUTSCENES)
except ModuleNotFoundError:
    import textures
    import sprites
    import raycast as rc
    import sounds
    import particles
    import gfx_utils
    from weapons   import make_pistol, make_shotgun, make_rifle, make_plasma, make_rocket as mk_rocket
    import weapons as _wmod
    from editor    import Editor
    from enemies   import spawn_enemies
    from cutscenes import (show_cutscene, LEVEL_END_CUTSCENES,
                           LEVEL_START_CUTSCENES, LEVEL_VICTORY_CUTSCENES)

WIDTH, HEIGHT   = 640, 480
FOV             = math.radians(60)
FPS             = 60
PLAYER_MAX_HP   = 100
DMG_COOLDOWN    = 0.8
MELEE_DIST      = 1.1
GLORY_KILL_HEALTH_THRESHOLD = 0.25
GLORY_KILL_DIST             = 2.2
GLORY_KILL_HEALTH_REWARD    = 20
STAGGER_BLINK_SPEED         = 8.0
ROCKET_JUMP_RADIUS          = 2.4
ROCKET_JUMP_FORCE           = 11.5
ROCKET_JUMP_SELF_DAMAGE     = 22
ROCKET_JUMP_FRICTION        = 7.5
ROCKET_JUMP_MAX_SPEED       = 10.0
MAX_LOOK_OFFSET             = 100           # Max. Blickneigung in Pixel (nicht HEIGHT!)
LOOK_SPEED                  = 260.0
LOOK_WHEEL_STEP             = 28
LOOK_CENTER_SPEED           = 360.0

def _clamp(v, lo=0, hi=255):
    """Farbkanal-Klammerung."""
    return max(lo, min(hi, int(v)))

MAX_RENDER_DIST = 24.0        # Original Rendering-Abstand
TEXTURE_SIZE    = 64          # Original Texturgröße
HUD_HEIGHT      = 80           # HUD-Höhe (angepasst)

# ── Distanz-Fog pro Welt ─────────────────────────────────────────────
FOG_CONFIG = {
    'hell':     {'near': 6.0, 'far': 20.0, 'color': (30, 10, 3),   'intensity': 0.45},
    'space':    {'near': 8.0, 'far': 24.0, 'color': (3, 3, 6),      'intensity': 0.40},
    'ice':      {'near': 8.0, 'far': 22.0, 'color': (80, 110, 150), 'intensity': 0.40},
    'cyber':    {'near': 6.0, 'far': 22.0, 'color': (3, 15, 8),     'intensity': 0.35},
}

# Welt-Name -> Fog-Schlüssel Mapping pro Level
WORLD_NAME_MAP = {
    **{i: 'hell'   for i in range(10)},
    **{i: 'space'  for i in range(10, 14)},
    **{i: 'ice'    for i in range(14, 18)},
    **{i: 'cyber'  for i in range(18, 22)},
}

# ══════════════════════════════════════════════════════════════════════════════
#  LEVEL-DEFINITIONEN
# ══════════════════════════════════════════════════════════════════════════════

# Jede Welt hat eine eigene Textur-Palette und Atmosphäre.
# 'world': welche Texturenpalette wird geladen
# 'ceiling_color' / 'floor_color': Atmosphäre
LEVELS = [
    # ── WELT 1: HÖLLE (Level 0-9) ─────────────────────────────────────────
    {
        'name': 'E1M1: Hangar', 'world': 'hell',
        'ceiling_color': (80,80,110), 'floor_color': (50,50,60),
        'grid': [
            "111111111111111111",
            "100000000000000001",
            "102200000000003301",
            "100010111011100001",
            "100010100010100001",
            "100000700000000001",
            "100010100010100001",
            "100010111011100001",
            "100000000000000001",
            "111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,4,'health',25),(11,4,'ammo',20),(14,7,'health',15)],
    },
    {
        'name': 'E1M2: Deimos Lab', 'world': 'hell',
        'ceiling_color': (80,80,110), 'floor_color': (50,50,60),
        'grid': [
            "111111111111111111",
            "100000000000000001",
            "102222000003331101",
            "100000000000000001",
            "101110111011101001",
            "100000700000001001",
            "101110100011101001",
            "100000000000000001",
            "100000000000000001",
            "111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'ammo',20),(11,6,'health',20),(15,3,'health',15),(8,8,'ammo',15)],
    },
    {
        'name': 'E1M3: Toxin Refinery', 'world': 'hell',
        'ceiling_color': (60,80,60), 'floor_color': (40,55,40),
        'grid': [
            "111111111111111111",
            "100000000000000001",
            "103300000000044401",
            "100000111011100001",
            "100101000010100001",
            "100100700000100001",
            "100101000010100001",
            "100000111011100001",
            "100000000000000001",
            "111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,3,'ammo',25),(13,5,'health',30),(5,8,'ammo',20),(15,8,'health',20)],
    },
    {
        'name': 'E2M1: Phobos Anomaly', 'world': 'hell',
        'ceiling_color': (70,70,100), 'floor_color': (45,45,55),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10222000050000033301",
            "10000001010000000001",
            "10111101010011111001",
            "10000000070000000001",
            "10111101010011111001",
            "10000001010000000001",
            "10222000000000033301",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,4,'health',25),(10,5,'ammo',30),(15,4,'health',25),(8,9,'ammo',20),(14,9,'weapon',0)],
    },
    {
        'name': 'E2M2: Deimos Anomaly', 'world': 'hell',
        'ceiling_color': (70,70,100), 'floor_color': (45,45,55),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10333000050000044401",
            "10000011010100000001",
            "10110001010100011001",
            "10000000070000000001",
            "10110001010100011001",
            "10000011010100000001",
            "10333000000000044401",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',30),(11,5,'ammo',35),(16,3,'health',30),(7,9,'ammo',25),(15,9,'health',25),(3,6,'weapon',1)],
    },
    {
        'name': 'E2M3: Command Center', 'world': 'hell',
        'ceiling_color': (60,60,90), 'floor_color': (40,40,50),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10444000060000055501",
            "10000010010100000001",
            "10110010010100011001",
            "10000000070000000001",
            "10110010010100011001",
            "10000010010100000001",
            "10444000000000055501",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',35),(12,5,'ammo',40),(16,8,'health',35),(8,9,'ammo',30),(4,9,'health',30),(10,2,'weapon',2)],
    },
    {
        'name': 'E3M1: Slough of Despair', 'world': 'hell',
        'ceiling_color': (80,40,40), 'floor_color': (50,25,25),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10555000060000066601",
            "10000011010110000001",
            "10101001010010101001",
            "10000000070000000001",
            "10101001010010101001",
            "10000011010110000001",
            "10555000000000066601",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,4,'health',40),(12,5,'ammo',45),(16,4,'health',35),(8,9,'ammo',35),(14,9,'health',30),(10,1,'weapon',3),(3,8,'ammo',30)],
    },
    {
        'name': 'E3M2: Pandemonium', 'world': 'hell',
        'ceiling_color': (90,30,30), 'floor_color': (55,20,20),
        'grid': [
            "111111111111111111111",
            "100000000000000000001",
            "106660000060000011101",
            "100000110101100000001",
            "101100100000100110001",
            "100000000070000000001",
            "101100100000100110001",
            "100000110101100000001",
            "106660000000000011101",
            "100000000000000000001",
            "111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',45),(13,5,'ammo',50),(17,3,'health',40),(8,9,'ammo',40),(16,9,'health',35),(11,1,'weapon',4),(3,7,'ammo',35),(18,7,'health',35)],
    },
    {
        'name': 'E3M3: Dis', 'world': 'hell',
        'ceiling_color': (100,20,20), 'floor_color': (60,15,15),
        'grid': [
            "111111111111111111111",
            "100000000000000000001",
            "106660000060000066601",
            "100000110101100000001",
            "101100100101100110001",
            "100000000070000000001",
            "101100100101100110001",
            "100000110101100000001",
            "106660000000000066601",
            "100000000000000000001",
            "111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',50),(13,5,'ammo',55),(17,3,'health',45),(9,9,'ammo',45),(15,9,'health',40),(10,1,'weapon',0),(3,6,'ammo',40),(18,6,'health',40),(10,5,'ammo',30)],
    },
    {
        'name': 'BOSS: Icon of Sin', 'world': 'hell',
        'ceiling_color': (50,50,80), 'floor_color': (40,40,30),
        'grid': [
            "1111111111111111111111",
            "1000000000000000000001",
            "1066600000000000066601",
            "1000001000000010000001",
            "1011001000000010011001",
            "1000000000000000000001",
            "1000000000000000000001",
            "1011001000000010011001",
            "1000001000000010000001",
            "1066600000000000066601",
            "1000000000000000000001",
            "1111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,5,'health',50),(14,5,'health',50),(7,6,'ammo',60),(14,6,'ammo',60),(10,3,'health',40),(10,8,'ammo',50),(4,9,'health',45),(17,9,'health',45),(3,2,'weapon',4),(18,2,'weapon',3)],
    },

    # ── WELT 2: WELTALL-STATION (Level 10-13) ─────────────────────────────
    {
        'name': 'SPACE 1: Andockschleuse', 'world': 'space',
        'ceiling_color': (5,10,30), 'floor_color': (15,15,25),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10110000000000001101",
            "10000010000010000001",
            "10000010000010000001",
            "10000000070000000001",
            "10000010000010000001",
            "10000010000010000001",
            "10110000000000001101",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',25),(10,5,'ammo',30),(15,3,'health',25),(8,8,'ammo',20),(14,8,'health',20)],
    },
    {
        'name': 'SPACE 2: Reaktorraum', 'world': 'space',
        'ceiling_color': (0,8,25), 'floor_color': (10,12,22),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10222000000000022201",
            "10000011000110000001",
            "10110001000100011001",
            "10000000070000000001",
            "10110001000100011001",
            "10000011000110000001",
            "10222000000000022201",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',30),(12,5,'ammo',35),(16,3,'health',30),(7,9,'ammo',25),(15,9,'health',25),(10,2,'weapon',2)],
    },
    {
        'name': 'SPACE 3: Kommandozentrale', 'world': 'space',
        'ceiling_color': (0,5,20), 'floor_color': (8,10,20),
        'grid': [
            "111111111111111111111",
            "100000000000000000001",
            "103330000000000033301",
            "100000110101100000001",
            "101100100000100110001",
            "100000000070000000001",
            "101100100000100110001",
            "100000110101100000001",
            "103330000000000033301",
            "100000000000000000001",
            "111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',35),(13,5,'ammo',40),(17,3,'health',35),(8,9,'ammo',35),(16,9,'health',30),(11,1,'weapon',3),(3,7,'ammo',30)],
    },
    {
        'name': 'SPACE BOSS: Omega-Commander', 'world': 'space',
        'ceiling_color': (0,3,15), 'floor_color': (5,8,18),
        'grid': [
            "1111111111111111111111",
            "1000000000000000000001",
            "1022200000000000022201",
            "1000001000000010000001",
            "1011001000000010011001",
            "1000000000000000000001",
            "1000000000000000000001",
            "1011001000000010011001",
            "1000001000000010000001",
            "1022200000000000022201",
            "1000000000000000000001",
            "1111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,5,'health',50),(14,5,'health',50),(7,6,'ammo',60),(14,6,'ammo',60),(10,3,'health',40),(10,8,'ammo',50),(3,2,'weapon',4),(18,2,'weapon',3)],
    },

    # ── WELT 3: EISWELT (Level 14-17) ─────────────────────────────────────
    {
        'name': 'ICE 1: Eingefrorene Station', 'world': 'ice',
        'ceiling_color': (100,140,180), 'floor_color': (60,80,110),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10111000000000011101",
            "10000000110110000001",
            "10000110000001100001",
            "10000000070000000001",
            "10000110000001100001",
            "10000000110110000001",
            "10111000000000011101",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',25),(10,5,'ammo',30),(15,4,'health',25),(8,8,'ammo',20)],
    },
    {
        'name': 'ICE 2: Gletscherhöhle', 'world': 'ice',
        'ceiling_color': (80,120,170), 'floor_color': (50,70,100),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10222000000000022201",
            "10000010100101000001",
            "10111010000010111001",
            "10000000070000000001",
            "10111010000010111001",
            "10000010100101000001",
            "10222000000000022201",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,2,'health',30),(12,5,'ammo',35),(16,3,'health',30),(7,9,'ammo',25),(3,5,'weapon',1)],
    },
    {
        'name': 'ICE 3: Tempel des Frosts', 'world': 'ice',
        'ceiling_color': (60,100,160), 'floor_color': (40,60,95),
        'grid': [
            "111111111111111111111",
            "100000000000000000001",
            "133300000000000033301",
            "100000110000110000001",
            "101100010000100110001",
            "100000000070000000001",
            "101100010000100110001",
            "100000110000110000001",
            "133300000000000033301",
            "100000000000000000001",
            "111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',35),(12,5,'ammo',40),(17,4,'health',35),(8,9,'ammo',35),(14,8,'health',30),(10,1,'weapon',3),(3,7,'ammo',30)],
    },
    {
        'name': 'ICE BOSS: Frostkönigin', 'world': 'ice',
        'ceiling_color': (40,80,150), 'floor_color': (30,50,85),
        'grid': [
            "1111111111111111111111",
            "1000000000000000000001",
            "1033300000000000033301",
            "1000001000000010000001",
            "1011001000000010011001",
            "1000000000000000000001",
            "1000000000000000000001",
            "1011001000000010011001",
            "1000001000000010000001",
            "1033300000000000033301",
            "1000000000000000000001",
            "1111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,5,'health',50),(14,5,'health',50),(7,6,'ammo',60),(14,6,'ammo',60),(10,3,'health',40),(10,8,'ammo',50),(3,2,'weapon',4),(18,2,'weapon',3)],
    },

    # ── WELT 4: CYBER-DIMENSION (Level 18-21) ─────────────────────────────
    {
        'name': 'CYBER 1: Datenebene', 'world': 'cyber',
        'ceiling_color': (10,0,25), 'floor_color': (5,0,15),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10110000110011000101",
            "10000000000000000001",
            "10001100000001100001",
            "10000000070000000001",
            "10001100000001100001",
            "10000000000000000001",
            "10110000110011000101",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',25),(10,5,'ammo',30),(15,4,'health',25),(8,8,'ammo',20),(14,2,'weapon',1)],
    },
    {
        'name': 'CYBER 2: Firewall-Labyrinth', 'world': 'cyber',
        'ceiling_color': (15,0,35), 'floor_color': (8,0,20),
        'grid': [
            "11111111111111111111",
            "10000000000000000001",
            "10222000000000022201",
            "10000010101010000001",
            "10111000000000111001",
            "10000000070000000001",
            "10111000000000111001",
            "10000010101010000001",
            "10222000000000022201",
            "10000000000000000001",
            "11111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(6,3,'health',30),(12,5,'ammo',35),(16,3,'health',30),(7,9,'ammo',25),(3,6,'weapon',2)],
    },
    {
        'name': 'CYBER 3: Kernel-Kern', 'world': 'cyber',
        'ceiling_color': (20,0,45), 'floor_color': (12,0,28),
        'grid': [
            "111111111111111111111",
            "100000000000000000001",
            "144400000000000044401",
            "100000110101100000001",
            "101100100000100110001",
            "100000000070000000001",
            "101100100000100110001",
            "100000110101100000001",
            "144400000000000044401",
            "100000000000000000001",
            "111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(5,3,'health',35),(13,5,'ammo',40),(17,4,'health',35),(8,9,'ammo',35),(14,8,'health',30),(10,1,'weapon',3),(3,7,'ammo',30)],
    },
    {
        'name': 'CYBER BOSS: Goettlicher Algorithmus', 'world': 'cyber',
        'ceiling_color': (25,0,55), 'floor_color': (15,0,35),
        'grid': [
            "1111111111111111111111",
            "1000000000000000000001",
            "1055500000000000055501",
            "1000001000000010000001",
            "1011001000000010011001",
            "1000000000000000000001",
            "1000000000000000000001",
            "1011001000000010011001",
            "1000001000000010000001",
            "1055500000000000055501",
            "1000000000000000000001",
            "1111111111111111111111",
        ],
        'start': (1.5, 1.5),
        'pickups': [(7,5,'health',50),(14,5,'health',50),(7,6,'ammo',60),(14,6,'ammo',60),(10,3,'health',40),(10,8,'ammo',50),(3,2,'weapon',4),(18,2,'weapon',3),(10,5,'ammo',40)],
    },
]

# Welche Level-Indizes sind Boss-Level (für Boss-HP-Anzeige)
BOSS_LEVELS = {9, 13, 17, 21}

# Welt-Gruppen für das Menü
WORLDS = [
    {'name': '☠  HÖLLE',           'levels': list(range(0, 10)),  'color': (220, 50, 50)},
    {'name': '🚀 WELTALL-STATION', 'levels': list(range(10, 14)), 'color': (0, 180, 255)},
    {'name': '❄  EISWELT',         'levels': list(range(14, 18)), 'color': (140, 200, 255)},
    {'name': '⚡ CYBER-DIMENSION', 'levels': list(range(18, 22)), 'color': (200, 50, 255)},
]

# Boss-Typ pro Welt für HP-Anzeige
BOSS_ENEMY_TYPE = {9: 'CyberDemon', 13: 'SpaceBoss', 17: 'FrostBoss', 21: 'CyberBoss'}
BOSS_LABEL      = {9: 'CYBERDEMON', 13: 'OMEGA-COMMANDER', 17: 'FROSTKÖNIGIN', 21: 'GOETT. ALGORITHMUS'}


# ── Pickup ────────────────────────────────────────────────────────────────────
class Pickup:
    def __init__(self, x, y, pickup_type='ammo', value=0, weapon_index=None):
        self.x = x; self.y = y
        self.pickup_type  = pickup_type
        self.value        = value
        self.weapon_index = weapon_index
        self.picked_up    = False
        self.sprite       = None

    def create_sprite(self):
        surf = sprites.make_pickup_sprite(self.pickup_type, size=22)
        self.sprite = sprites.AnimatedSprite(self.x, self.y, [surf])
        return self.sprite



PICKUP_GLOW_COLORS = {

    'health':   ((120, 255, 80, 40), (60, 255, 30, 70)),
    'ammo':     ((255, 220, 50, 40), (200, 180, 30, 70)),
    'armor':    ((80, 160, 255, 40), (40, 100, 220, 70)),
    'weapon':   ((100, 150, 255, 50), (60, 100, 220, 90)),
}


EXPLOSION_PARTICLES: list = []  # Burst particles on enemy death / wall impact
def _get_pickup_glow(pickup_type):

    return PICKUP_GLOW_COLORS.get(pickup_type, ((128, 128, 128, 30), (80, 80, 80, 50)))

MUZZLE_FLASHES: list = []

def _render_muzzle_flashes(screen, pitch_offset=0):
    if not MUZZLE_FLASHES: return
    w, h = screen.get_size()
    cx, cy = w // 2, int(h // 2 + pitch_offset)
    now = time.time()
    for f in MUZZLE_FLASHES[:]:
        t = now - f['start']
        if t > f['dur']:
            MUZZLE_FLASHES.remove(f); continue
        intensity = 1.0 - t / f['dur']
        length = max(5, int(18 * intensity))
        ang = f['angle']
        ex = max(0, min(w-1, int(cx + math.cos(ang) * length)))
        ey = max(0, min(h-1, int(cy + math.sin(ang) * length)))
        color = (255, int(180 * intensity), 0)
        pygame.draw.line(screen, color, (cx, cy), (ex, ey), max(1, int(3 * intensity)))


_glory_kill_anim = {'active': False, 'start': 0.0, 'duration': 0.55, 'phase': ''}

def _start_glory_kill_anim():
    _glory_kill_anim['active'] = True
    _glory_kill_anim['start']  = time.time()

def _render_glory_kill_overlay(screen):
    if not _glory_kill_anim['active']: return
    w, h = screen.get_size()
    t = time.time() - _glory_kill_anim['start']
    dur = _glory_kill_anim['duration']
    if t >= dur:
        _glory_kill_anim['active'] = False; return
    prog = t / dur
    if prog < 0.15:
        alpha = int(220 * (1.0 - prog / 0.15))
        flash = pygame.Surface((w, h), pygame.SRCALPHA)
        flash.fill((255, 255, 220, alpha))
        screen.blit(flash, (0, 0))
    elif prog < 0.65:
        p2 = (prog - 0.15) / 0.50
        alpha = int(160 * (1.0 - p2))
        flash = pygame.Surface((w, h), pygame.SRCALPHA)
        flash.fill((200, 0, 0, alpha))
        screen.blit(flash, (0, 0))
        import random
        rng = random.Random(int(_glory_kill_anim['start'] * 1000))
        splat_fade = max(0.0, 1.0 - p2 * 2.0)
        if splat_fade > 0:
            for _ in range(12):
                sx = rng.randint(0, w); sy = rng.randint(0, h // 2 + 60)
                sr = rng.randint(6, 22); sa = int(180 * splat_fade)
                circ = pygame.Surface((sr*2, sr*2), pygame.SRCALPHA)
                pygame.draw.circle(circ, (180, 0, 0, sa), (sr, sr), sr)
                screen.blit(circ, (sx - sr, sy - sr))
    big_font = pygame.font.SysFont(None, 52, bold=True)
    p3 = max(0.0, (prog - 0.55) / 0.45)
    txt_alpha = int(255 * min(1.0, p3 * 2.5))
    if txt_alpha > 0:
        txt_surf = big_font.render("GLORY KILL!", True, (255, 80, 0))
        txt_surf.set_alpha(txt_alpha)
        screen.blit(txt_surf, (w // 2 - txt_surf.get_width() // 2, h // 2 - 60))

def _render_glory_kill_prompt(screen, font, visible):
    if not visible: return
    w, h = screen.get_size()
    pulse = 0.5 + 0.5 * math.sin(time.time() * STAGGER_BLINK_SPEED)
    prompt_font = pygame.font.SysFont(None, 30, bold=True)
    txt = prompt_font.render("[E]  GLORY KILL", True, (255, int(160 * pulse), 0))
    txt.set_alpha(int(180 + 75 * pulse))
    screen.blit(txt, (w // 2 - txt.get_width() // 2, h // 2 + 30))


def _draw_status_face(screen, x, y, size, hp, hurt=False, moving=False, weapon_name=""):
    hp_ratio = max(0.0, min(1.0, hp / PLAYER_MAX_HP))
    if hp_ratio > 0.65:
        skin = (215, 170, 130); eye_col = (30, 30, 30)
    elif hp_ratio > 0.35:
        skin = (190, 135, 115); eye_col = (50, 20, 20)
    else:
        skin = (150, 85, 85); eye_col = (80, 0, 0)

    rect = pygame.Rect(x - size // 2, y - size // 2, size, size)
    pygame.draw.rect(screen, (18, 18, 18), rect)
    pygame.draw.rect(screen, (120, 100, 70), rect, 2)
    face = rect.inflate(-8, -8)
    pygame.draw.ellipse(screen, skin, face)
    pygame.draw.ellipse(screen, (80, 45, 35), face, 2)

    cx, cy = rect.center
    glance = int(math.sin(time.time() * (10.0 if moving else 3.0)) * (3 if moving else 1))
    brow_drop = 3 if hurt else 0
    eye_y = cy - size // 9 + brow_drop
    eye_dx = size // 6

    if hp <= 0:
        for sx in (-eye_dx, eye_dx):
            pygame.draw.line(screen, eye_col, (cx + sx - 4, eye_y - 4), (cx + sx + 4, eye_y + 4), 2)
            pygame.draw.line(screen, eye_col, (cx + sx + 4, eye_y - 4), (cx + sx - 4, eye_y + 4), 2)
        pygame.draw.ellipse(screen, (50, 0, 0), (cx - size // 8, cy + size // 8, size // 4, size // 8), 2)
    else:
        for sx in (-eye_dx, eye_dx):
            pygame.draw.ellipse(screen, (245, 230, 205), (cx + sx - 7, eye_y - 5, 14, 10))
            pygame.draw.circle(screen, eye_col, (cx + sx + glance, eye_y), 3)
        pygame.draw.line(screen, (55, 30, 25), (cx - eye_dx - 8, eye_y - 9), (cx - eye_dx + 7, eye_y - 7 - brow_drop), 3)
        pygame.draw.line(screen, (55, 30, 25), (cx + eye_dx - 7, eye_y - 7 - brow_drop), (cx + eye_dx + 8, eye_y - 9), 3)

        mouth_y = cy + size // 6
        if hurt or hp_ratio < 0.35:
            pygame.draw.arc(screen, (55, 20, 15), (cx - 13, mouth_y - 1, 26, 18), math.pi * 0.05, math.pi * 0.95, 3)
        elif "rocket" in weapon_name.lower():
            pygame.draw.arc(screen, (45, 25, 15), (cx - 15, mouth_y - 11, 30, 17), 0, math.pi, 3)
            pygame.draw.rect(screen, (235, 220, 190), (cx - 9, mouth_y - 4, 18, 4))
        else:
            pygame.draw.line(screen, (45, 25, 15), (cx - 13, mouth_y), (cx + 13, mouth_y), 3)

    if hp_ratio < 0.5:
        pygame.draw.circle(screen, (150, 0, 0), (cx - size // 4, cy - size // 4), 3)
        pygame.draw.line(screen, (150, 0, 0), (cx - size // 4, cy - size // 4 + 2), (cx - size // 4 - 2, cy - 1), 2)
    if hp_ratio < 0.25:
        pygame.draw.circle(screen, (120, 0, 0), (cx + size // 5, cy - size // 5), 4)
        pygame.draw.line(screen, (120, 0, 0), (cx + size // 5, cy - size // 5 + 3), (cx + size // 5 + 3, cy + size // 9), 2)



class Particle:
    def __init__(self, x, y, vx, vy, life, color=(255, 200, 100), size=3):
        self.x, self.y = x, y
        self.vx, self.vy = vx, vy
        self.life = life; self.max_life = life
        self.color = color; self.size = size

    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt

    @property
    def alive(self):
        return self.life > 0

    @property
    def alpha(self):
        return max(0, int(255 * (self.life / self.max_life)))


class Light:
    def __init__(self, x, y, radius=5.0, color=(255,255,180), intensity=1.0):
        self.x, self.y = x, y
        self.radius = radius; self.color = color; self.intensity = intensity


def _draw_hud(screen, player_hp, weapons, weapon_idx, enemies,
              level_name, font, is_boss=False, current_level=0,
              pitch_offset=0, last_damage_time=0.0, moving=False):
    w, h = screen.get_size()
    hud_h = 90
    pygame.draw.rect(screen, (0,0,0), (0, h-hud_h, w, hud_h))
    pygame.draw.line(screen, (50,50,50), (0, h-hud_h), (w, h-hud_h))

    bar_w, bar_h = 180, 14
    bar_x, bar_y = 14, h - hud_h + 8
    pygame.draw.rect(screen, (80,0,0), (bar_x, bar_y, bar_w, bar_h))
    hp_w = int(bar_w * max(0, player_hp) / PLAYER_MAX_HP)
    hp_color = (220,50,50) if player_hp > 30 else (255,80,80)
    pygame.draw.rect(screen, hp_color, (bar_x, bar_y, hp_w, bar_h))
    pygame.draw.rect(screen, (180,180,180), (bar_x, bar_y, bar_w, bar_h), 1)
    screen.blit(font.render(f"HP  {player_hp}/{PLAYER_MAX_HP}", True, (220,220,220)),
                (bar_x + bar_w + 8, bar_y))

    if weapons:
        wp = weapons[weapon_idx]
        reload_str = "  [NACHLADEN…]" if wp.is_reloading else ""
        ammo_str = f"{wp.name}  {wp.ammo}/{wp.mag_size}  Reserve: {wp.reserve_ammo}{reload_str}"
        screen.blit(font.render(ammo_str, True, (220,220,80)), (bar_x, h - hud_h + 30))

    ALL_WEAPON_NAMES = ["Pistol", "Shotgun", "Rifle", "Plasma", "Rocket"]
    slot_x = w // 2 - (len(ALL_WEAPON_NAMES) * 62) // 2
    slot_y = h - hud_h + 8
    for i, wname in enumerate(ALL_WEAPON_NAMES):
        unlocked = i < len(weapons)
        active   = unlocked and i == weapon_idx
        slot_col   = (180,140,0) if active else ((60,80,60) if unlocked else (30,30,30))
        border_col = (255,200,0) if active else ((100,160,100) if unlocked else (60,60,60))
        pygame.draw.rect(screen, slot_col,   (slot_x + i*62, slot_y, 56, 28))
        pygame.draw.rect(screen, border_col, (slot_x + i*62, slot_y, 56, 28), 1)
        label = f"{i+1} {wname[:6]}" if unlocked else f"{i+1} ???"
        lbl_col = (255,230,80) if active else ((180,220,180) if unlocked else (70,70,70))
        screen.blit(font.render(label, True, lbl_col), (slot_x + i*62 + 4, slot_y + 7))

    current_weapon = weapons[weapon_idx].name if weapons else ""
    _draw_status_face(
        screen, w // 2, h - 28, 58, player_hp,
        hurt=(time.time() - last_damage_time < 0.45),
        moving=moving,
        weapon_name=current_weapon,
    )

    # Armor bar (Doom 64 style)
    if PLAYER_ARMOR > 0:
        bar_y2 = h - hud_h + 20
        pygame.draw.rect(screen, (180, 50, 50), (bar_x, bar_y2, bar_w, bar_h))
        armor_w = int(bar_w * min(PLAYER_ARMOR / 100.0, 1.0))
        armor_col = (80, 140, 255) if PLAYER_ARMOR > 50 else ((180, 160, 30) if PLAYER_ARMOR > 25 else (200, 100, 50))
        pygame.draw.rect(screen, armor_col, (bar_x, bar_y2, armor_w, bar_h))
        pygame.draw.rect(screen, (180, 180, 180), (bar_x, bar_y2, bar_w, bar_h), 1)
        screen.blit(font.render(f"ARM {PLAYER_ARMOR}", True, (180, 200, 255)),
                    (bar_x + bar_w + 8, bar_y2))

    if enemies:
        alive = sum(1 for e in enemies if getattr(e,'alive',True))
        screen.blit(font.render(f"Gegner: {alive}", True, (180,180,180)), (bar_x, h - hud_h + 50))

    screen.blit(font.render(level_name, True, (255,215,120)),
                (w - font.size(level_name)[0] - 14, h - hud_h + 8))

    if is_boss:
        boss_type = BOSS_ENEMY_TYPE.get(current_level, 'CyberDemon')
        boss_label = BOSS_LABEL.get(current_level, 'BOSS')
        boss_list = [e for e in enemies if getattr(e,'enemy_type','') == boss_type and e.alive]
        if boss_list:
            boss = boss_list[0]
            bbar_w = w - 40; bbar_h = 16
            bx, by = 20, 10
            pygame.draw.rect(screen, (60,0,0), (bx, by, bbar_w, bbar_h))
            bfill = int(bbar_w * max(0, boss.health) / boss.max_health)
            phase_colors = {1:(200,50,50), 2:(220,120,0), 3:(255,200,0)}
            bcol = phase_colors.get(getattr(boss,'phase',1), (200,50,50))
            pygame.draw.rect(screen, bcol, (bx, by, bfill, bbar_h))
            pygame.draw.rect(screen, (220,220,220), (bx, by, bbar_w, bbar_h), 1)
            btxt = font.render(boss_label, True, (255,255,255))
            screen.blit(btxt, (bx + bbar_w//2 - btxt.get_width()//2, by+1))

    cx = w // 2
    cy = max(32, min(h - hud_h - 32, int(h // 2 + pitch_offset)))
    pygame.draw.line(screen, (255,255,255), (cx-8, cy), (cx+8, cy), 1)
    pygame.draw.line(screen, (255,255,255), (cx, cy-8), (cx, cy+8), 1)


# ── Haupt-Spielschleife ────────────────────────────────────────────────────
def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Python Doom-Klon – 4 Welten")
    clock  = pygame.time.Clock()
    font   = pygame.font.SysFont(None, 20)

    # Texturen für jede Welt vorladen
    WORLD_TEXTURES = {}
    for wname in ('hell', 'space', 'ice', 'cyber'):
        WORLD_TEXTURES[wname] = textures.generate_textures(n_types=6, size=TEXTURE_SIZE, world=wname)

    tex_cache = {}
    WEAPONS   = [make_pistol(), make_shotgun(), make_rifle(), make_plasma(), mk_rocket()]
    UNLOCKED_COUNT = 1
    DOORS = {}

    STATE          = "MENU"
    MENU_WORLD     = 0    # welche Welt im Menü ausgewählt
    MENU_LEVEL     = 0    # welches Level innerhalb der Welt
    CURRENT_LEVEL  = 0
    CURRENT_WORLD_TEXTURES = WORLD_TEXTURES['hell']
    TEXTURES_ENABLED = True
    DEBUG_HITBOXES   = False
    CEILING_SURF   = None  # texturierte Decke pro Welt
    FLOOR_SURF     = None  # texturierte Decke pro Welt

    GRID    = [[int(c) for c in row] for row in LEVELS[0]['grid']]
    MAP_W   = len(GRID[0])
    MAP_H   = len(GRID)
    zbuffer = [float('inf')] * WIDTH

    ENEMIES     = []
    PICKUPS_OBJ = []
    ALL_SPRITES = []
    EDITOR      = Editor(GRID)
    LIGHTS      = [Light(3, 3, 6, (255,230,180), 1.0)]

    # Damage flash state (für Treffer-Feedback)
    DAMAGE_FLASH_RATE   = 0.5
    global PLAYER_ARMOR
    PLAYER_ARMOR        = 0
    DAMAGE_FLASH_VAL    = 0.0

    px, py          = 1.5, 1.5
    angle           = 0.0
    view_pitch      = 0.0
    knock_vx        = 0.0
    knock_vy        = 0.0
    move_speed      = 5.0
    rot_speed       = math.radians(90)
    player_hp       = PLAYER_MAX_HP
    player_last_dmg = 0.0
    game_msg        = ""
    weapon_idx      = 0
    glory_prompt_visible = False

    def _load_level(idx):
        nonlocal GRID, MAP_W, MAP_H, px, py, angle, view_pitch, zbuffer
        nonlocal ENEMIES, PICKUPS_OBJ, ALL_SPRITES, DOORS
        nonlocal player_hp, player_last_dmg, game_msg, weapon_idx
        nonlocal CURRENT_WORLD_TEXTURES, tex_cache
        nonlocal knock_vx, knock_vy
        nonlocal PARTICLE_SYSTEM
        nonlocal CEILING_SURF, FLOOR_SURF

        lv = LEVELS[idx]
        GRID  = [[int(c) for c in row] for row in lv['grid']]
        MAP_W = len(GRID[0]); MAP_H = len(GRID)
        px, py = lv['start']
        angle  = 0.0
        view_pitch = 0.0
        knock_vx = knock_vy = 0.0
        zbuffer = [float('inf')] * WIDTH
        DOORS   = {}
        player_hp = PLAYER_MAX_HP; player_last_dmg = 0.0; game_msg = ""
        EDITOR.grid = GRID

        # ── Gegner spawnen (davor fehlte der Aufruf! Enemy-Liste war immer leer) ──
        ENEMIES = spawn_enemies(idx, GRID)

        world_name = lv.get('world', 'hell')
        CURRENT_WORLD_TEXTURES = WORLD_TEXTURES[world_name]
        FLOOR_SURF, CEILING_SURF = textures.get_floor_ceiling_surfaces(world_name)  # texturierte Flächen pro Welt
        tex_cache = {}

        # Texturierte Decke & Boden pro Welt (einmal generiert, wiederverwendet)
        # Boden/Decke-Farben über lv_data['ceiling_color']/floor_color (solid fills)

        # Partikeleffekte für Atmosphäre + Enemy-Sprites erstellen
        PARTICLE_SYSTEM = particles.ParticleSystem(world_name, WIDTH, HEIGHT)
        for e in ENEMIES:
            etype = getattr(e, 'enemy_type', 'Imp')
            sz = 80 if etype in ('CyberDemon','SpaceBoss','FrostBoss','CyberBoss') else 64
            frms = sprites.make_3d_enemy_frames(size=sz, frame_count=8, enemy_type=etype)
            e.sprite = sprites.AnimatedSprite(e.x, e.y, frms, frame_duration=0.12)
            try:
                fw, fh = frms[0].get_size()
                e.radius = sprites.compute_world_radius_from_frame(fw, fh, WIDTH, HEIGHT, FOV) * 1.5
            except Exception:
                pass

        PICKUPS_OBJ = []
        for entry in lv.get('pickups', []):
            gx, gy, ptype, val = entry
            p = Pickup(gx + 0.5, gy + 0.5, ptype, val)
            p.create_sprite(); PICKUPS_OBJ.append(p)

        ALL_SPRITES = [p.sprite for p in PICKUPS_OBJ if p.sprite]

        for w in WEAPONS:
            w.reserve_ammo = w.max_reserve; w.ammo = w.mag_size; w.is_reloading = False

        if weapon_idx >= UNLOCKED_COUNT:
            weapon_idx = 0

        try: sounds.play_level_music(idx, world_name, idx in BOSS_LEVELS)
        except Exception: pass

    def _is_walkable(x, y):
        return 0 <= int(x) < MAP_W and 0 <= int(y) < MAP_H and GRID[int(y)][int(x)] == 0

    def _apply_player_move(dx, dy):
        nonlocal px, py
        npx, npy = px + dx, py + dy
        if _is_walkable(npx, py):
            px = npx
        if _is_walkable(px, npy):
            py = npy

    def _apply_rocket_jump(explosion):
        nonlocal knock_vx, knock_vy, player_hp, player_last_dmg, game_msg, STATE
        if not isinstance(explosion, dict) or explosion.get('type') != 'rocket_explosion':
            return
        ex, ey = explosion['x'], explosion['y']
        dx, dy = px - ex, py - ey
        dist = math.hypot(dx, dy)
        radius = explosion.get('radius', ROCKET_JUMP_RADIUS)
        if dist > radius:
            return
        if dist < 0.12:
            dx, dy = -math.cos(angle), -math.sin(angle)
            dist = 0.12
        falloff = 1.0 - (dist / radius)
        push = ROCKET_JUMP_FORCE * (0.35 + 0.65 * falloff)
        knock_vx += (dx / dist) * push
        knock_vy += (dy / dist) * push
        speed = math.hypot(knock_vx, knock_vy)
        if speed > ROCKET_JUMP_MAX_SPEED:
            scale = ROCKET_JUMP_MAX_SPEED / speed
            knock_vx *= scale
            knock_vy *= scale

        self_damage = int(ROCKET_JUMP_SELF_DAMAGE * falloff)
        if self_damage > 0:
            player_hp = max(0, player_hp - self_damage)
            player_last_dmg = time.time()
            DAMAGE_FLASH_VAL = 1.0
            try: sounds.play_player_hurt()
            except Exception: pass
            if player_hp <= 0:
                STATE = "GAME_OVER"
                game_msg = "Du hast dich mit der Rakete zerlegt!"

    def _fire():
        result = WEAPONS[weapon_idx].fire(px, py, angle, GRID, MAP_W, MAP_H, ENEMIES, MUZZLE_FLASHES)
        _apply_rocket_jump(result)

    PARTICLE_SYSTEM = particles.ParticleSystem('hell', WIDTH, HEIGHT)

    # Vignette-Cache

    running = True
    frame_count = 0
    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        now = time.time()
        frame_count += 1

        # ── MENÜ ──────────────────────────────────────────────────────────
        if STATE == "MENU":
            screen.fill((0, 0, 0))
            title_font = pygame.font.SysFont(None, 36)

            # Welt-Tabs oben
            tab_w = WIDTH // len(WORLDS)
            for wi, wdata in enumerate(WORLDS):
                tab_col = wdata['color'] if wi == MENU_WORLD else (40,40,40)
                tab_border = wdata['color'] if wi == MENU_WORLD else (70,70,70)
                pygame.draw.rect(screen, tab_col, (wi * tab_w, 0, tab_w - 2, 36))
                pygame.draw.rect(screen, tab_border, (wi * tab_w, 0, tab_w - 2, 36), 1)
                lbl = pygame.font.SysFont(None, 18).render(wdata['name'], True,
                    (255,255,255) if wi == MENU_WORLD else (120,120,120))
                screen.blit(lbl, (wi * tab_w + 6, 10))

            pygame.draw.line(screen, WORLDS[MENU_WORLD]['color'], (0, 38), (WIDTH, 38), 1)

            # Level-Liste der aktuellen Welt
            wdata = WORLDS[MENU_WORLD]
            for li, lv_idx in enumerate(wdata['levels']):
                lv = LEVELS[lv_idx]
                is_sel = li == MENU_LEVEL
                col = (255, 220, 0) if is_sel else (170, 170, 170)
                boss_tag = "  ☠ BOSS" if lv_idx in BOSS_LEVELS else ""
                txt = font.render(f"  {li+1:2d}.  {lv['name']}{boss_tag}", True, col)
                if is_sel:
                    pygame.draw.rect(screen, (30,30,30), (20, 55 + li * 28, WIDTH - 40, 24))
                    pygame.draw.rect(screen, wdata['color'], (20, 55 + li * 28, WIDTH - 40, 24), 1)
                screen.blit(txt, (30, 58 + li * 28))

            hint_font = pygame.font.SysFont(None, 18)
            screen.blit(hint_font.render("← → Welt wählen  ↑↓ Level wählen  ENTER Starten", True, (120,120,120)),
                        (30, HEIGHT - 30))
            pygame.display.flip()

            for event in pygame.event.get():
                if event.type == pygame.QUIT: running = False
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_DOWN:
                        MENU_LEVEL = (MENU_LEVEL + 1) % len(WORLDS[MENU_WORLD]['levels'])
                    elif event.key == pygame.K_UP:
                        MENU_LEVEL = (MENU_LEVEL - 1) % len(WORLDS[MENU_WORLD]['levels'])
                    elif event.key == pygame.K_RIGHT:
                        MENU_WORLD = (MENU_WORLD + 1) % len(WORLDS)
                        MENU_LEVEL = 0
                    elif event.key == pygame.K_LEFT:
                        MENU_WORLD = (MENU_WORLD - 1) % len(WORLDS)
                        MENU_LEVEL = 0
                    elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
                        CURRENT_LEVEL = WORLDS[MENU_WORLD]['levels'][MENU_LEVEL]
                        cs_key = LEVEL_START_CUTSCENES.get(CURRENT_LEVEL)
                        if cs_key:
                            try: sounds.stop_music()
                            except Exception: pass
                            show_cutscene(cs_key, screen, clock)
                        _load_level(CURRENT_LEVEL)
                        STATE = "GAME"
                    pygame.display.flip()
            continue

        # ── EDITOR ────────────────────────────────────────────────────────
        if STATE == "EDITOR":
            screen.fill((20, 20, 30))
            EDITOR.render(screen); pygame.display.flip()
            for event in pygame.event.get():
                EDITOR.handle_event(event)
                if event.type == pygame.QUIT: running = False
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    STATE = "GAME"
            continue

        # ── GAME OVER / SIEG ──────────────────────────────────────────────
        if STATE in ("GAME_OVER", "VICTORY"):
            try: sounds.stop_music()
            except Exception: pass
            if STATE == "VICTORY":
                WEAPON_NAMES = ["Pistol","Shotgun","Rifle","Plasma Rifle","Rocket Launcher"]
                if UNLOCKED_COUNT < len(WEAPONS):
                    new_name = WEAPON_NAMES[UNLOCKED_COUNT]
                    UNLOCKED_COUNT += 1
                    unlock_surf = pygame.font.SysFont(None, 48).render(
                        f"Neue Waffe:  {new_name}!", True, (255, 200, 50))
                    screen.blit(unlock_surf,
                                (screen.get_width()//2 - unlock_surf.get_width()//2,
                                 screen.get_height()//2 - unlock_surf.get_height()//2))
                    pygame.display.flip(); pygame.time.wait(2200)
                cs_key = LEVEL_VICTORY_CUTSCENES.get(CURRENT_LEVEL) or LEVEL_END_CUTSCENES.get(CURRENT_LEVEL)
                if cs_key:
                    show_cutscene(cs_key, screen, clock)
            else:
                show_cutscene("game_over", screen, clock)
            STATE = "MENU"
            # Nächstes Level in derselben Welt vorauswählen
            for wi, wdata in enumerate(WORLDS):
                if CURRENT_LEVEL in wdata['levels']:
                    MENU_WORLD = wi
                    ci = wdata['levels'].index(CURRENT_LEVEL)
                    MENU_LEVEL = min(ci + 1, len(wdata['levels']) - 1)
                    break
            continue

        # ── Doors ─────────────────────────────────────────────────────────
        for k in list(DOORS.keys()):
            DOORS[k] += dt
            if DOORS[k] >= 0.6:
                tx, ty = k
                if 0 <= ty < MAP_H and 0 <= tx < MAP_W: GRID[ty][tx] = 0
                del DOORS[k]

        for w in WEAPONS: w.update_reload()

        for e in ENEMIES:
            if e.alive and e.sprite: e.sprite.update(dt)
        for p in PICKUPS_OBJ:
            if not p.picked_up and p.sprite: p.sprite.update(dt)

        # ── Events ────────────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT: running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE: running = False
                elif event.key == pygame.K_e:
                    if pygame.key.get_mods() & pygame.KMOD_SHIFT:
                        STATE = "EDITOR"
                    else:
                        glory_target = None; best_dist = GLORY_KILL_DIST + 0.01
                        for _ge in ENEMIES:
                            if not _ge.alive or not _ge.staggered: continue
                            _gd = math.hypot(_ge.x - px, _ge.y - py)
                            if _gd < best_dist: best_dist = _gd; glory_target = _ge
                        if glory_target is not None:
                            glory_target.alive = False; glory_target.staggered = False
                            player_hp = min(PLAYER_MAX_HP, player_hp + GLORY_KILL_HEALTH_REWARD)
                            _start_glory_kill_anim()
                            try: sounds.play_enemy_hurt(is_boss=False)
                            except Exception: pass
                elif event.key == pygame.K_t: TEXTURES_ENABLED = not TEXTURES_ENABLED
                elif event.key == pygame.K_h: DEBUG_HITBOXES = not DEBUG_HITBOXES
                elif event.key == pygame.K_f:
                    tx = int(px + math.cos(angle)); ty = int(py + math.sin(angle))
                    if 0 <= ty < MAP_H and 0 <= tx < MAP_W and GRID[ty][tx] == 7:
                        DOORS[(tx, ty)] = 0.0
                elif event.key == pygame.K_r: WEAPONS[weapon_idx].start_reload()
                elif event.key == pygame.K_1: weapon_idx = 0
                elif event.key == pygame.K_2: weapon_idx = min(1, UNLOCKED_COUNT - 1)
                elif event.key == pygame.K_3: weapon_idx = min(2, UNLOCKED_COUNT - 1)
                elif event.key == pygame.K_4: weapon_idx = min(3, UNLOCKED_COUNT - 1)
                elif event.key == pygame.K_5: weapon_idx = min(4, UNLOCKED_COUNT - 1)
                elif event.key == pygame.K_q: weapon_idx = (weapon_idx + 1) % UNLOCKED_COUNT
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1: _fire()
            elif (getattr(pygame, "MOUSEWHEEL", None) is not None
                  and event.type == pygame.MOUSEWHEEL):
                view_pitch = max(-MAX_LOOK_OFFSET, min(MAX_LOOK_OFFSET,
                    view_pitch + event.y * LOOK_WHEEL_STEP))

        # ── Bewegung ──────────────────────────────────────────────────────
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:  angle -= rot_speed * dt
        if keys[pygame.K_RIGHT]: angle += rot_speed * dt
        if keys[pygame.K_UP]:
            view_pitch = min(MAX_LOOK_OFFSET, view_pitch + LOOK_SPEED * dt)
        if keys[pygame.K_DOWN]:
            view_pitch = max(-MAX_LOOK_OFFSET, view_pitch - LOOK_SPEED * dt)
        if keys[pygame.K_HOME] or keys[pygame.K_KP5]:
            if abs(view_pitch) <= LOOK_CENTER_SPEED * dt:
                view_pitch = 0.0
            else:
                view_pitch -= math.copysign(LOOK_CENTER_SPEED * dt, view_pitch)
        move_dx = move_dy = 0.0
        ca, sa = math.cos(angle), math.sin(angle)
        if keys[pygame.K_w]: move_dx += ca * move_speed * dt; move_dy += sa * move_speed * dt
        if keys[pygame.K_s]: move_dx -= ca * move_speed * dt; move_dy -= sa * move_speed * dt
        if keys[pygame.K_a]: move_dx -= sa * move_speed * dt; move_dy += ca * move_speed * dt
        if keys[pygame.K_d]: move_dx += sa * move_speed * dt; move_dy -= ca * move_speed * dt
        player_moving = abs(move_dx) > 0.001 or abs(move_dy) > 0.001 or abs(knock_vx) > 0.05 or abs(knock_vy) > 0.05
        _apply_player_move(move_dx, move_dy)

        if knock_vx or knock_vy:
            _apply_player_move(knock_vx * dt, knock_vy * dt)
            friction = max(0.0, 1.0 - ROCKET_JUMP_FRICTION * dt)
            knock_vx *= friction
            knock_vy *= friction
            if abs(knock_vx) < 0.03: knock_vx = 0.0
            if abs(knock_vy) < 0.03: knock_vy = 0.0

        # ── KI & Schaden ───────────────────────────────────────────────────

        # Track previous alive state for death detection        for e in ENEMIES:            e._was_alive = getattr(e, '_was_alive', True) or e.alive
        for e in ENEMIES:
            if not e.alive: continue
            e.update(px, py, dt, GRID, MAP_W, MAP_H)
            dist_ep = math.hypot(e.x - px, e.y - py)
            attack_dist = e.ranged_range if e.ranged else MELEE_DIST
            if dist_ep <= attack_dist:
                ray_ang = math.atan2(py - e.y, px - e.x)
                wdist, _, _, _, _ = rc.cast_ray(e.x, e.y, ray_ang, GRID, MAP_W, MAP_H,
                    ray_dir_x=math.cos(ray_ang), ray_dir_y=math.sin(ray_ang))
                if wdist != float('inf') and wdist < dist_ep - 0.1: continue
                if now - getattr(e, 'last_attack', -999.0) >= e.attack_cooldown:
                    # Armor absorbs damage first (Doom-style: 75% absorption)
                    armor_absorb = min(PLAYER_ARMOR, int(e.damage * 0.75))
                    PLAYER_ARMOR -= armor_absorb
                    remaining_damage = e.damage - armor_absorb
                    player_hp -= remaining_damage; player_last_dmg = now; e.last_attack = now
                    DAMAGE_FLASH_VAL = 1.0
                    try: sounds.play_player_hurt()
                    except Exception: pass
                    if player_hp <= 0:
                        player_hp = 0; STATE = "GAME_OVER"
                        game_msg = "Du wurdest getötet!"; break


        # Death explosion particles (Doom 64 style)        for e in ENEMIES:            if getattr(e, '_was_alive', True) and not e.alive:                e._was_alive = True                etype = getattr(e, 'enemy_type', 'Imp')                n_sparks = 14 if etype in ("CyberDemon","SpaceBoss","FrostBoss","CyberBoss") else 9                for _ in range(n_sparks):                    a2 = random.uniform(0, 6.283)                    spd = random.uniform(1.5, 4.5)                    c_r = random.randint(200, 255); c_g = random.randint(40, 150); c_b = random.randint(0, 40)                    EXPLOSION_PARTICLES.append(Particle(e.x, e.y, math.cos(a2)*spd,                        math.sin(a2)*spd, random.uniform(0.5, 1.0), (c_r, c_g, c_b), random.randint(3,7)))        # ── Pickups ────────────────────────────────────────────────────────
        for p in PICKUPS_OBJ:
            if p.picked_up: continue
            if math.hypot(p.x - px, p.y - py) < 0.7:
                p.picked_up = True
                if p.sprite: p.sprite.frames = []
                if p.pickup_type == 'health': player_hp = min(PLAYER_MAX_HP, player_hp + p.value)
                elif p.pickup_type == 'armor': PLAYER_ARMOR = min(100, PLAYER_ARMOR + p.value)
                elif p.pickup_type == 'ammo':
                    for w in WEAPONS: w.add_reserve_ammo(p.value)
                elif p.pickup_type == 'weapon':
                    idx2 = p.weapon_index
                    if idx2 is not None and 0 <= idx2 < len(WEAPONS):
                        WEAPONS[idx2].reserve_ammo = WEAPONS[idx2].max_reserve
                try: sounds.play_pickup()
                except Exception: pass

        glory_prompt_visible = any(
            e.alive and e.staggered and math.hypot(e.x - px, e.y - py) <= GLORY_KILL_DIST
            for e in ENEMIES)

        blink_on = (int(time.time() * STAGGER_BLINK_SPEED) % 2) == 0
        for _se in ENEMIES:
            if _se.alive and _se.staggered and _se.sprite:
                _se.sprite.alpha_override = 90 if blink_on else 255
            elif _se.sprite and hasattr(_se.sprite, 'alpha_override'):
                _se.sprite.alpha_override = None

        # ── Sieg ───────────────────────────────────────────────────────────

        # Update explosion particles        for ep in EXPLOSION_PARTICLES[:]:            ep.update(dt)            if not ep.alive:                EXPLOSION_PARTICLES.remove(ep)
        if STATE == "GAME" and ENEMIES and all(not e.alive for e in ENEMIES):
            STATE = "VICTORY"
            game_msg = f"Level geschafft!"

        # ── Raycasting ────────────────────────────────────────────────────

        # Damage flash decay
        if DAMAGE_FLASH_VAL > 0:
            DAMAGE_FLASH_VAL -= dt * DAMAGE_FLASH_RATE
            if DAMAGE_FLASH_VAL < 0:
                DAMAGE_FLASH_VAL = 0.0



        # ── Boden & Decke (farbige Flächen) ─────────────────────
        lv_data = LEVELS[CURRENT_LEVEL]
        view_center_y = int(HEIGHT // 2 + view_pitch)
        horizon_y = max(0, min(HEIGHT, view_center_y))

        # ── Texturierte Decke & Boden pro Welt (prozedural generiert) ──
        if CEILING_SURF is not None and FLOOR_SURF is not None:
            # Decke: obere Hälfte der Surface (Horizont = unterer Rand der Decke)
            screen.blit(pygame.transform.scale(CEILING_SURF, (WIDTH, horizon_y)), (0, 0))
        else:
            # Fallback: SOLIDE Farbe falls keine Texturen geladen
            ceiling_col = lv_data.get('ceiling_color', (80, 80, 110))
            screen.fill(ceiling_col, rect=pygame.Rect(0, 0, WIDTH, horizon_y))

        if CEILING_SURF is not None and FLOOR_SURF is not None:
            # Boden: untere Hälfte der Surface (Horizont = oberer Rand des Bodens)
            floor_h = HEIGHT - horizon_y
            screen.blit(pygame.transform.scale(FLOOR_SURF, (WIDTH, floor_h)), (0, horizon_y))
        else:
            # Fallback: SOLIDE Farbe falls keine Texturen geladen
            floor_col = lv_data.get('floor_color', (50, 50, 60))
            screen.fill(floor_col, rect=pygame.Rect(0, horizon_y, WIDTH, floor_h))

        zbuffer = [float('inf')] * WIDTH
        for x in range(WIDTH):

            ray_angle = angle - FOV/2.0 + (x / WIDTH) * FOV
            rdx = math.cos(ray_angle); rdy = math.sin(ray_angle)
            dist, side, wall_type, hit_x, hit_y = rc.cast_ray(
                px, py, ray_angle, GRID, MAP_W, MAP_H, ray_dir_x=rdx, ray_dir_y=rdy)
            if dist == float('inf') or dist <= 0 or dist > MAX_RENDER_DIST: continue
            zbuffer[x] = dist
            line_h = max(1, int(HEIGHT / dist))
            y1 = view_center_y - line_h // 2
            y2 = y1 + line_h
            draw_y1 = max(0, y1)
            draw_y2 = min(HEIGHT - 1, y2)
            if draw_y1 > draw_y2:
                continue

            # ── Distanz-Fog pro Spalte ────────────────────────────────
            fog_cfg = FOG_CONFIG.get('hell', FOG_CONFIG['hell'])  # world_name out of scope — use default 'hell'
            fog_intensity = 0.0
            if dist > fog_cfg['near']:
                fog_range = fog_cfg['far'] - fog_cfg['near']
                fog_intensity = min(fog_cfg['intensity'],
                                   (dist - fog_cfg['near']) / fog_range * fog_cfg['intensity'])
            fog_color = fog_cfg['color']

            # ── Beleuchtung pro Spalte ────────────────────────────────
            brightness = max(0.12, min(1.0, 1.0 / (dist * 0.65)))   # Original Helligkeitsformula
            if side == 1:
                brightness *= 0.72

            orient = 0 if side == 0 else 1
            tex = textures.get_texture(CURRENT_WORLD_TEXTURES, max(0, wall_type), orient) if TEXTURES_ENABLED else None

            if tex is None:
                base = (200, 140, 100)  # Wärmere Basis für besseres Licht
                col = (_clamp(int(base[0] * brightness)), _clamp(int(base[1] * brightness)), _clamp(int(base[2] * brightness)))
                pygame.draw.line(screen, col, (x, draw_y1), (x, draw_y2))
            else:
                # Performance: Texture strip als Surface extrahieren und blitten
                # statt pixel-weitem set_at
                key = (max(0, wall_type), orient)
                if key not in tex_cache: tex_cache[key] = tex.get_size()
                tex_w, tex_h = tex_cache[key]
                wall_x = (py + dist*rdy) if side == 0 else (px + dist*rdx)
                wall_x -= math.floor(wall_x)
                tex_x = max(0, min(tex_w-1, int(wall_x * tex_w)))

                # Extrahiere den Texture-Streifen und wende brightness an
                strip_h = draw_y2 - draw_y1
                if strip_h <= 0:
                    continue

                if np is not None:
                    # Numpy-basiert + PixelArray für batchierten Texel-Abruf (ein C-Call statt hundreds!)
                    src_ys = [max(0, min(tex_h-1, int(((ty + draw_y1 - y1) / line_h) * tex_h))) for ty in range(strip_h)]
                    # PixelArray: entire column extracted in ONE C-call (fast!)
                    pxarr = pygame.PixelArray(tex)
                    col_pixels = [pxarr[tex_x][sy] for sy in src_ys]
                    del pxarr  # Release lock on texture surface
                    # Decolorize und brightness
                    r_arr = np.array([((col_pixels[ty] >> 16) & 0xFF) * brightness for ty in range(strip_h)], dtype=np.float32)
                    g_arr = np.array([((col_pixels[ty] >> 8) & 0xFF) * brightness for ty in range(strip_h)], dtype=np.float32)
                    b_arr = np.array([(col_pixels[ty] & 0xFF) * brightness for ty in range(strip_h)], dtype=np.float32)
                    col_data = np.stack([r_arr, g_arr, b_arr], axis=0)

                    if fog_intensity > 0.0:
                        fc = np.array(fog_color, dtype=np.float32)[:, np.newaxis]  # Shape (3,1) für Broadcasting
                        inv = max(0.05, 1.0 - fog_intensity)           # nie komplett 0 — Texturen sollen leicht durchscheinen
                        col_data = (col_data * inv + fc * fog_intensity).astype(np.uint8)

                    # RGB → BGR für pygame
                    # make_surface: (W, H, C) → Surface(W×H). Für width=1: bgr.shape=(1, strip_h, 3)
                    bgr = np.empty((1, strip_h, 3), dtype=np.uint8)   # W=1, H=strip_h
                    bgr[0, :, 0] = col_data[2].astype(np.uint8)        # B-Kanal (R für pygame)
                    bgr[0, :, 1] = col_data[1].astype(np.uint8)        # G-Kanal
                    bgr[0, :, 2] = col_data[0].astype(np.uint8)        # R-Kanal (B für pygame)
                    strip_surf = pygame.surfarray.make_surface(bgr)
                else:
                    # Fallback ohne numpy: pixelweise set_at (langsamer aber korrekt)
                    strip_surf = pygame.Surface((1, strip_h))
                    for ty in range(strip_h):
                        sy = max(0, min(tex_h-1, int(((ty + draw_y1 - y1) / line_h) * tex_h)))
                        tc = tex.get_at((tex_x, sy))
                        r = int(tc[0] * brightness); g = int(tc[1] * brightness); b = int(tc[2] * brightness)
                        inv = max(0.05, 1.0 - fog_intensity)              # nie komplett 0 — Texturen durchscheinen lassen
                        if fog_intensity > 0.0:
                            r = int(r*inv + fog_color[0]*fog_intensity)
                            g = int(g*inv + fog_color[1]*fog_intensity)
                            b = int(b*inv + fog_color[2]*fog_intensity)
                        strip_surf.set_at((0, ty), (r, g, b))
                screen.blit(strip_surf, (x, draw_y1))


        # Damage flash overlay (wie Original)
        if DAMAGE_FLASH_VAL > 0.0:
            flash = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            fa = int(128 * DAMAGE_FLASH_VAL)
            flash.fill((255, 0, 0, fa))
            screen.blit(flash, (0, 0))


        # Optimierter Pickup-Glow – pygame.draw.circle ist C-optimiert → effizient genug
        for p in PICKUPS_OBJ:
            if p.picked_up or not p.sprite: continue
            dx_g = p.x - px; dy_g = p.y - py
            dist_g = math.hypot(dx_g, dy_g)
            if dist_g > 20 or dist_g <= 0.3: continue
            ang_g = math.atan2(dy_g, dx_g) - angle
            while ang_g >  math.pi: ang_g -= 2*math.pi
            while ang_g < -math.pi: ang_g += 2*math.pi
            if abs(ang_g) > FOV/2 + 0.2: continue
            sx_g = int(WIDTH/2 + math.tan(ang_g) * WIDTH/(2*math.tan(FOV/2)))
            sy_g = int(HEIGHT//2 + view_pitch)
            sz_g = max(4, int(18/dist_g))
            zb_idx = max(0, min(WIDTH-1, sx_g))
            if zbuffer[zb_idx] < dist_g: continue
            base_col, pulse_col = _get_pickup_glow(p.pickup_type)
            t_glow = time.time() * 3 + p.x * 7
            f = 0.5 + 0.5 * math.sin(t_glow)
            r_a = int(base_col[0] + (pulse_col[0]-base_col[0]) * f)
            g_a = int(base_col[1] + (pulse_col[1]-base_col[1]) * f)
            b_a = int(base_col[2] + (pulse_col[2]-base_col[2]) * f)
            a_a = int(base_col[3] + (pulse_col[3]-base_col[3]) * f)
            glow_surf = pygame.Surface((sz_g*2, sz_g*2), pygame.SRCALPHA)
            pygame.draw.circle(glow_surf, (r_a, g_a, b_a, a_a), (sz_g, sz_g), sz_g)
            screen.blit(glow_surf, (sx_g-sz_g, sy_g-sz_g))
        all_spr = [p.sprite for p in PICKUPS_OBJ if not p.picked_up and p.sprite]
        for e in ENEMIES:
            if e.alive and e.sprite: all_spr.append(e.sprite)
        sprites.draw_sprites(screen, px, py, angle, FOV, zbuffer, all_spr, view_pitch)

        # ── Partikeleffekte pro Welt ────────────────────────────────
        PARTICLE_SYSTEM.emit(dt)
        PARTICLE_SYSTEM.update(dt)
        PARTICLE_SYSTEM.render(screen)
        if DEBUG_HITBOXES:
            proj = WIDTH / (2 * math.tan(FOV/2.0))
            for e in ENEMIES:
                if not e.alive: continue
                dx = e.x - px; dy = e.y - py; d = math.hypot(dx, dy)
                if d <= 0: continue
                ang = math.atan2(dy, dx) - angle
                while ang >  math.pi: ang -= 2*math.pi
                while ang < -math.pi: ang += 2*math.pi
                if abs(ang) > FOV/2: continue
                sx = int(WIDTH/2 + math.tan(ang)*proj)
                sr = max(1, int(e.radius/d*proj))
                pygame.draw.circle(screen, (255,0,0), (sx, view_center_y), sr, 2)

        _draw_hud(screen, player_hp, WEAPONS[:UNLOCKED_COUNT], weapon_idx, ENEMIES,
                  lv_data['name'], font,
                  is_boss=(CURRENT_LEVEL in BOSS_LEVELS),
                  current_level=CURRENT_LEVEL,
                  pitch_offset=view_pitch,
                  last_damage_time=player_last_dmg,
                  moving=player_moving)

        _render_muzzle_flashes(screen, view_pitch)
        _render_glory_kill_overlay(screen)
        _render_glory_kill_prompt(screen, font, glory_prompt_visible)

        if STATE in ("GAME_OVER","VICTORY"):
            big = pygame.font.SysFont(None, 40)
            col = (255,50,50) if STATE=="GAME_OVER" else (50,255,80)
            screen.blit(big.render(game_msg, True, col), (40, HEIGHT//2-50))
            screen.blit(font.render("ENTER = Menü", True, (220,220,220)), (40,HEIGHT//2))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()

