"""
sprites.py  –  Sprite-Rendering und feindliche Sprite-Generierung.
Jeder Gegnertyp hat eine eigene Zeichen-Funktion.
"""
import math
import pygame


class AnimatedSprite:
    def __init__(self, x, y, frames, frame_duration=0.15, loop=True, orientation_frames=False):
        self.x = x
        self.y = y
        self.frames = frames
        self.frame_duration = frame_duration
        self.loop = loop
        self.orientation_frames = orientation_frames
        self.current = 0
        self.acc = 0.0

    def update(self, dt):
        if not self.frames or self.orientation_frames:
            return
        self.acc += dt
        while self.acc >= self.frame_duration:
            self.acc -= self.frame_duration
            self.current += 1
            if self.current >= len(self.frames):
                self.current = 0 if self.loop else len(self.frames) - 1

    def get_frame(self, view_angle=None):
        if not self.frames:
            return None
        if self.orientation_frames and view_angle is not None:
            count = len(self.frames)
            index = int(((view_angle % (2 * math.pi)) / (2 * math.pi)) * count)
            return self.frames[index % count]
        return self.frames[self.current]


def _clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))

def _c(r, g, b):
    return (_clamp(r), _clamp(g), _clamp(b))


# ── Sprite-Zeichner ────────────────────────────────────────────────────────

def _draw_imp(surf, s, t, bob):
    """Imp: braunrot, Hörner, Orange-Augen."""
    bc = (160, 60, 30)
    dk = (110, 40, 20)
    pygame.draw.ellipse(surf, bc,  (s//4, s//3+bob, s//2, s//2))
    pygame.draw.ellipse(surf, (190,90,50), (s//3, s//3+4+bob, s//3, s//4))
    hx, hy = s//2, s//4+bob
    hr = s//6
    pygame.draw.circle(surf, bc, (hx, hy), hr)
    for sign in (-1, 1):
        pygame.draw.polygon(surf, (80,30,10), [
            (hx+sign*(hr-2), hy-hr+2),
            (hx+sign*(hr+4), hy-hr-10),
            (hx+sign*(hr-6), hy-hr-2),
        ])
    for ex in (hx-4, hx+4):
        pygame.draw.circle(surf, (255,140,0), (ex, hy-1), 3)
        pygame.draw.circle(surf, (255,220,50),(ex, hy-1), 1)
    sw = int(math.sin(t*math.pi*2)*5)
    pygame.draw.line(surf, dk, (s//4, s//3+4+bob), (s//4-6, s//2+sw+bob), 3)
    pygame.draw.line(surf, dk, (s*3//4, s//3+4+bob), (s*3//4+6, s//2-sw+bob), 3)
    lw = int(math.sin(t*math.pi*2)*6)
    pygame.draw.line(surf, dk, (s//3+2, s*5//8+bob), (s//3-2, s*7//8+lw), 4)
    pygame.draw.line(surf, dk, (s*2//3-2, s*5//8+bob), (s*2//3+2, s*7//8-lw), 4)

def _draw_demon(surf, s, t, bob):
    """Demon/Pinky: breiter rosafarbener Vierfüßer."""
    bc = (210,100,120); dk = (160,60,80)
    pygame.draw.ellipse(surf, bc,  (s//8, s//3+bob, s*3//4, s*5//8))
    pygame.draw.ellipse(surf, (230,140,150),(s//4, s//3+8+bob, s//2, s//4))
    pygame.draw.ellipse(surf, bc,  (s//5, s//5+bob, s*3//5, s//3))
    for ex in (s//3, s*2//3):
        pygame.draw.circle(surf, (255,40,40), (ex, s//4+bob), 4)
        pygame.draw.circle(surf, (255,180,180),(ex, s//4+bob), 2)
    for ox, sx in ((-8, s//3), (8, s*2//3)):
        pygame.draw.polygon(surf, (240,220,180), [
            (sx-4+ox, s//3+2+bob),(sx-8+ox, s//3+12+bob),(sx+2+ox, s//3+2+bob)])
    lw = int(math.sin(t*math.pi*2)*5)
    pygame.draw.rect(surf, dk, (s//4, s*7//10+bob, s//7, s//5+lw))
    pygame.draw.rect(surf, dk, (s*9//16, s*7//10+bob, s//7, s//5-lw))

def _draw_baron(surf, s, t, bob):
    """Baron of Hell: grün-braun, muskulös, Ziegenläufe."""
    bc = (80,130,60); dk = (50,90,40); sk = (180,130,80)
    pygame.draw.ellipse(surf, bc,  (s//4, s//5+bob, s//2, s*2//5))
    pygame.draw.ellipse(surf, (100,160,75),(s//3, s//5+5+bob, s//3, s//5))
    hx, hy = s//2, s//7+bob
    pygame.draw.circle(surf, sk, (hx, hy), s//7)
    for sign in (-1, 1):
        pygame.draw.polygon(surf, dk, [
            (hx+sign*s//7, hy-s//14),(hx+sign*s//4, hy-s//4),(hx+sign*s//10, hy)])
    pygame.draw.circle(surf, (50,255,80), (hx-5, hy), 3)
    pygame.draw.circle(surf, (50,255,80), (hx+5, hy), 3)
    sw = int(math.sin(t*math.pi*2)*6)
    pygame.draw.line(surf, dk, (s//4, s//4+bob), (s//8, s//2+sw+bob), 5)
    pygame.draw.line(surf, dk, (s*3//4, s//4+bob), (s*7//8, s//2-sw+bob), 5)
    lw = int(math.sin(t*math.pi*2)*7)
    pygame.draw.line(surf, dk, (s//3, s*3//5+bob), (s//4, s*4//5+lw), 5)
    pygame.draw.line(surf, dk, (s*2//3, s*3//5+bob), (s*3//4, s*4//5-lw), 5)
    pygame.draw.ellipse(surf, (30,20,10), (s//4-6, s*4//5+lw, 12, 6))
    pygame.draw.ellipse(surf, (30,20,10), (s*3//4-6, s*4//5-lw, 12, 6))

def _draw_cacodemon(surf, s, t, bob):
    """Cacodemon: schwebende rote Kugel mit Auge und Stacheln."""
    hx = s//2; hy = s//2 + bob
    r = int(s * 0.38)
    # Körper
    pygame.draw.circle(surf, (200, 40, 40), (hx, hy), r)
    pygame.draw.circle(surf, (240, 80, 60), (hx-r//4, hy-r//4), r//3)
    # Zentrales Auge
    pygame.draw.circle(surf, (255,255,220),(hx, hy-r//5), r//4)
    pygame.draw.circle(surf, (0, 0, 0),    (hx, hy-r//5), r//8)
    # Stacheln
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg + t*360)
        sx = int(hx + math.cos(rad)*(r+2))
        sy = int(hy + math.sin(rad)*(r+2))
        ex2 = int(hx + math.cos(rad)*(r+8))
        ey2 = int(hy + math.sin(rad)*(r+8))
        pygame.draw.line(surf, (160,30,30), (sx, sy), (ex2, ey2), 2)
    # Zähne
    for i in range(4):
        tx = hx - 12 + i*8
        ty = hy + r//3
        pygame.draw.polygon(surf, (240,230,180),
            [(tx, ty), (tx+4, ty+8), (tx+8, ty)])

def _draw_revenant(surf, s, t, bob):
    """Revenant: Skelett mit Raketenwerfer-Schultern."""
    bc = (210,200,180); dk = (140,130,110)
    # Torso
    pygame.draw.rect(surf, bc, (s//3, s//3+bob, s//3, s//3))
    # Rippen
    for rib in range(3):
        ry = s//3 + 4 + rib*6 + bob
        pygame.draw.line(surf, dk, (s//3, ry), (s*2//3, ry), 1)
    # Schädel
    hx, hy = s//2, s//5+bob
    pygame.draw.circle(surf, bc, (hx, hy), s//7)
    pygame.draw.circle(surf, (20,20,20), (hx-4, hy-1), 3)
    pygame.draw.circle(surf, (20,20,20), (hx+4, hy-1), 3)
    pygame.draw.rect(surf, dk, (hx-6, hy+4, 12, 3))
    # Raketenwerfer Schultern
    sw = int(math.sin(t*math.pi*2)*4)
    pygame.draw.rect(surf, (80,80,90), (s//8, s//3-4+sw+bob, s//5, s//8))
    pygame.draw.rect(surf, (80,80,90), (s*11//16, s//3-4-sw+bob, s//5, s//8))
    # Beine
    lw = int(math.sin(t*math.pi*2)*6)
    pygame.draw.line(surf, dk, (s//3+4, s*2//3+bob), (s//3, s*7//8+lw), 3)
    pygame.draw.line(surf, dk, (s*2//3-4, s*2//3+bob), (s*2//3, s*7//8-lw), 3)

def _draw_mancubus(surf, s, t, bob):
    """Mancubus: massiv, fett, Flammenwerfer-Arme."""
    bc = (180,120,80); dk = (120,70,40)
    # Breiter Körper
    pygame.draw.ellipse(surf, bc, (s//8, s//4+bob, s*3//4, s*5//8))
    pygame.draw.ellipse(surf, (210,150,100),(s//4, s//4+10+bob, s//2, s//3))
    # Kleiner Kopf
    hx, hy = s//2, s//7+bob
    pygame.draw.circle(surf, bc, (hx, hy), s//9)
    pygame.draw.circle(surf, (255,80,0), (hx-3, hy), 3)
    pygame.draw.circle(surf, (255,80,0), (hx+3, hy), 3)
    # Flammenwerfer-Arme
    sw = int(math.sin(t*math.pi*2)*5)
    for sign in (-1, 1):
        ax = s//2 + sign*(s//4)
        ay = s//3 + sw*sign + bob
        pygame.draw.rect(surf, (60,60,70), (ax-6, ay, 14, 7))
        # Flamme
        flame_size = int(4 + 3*abs(math.sin(t*math.pi*4)))
        pygame.draw.circle(surf, (255,150,0), (ax+sign*8, ay+3), flame_size)
        pygame.draw.circle(surf, (255,255,50),(ax+sign*8, ay+3), flame_size//2)
    # Beine
    lw = int(math.sin(t*math.pi*2)*4)
    pygame.draw.rect(surf, dk, (s//3, s*3//4+bob, s//6, s//6+lw))
    pygame.draw.rect(surf, dk, (s*5//9, s*3//4+bob, s//6, s//6-lw))

def _draw_archvile(surf, s, t, bob):
    """Arch-Vile: feuerfarbene hohe Gestalt, Flammenaura."""
    bc = (220,160,50); dk = (160,100,30)
    # Körper schmal und hoch
    pygame.draw.rect(surf, bc, (s*5//16, s//5+bob, s*3//8, s*5//8))
    # Feuer-Aura
    aura_r = int(6 + 3*math.sin(t*math.pi*6))
    for aur in range(0, 360, 30):
        ax = int(s//2 + math.cos(math.radians(aur + t*180))*(s//3))
        ay = int(s//2 + math.sin(math.radians(aur + t*180))*(s//4) + bob)
        pygame.draw.circle(surf, (255,100,0), (ax, ay), aura_r, 1)
    # Kopf
    hx, hy = s//2, s//7+bob
    pygame.draw.circle(surf, bc, (hx, hy), s//8)
    pygame.draw.circle(surf, (255,50,0),(hx-4, hy), 3)
    pygame.draw.circle(surf, (255,50,0),(hx+4, hy), 3)
    # Arme ausgestreckt
    sw = int(math.sin(t*math.pi*2)*8)
    pygame.draw.line(surf, dk, (s*5//16, s//3+bob), (s//8, s//2+sw+bob), 3)
    pygame.draw.line(surf, dk, (s*11//16, s//3+bob), (s*7//8, s//2-sw+bob), 3)
    pygame.draw.circle(surf, (255,200,0),(s//8, s//2+sw+bob), 4)
    pygame.draw.circle(surf, (255,200,0),(s*7//8, s//2-sw+bob), 4)
    # Beine
    lw = int(math.sin(t*math.pi*2)*5)
    pygame.draw.line(surf, dk, (s*5//16+4, s*4//5+bob), (s//4, s*15//16+lw), 3)
    pygame.draw.line(surf, dk, (s*11//16-4, s*4//5+bob), (s*3//4, s*15//16-lw), 3)

def _draw_cyberdemon(surf, s, t, bob):
    """CyberDemon Boss: riesig, metallisch, Raketenarm, Hörner."""
    # Mechanische Beine
    lw = int(math.sin(t*math.pi*2)*8)
    pygame.draw.rect(surf, (60,60,70),  (s//4,  s*2//3+bob, s//5, s//3+lw))
    pygame.draw.rect(surf, (60,60,70),  (s*8//16, s*2//3+bob, s//5, s//3-lw))
    pygame.draw.rect(surf, (40,40,50),  (s//4-4, s*11//12+bob+lw, s//5+8, s//12))
    pygame.draw.rect(surf, (40,40,50),  (s//2-4, s*11//12+bob-lw, s//5+8, s//12))
    # Massiver Torso
    pygame.draw.rect(surf, (90,90,100), (s//5, s//4+bob, s*3//5, s//2))
    # Metallische Highlights
    pygame.draw.rect(surf, (140,140,160),(s//5+2, s//4+2+bob, s*3//5-4, s//8))
    # Raketenwerfer-Arm (rechts)
    pygame.draw.rect(surf, (50,50,60),  (s*4//5, s//3+bob, s//6, s//5))
    pygame.draw.circle(surf, (30,30,40), (s*4//5+s//12, s//3+s//10+bob), s//12)
    # Normaler Arm (links)
    sw = int(math.sin(t*math.pi*2)*6)
    pygame.draw.line(surf, (70,70,80), (s//5, s//3+bob), (s//10, s//2+sw+bob), 6)
    pygame.draw.circle(surf, (60,60,70),(s//10, s//2+sw+bob), 5)
    # Kopf mit Hörner
    hx, hy = s//2, s//8+bob
    pygame.draw.circle(surf, (100,80,70),(hx, hy), s//6)
    # Hörner
    pygame.draw.polygon(surf, (50,40,35), [
        (hx-s//6, hy-s//12), (hx-s//4, hy-s//4), (hx-s//10, hy)])
    pygame.draw.polygon(surf, (50,40,35), [
        (hx+s//6, hy-s//12), (hx+s//4, hy-s//4), (hx+s//10, hy)])
    # Leuchtende Augen
    eye_pulse = int(200 + 55 * math.sin(t * math.pi * 4))
    pygame.draw.circle(surf, (eye_pulse, 50, 0), (hx-6, hy), 4)
    pygame.draw.circle(surf, (eye_pulse, 50, 0), (hx+6, hy), 4)
    pygame.draw.circle(surf, (255,200,100),(hx-6, hy), 2)
    pygame.draw.circle(surf, (255,200,100),(hx+6, hy), 2)
    # Gesundheitsanzeige-Balken (rudimentär über dem Sprite)
    pygame.draw.rect(surf, (180,0,0), (s//6, 2, s*2//3, 5))
    pygame.draw.rect(surf, (0,200,0), (s//6, 2, int(s*2//3*0.8), 5))  # Platzhalter – 80%


# ── Frame-Generator ────────────────────────────────────────────────────────
_DRAW_FNS = {
    "Imp":       _draw_imp,
    "Demon":     _draw_demon,
    "Pinky":     _draw_demon,
    "Baron":     _draw_baron,
    "Cacodemon": _draw_cacodemon,
    "Revenant":  _draw_revenant,
    "Mancubus":  _draw_mancubus,
    "ArchVile":  _draw_archvile,
    "CyberDemon":_draw_cyberdemon,
}

def _draw_FNS_get(enemy_type):
    fn = _DRAW_FNS.get(enemy_type)
    if fn is not None:
        return fn
    def fallback(surf, s, t, bob):
        pygame.draw.circle(surf, (180,50,50),(s//2, s//2+bob), s//3)
    return fallback

def make_3d_enemy_frames(color=(220,30,30), size=64, frame_count=8, enemy_type="Imp"):
    draw_fn = _draw_FNS_get(enemy_type)
    frames = []
    for frame in range(frame_count):
        t = frame / frame_count
        bob = int(math.sin(t * math.pi * 2) * 2)
        h = size + 16 if enemy_type == "CyberDemon" else size
        surf = pygame.Surface((size, h), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        draw_fn(surf, size, t, bob)
        frames.append(surf)
    return frames


def compute_world_radius_from_frame(frame_w, frame_h, screen_w, screen_h, fov):
    proj_plane = screen_w / (2 * math.tan(fov / 2.0))
    world_width = (screen_h * (frame_w / frame_h)) / proj_plane
    return world_width * 0.5


# ── Pickup-Sprites ─────────────────────────────────────────────────────────
def make_pickup_sprite(pickup_type='ammo', size=20):
    """Detaillierte Pickup-Texturen im Doom-Stil."""
    surf = pygame.Surface((size, size), pygame.SRCALPHA)
    surf.fill((0, 0, 0, 0))
    s = size

    if pickup_type == 'health':
        # ── Medkit ────────────────────────────────────────────────────────
        # Weisser Kasten mit rotem Kreuz, Metallic-Rand, Glanzlicht
        box_color  = (220, 220, 220)
        rim_color  = (140, 140, 140)
        cross_col  = (210,  30,  30)
        shine_col  = (255, 255, 255, 160)
        shadow_col = ( 80,  80,  80)

        # Schatten (leicht versetzt)
        pygame.draw.rect(surf, (*shadow_col, 80), (2, 2, s-2, s-2), border_radius=3)
        # Grundfläche
        pygame.draw.rect(surf, box_color, (0, 0, s-2, s-2), border_radius=3)
        # Rand / Rahmen
        pygame.draw.rect(surf, rim_color, (0, 0, s-2, s-2), 2, border_radius=3)
        # Rotes Kreuz (dick, zentriert)
        cx, cy = (s-2)//2, (s-2)//2
        arm = max(2, s//5)
        thick = max(2, s//4)
        pygame.draw.rect(surf, cross_col, (cx - thick//2, 2 + arm, thick, s - 4 - arm*2))
        pygame.draw.rect(surf, cross_col, (2 + arm, cy - thick//2, s - 4 - arm*2, thick))
        # Glanzlicht oben-links
        shine = pygame.Surface((s//3, s//4), pygame.SRCALPHA)
        shine.fill(shine_col)
        surf.blit(shine, (2, 2))

    elif pickup_type == 'ammo':
        # ── Munitionskiste ────────────────────────────────────────────────
        # Olivgrüne Holzkiste mit Beschriftung, Nieten und Bullet-Silhouette
        wood_dark  = ( 80,  60,  20)
        wood_mid   = (110,  85,  30)
        wood_light = (145, 115,  45)
        rim_col    = ( 55,  40,  10)
        bullet_col = (180, 160,  60)
        shine_col  = (200, 180,  80, 100)

        # Grundfläche (Kiste)
        pygame.draw.rect(surf, wood_mid, (0, 0, s, s))
        # Holzmaserung (3 horizontale Linien)
        for yi in [s//5, s//2, s*4//5]:
            pygame.draw.line(surf, wood_dark, (1, yi), (s-2, yi), 1)
        # Rand
        pygame.draw.rect(surf, rim_col, (0, 0, s, s), 2)
        # Nieten (4 Ecken)
        niv = max(2, s//8)
        for nx, ny in [(niv, niv), (s-niv-1, niv), (niv, s-niv-1), (s-niv-1, s-niv-1)]:
            pygame.draw.circle(surf, wood_light, (nx, ny), max(1, s//10))
        # Bullet-Silhouette in der Mitte
        bw = max(2, s//6)
        bh = max(4, s//2)
        bx = s//2 - bw//2
        by = s//2 - bh//2
        # Patronenhülse
        pygame.draw.rect(surf, bullet_col, (bx, by + bh//3, bw, bh*2//3))
        # Geschosskopf (Ellipse oben)
        pygame.draw.ellipse(surf, (210, 180, 50), (bx, by, bw, bh//2))
        # Glanzlicht
        shine = pygame.Surface((s//3, s//3), pygame.SRCALPHA)
        shine.fill(shine_col)
        surf.blit(shine, (2, 2))

    elif pickup_type == 'weapon':
        # ── Waffen-Pickup (goldener Stern mit Waffe) ──────────────────────
        star_col  = (255, 200,  10)
        star_dark = (180, 130,   5)
        cx2, cy2  = s//2, s//2
        # Sternform (5 Zacken)
        outer_r = s//2 - 1
        inner_r = s//4
        pts = []
        for i in range(10):
            ang = math.radians(i * 36 - 90)
            r   = outer_r if i % 2 == 0 else inner_r
            pts.append((int(cx2 + math.cos(ang)*r), int(cy2 + math.sin(ang)*r)))
        if len(pts) >= 3:
            pygame.draw.polygon(surf, star_dark, pts)
            # Kleinerer heller Stern innen
            pts2 = []
            for i in range(10):
                ang = math.radians(i * 36 - 90)
                r   = (outer_r - 2) if i % 2 == 0 else (inner_r - 1)
                pts2.append((int(cx2 + math.cos(ang)*r), int(cy2 + math.sin(ang)*r)))
            pygame.draw.polygon(surf, star_col, pts2)
        # Kleines weisses Zentrum
        pygame.draw.circle(surf, (255, 255, 200), (cx2, cy2), max(1, s//8))

    elif pickup_type == 'armor':
        # ── Rüstungs-Pickup (blaues Schild) ──────────────────────────────
        shield_col  = ( 30, 100, 200)
        shield_dark = ( 15,  55, 120)
        shine_col2  = (120, 180, 255, 150)
        cx3, cy3 = s//2, s//2
        # Schildform: abgerundetes Rechteck oben, Spitze unten
        pts_shield = [
            (1,     2),
            (s-2,   2),
            (s-2,   s*3//5),
            (cx3,   s-2),
            (1,     s*3//5),
        ]
        pygame.draw.polygon(surf, shield_dark, pts_shield)
        inner = [(x+2, y+2) if y < s*3//5 else (x, y) for x, y in pts_shield]
        inner2 = [
            (3,     4),
            (s-4,   4),
            (s-4,   s*3//5 - 1),
            (cx3,   s-5),
            (3,     s*3//5 - 1),
        ]
        pygame.draw.polygon(surf, shield_col, inner2)
        # Glanzstreifen links oben
        shine2 = pygame.Surface((s//4, s//2), pygame.SRCALPHA)
        shine2.fill(shine_col2)
        surf.blit(shine2, (3, 3))
        # Umriss
        pygame.draw.polygon(surf, (10, 50, 130), pts_shield, 1)

    else:
        # Fallback: farbiges Rechteck
        pygame.draw.rect(surf, (200, 200, 200), (0, 0, s, s))

    return surf


# ── Haupt-Sprite-Renderer ──────────────────────────────────────────────────

def draw_sprites(screen, px, py, angle, fov, zbuffer, sprites, pitch_offset=0):
    width, height = screen.get_size()
    proj_plane = width / (2 * math.tan(fov / 2.0))
    visible = []
    for s in sprites:
        dx = s.x - px
        dy = s.y - py
        dist = math.hypot(dx, dy)
        if dist < 0.1:
            continue
        ang = math.atan2(dy, dx) - angle
        while ang >  math.pi: ang -= 2 * math.pi
        while ang < -math.pi: ang += 2 * math.pi
        if abs(ang) > fov / 2 + 0.3:
            continue
        screen_x = int(width / 2 + math.tan(ang) * proj_plane)
        frame = s.get_frame(ang) if hasattr(s, 'get_frame') else None
        if frame is None:
            continue
        w, h = frame.get_size()
        spr_h = int(height / dist)
        spr_w = max(2, int(spr_h * w / h))
        scaled = pygame.transform.scale(frame, (spr_w, spr_h))
        left  = screen_x - spr_w // 2
        right = screen_x + spr_w // 2
        if right < 0 or left >= width:
            continue
        x_left  = max(0, left)
        x_right = min(width - 1, right)
        # Optimierter Zbuffer-Check: nur 5 Stichproben statt full width
        is_visible = (dist <= zbuffer[x_left] or
                      dist <= zbuffer[x_right] or
                      dist <= zbuffer[(x_left + x_right) // 2] or
                      dist <= zbuffer[x_left + (x_right - x_left) // 4] or
                      dist <= zbuffer[x_right - (x_right - x_left) // 4])
        if not is_visible:
            continue
        y = int(height / 2 + pitch_offset - spr_h / 2)
        alpha_ov = getattr(s, 'alpha_override', None)
        visible.append((scaled, left, y, dist, alpha_ov))

    visible.sort(key=lambda t: t[3], reverse=True)
    for img, lx, ly, dist, alpha_ov in visible:
        if alpha_ov is not None:
            img = img.copy()
            img.set_alpha(alpha_ov)
        screen.blit(img, (lx, ly))


# ══════════════════════════════════════════════════════════════════════
#  NEUE GEGNER-SPRITES – Welten 2–4
# ══════════════════════════════════════════════════════════════════════

# ── WELT 2: WELTALL-STATION ───────────────────────────────────────────

def _draw_drone(surf, s, t, bob):
    """Drone: kleiner Kampf-Roboter, Schwebeantrieb, Laseraugen."""
    # Schwebeantrieb unten (rotierende Rotoren)
    rotor_angle = t * math.pi * 4
    for ri in range(4):
        ang = rotor_angle + ri * math.pi / 2
        rx = int(s//2 + math.cos(ang) * (s//4))
        ry = int(s*3//4 + math.sin(ang) * (s//8) + bob)
        pygame.draw.circle(surf, (60, 120, 180), (rx, ry), 3)
    pygame.draw.ellipse(surf, (50, 80, 120), (s//4, s*3//5+bob, s//2, s//7))
    # Kompakter Körper (Quader, metallisch)
    body_color = (70, 110, 160)
    pygame.draw.rect(surf, body_color, (s//4, s//4+bob, s//2, s*3//8))
    # Metallkanten
    pygame.draw.rect(surf, (100, 150, 200), (s//4, s//4+bob, s//2, 3))
    pygame.draw.rect(surf, (40, 65, 100), (s//4, s*5//8+bob-3, s//2, 3))
    # Kopf / Sensor-Dom
    pygame.draw.circle(surf, (80, 130, 190), (s//2, s//4+bob), s//7)
    # Laseraugen (leuchten, pulsieren)
    eye_glow = int(180 + 75 * math.sin(t * math.pi * 6))
    pygame.draw.circle(surf, (eye_glow, 30, 30), (s//2-4, s//4+bob), 3)
    pygame.draw.circle(surf, (eye_glow, 30, 30), (s//2+4, s//4+bob), 3)
    pygame.draw.circle(surf, (255, 200, 200), (s//2-4, s//4+bob), 1)
    pygame.draw.circle(surf, (255, 200, 200), (s//2+4, s//4+bob), 1)
    # Kleine Seitenwaffen
    sw = int(math.sin(t * math.pi * 2) * 3)
    pygame.draw.rect(surf, (50, 70, 90), (s//8,  s//3+sw+bob, s//6, 4))
    pygame.draw.rect(surf, (50, 70, 90), (s*11//16, s//3-sw+bob, s//6, 4))

def _draw_android(surf, s, t, bob):
    """Android: humanoider Kampfroboter, Titan-Panzerung, Plasma-Arm."""
    metal = (90, 100, 120)
    dark  = (50, 55, 70)
    joint = (130, 140, 160)
    # Beine
    lw = int(math.sin(t * math.pi * 2) * 6)
    pygame.draw.rect(surf, dark, (s//3,    s*2//3+bob, s//6, s//4+lw))
    pygame.draw.rect(surf, dark, (s*9//16, s*2//3+bob, s//6, s//4-lw))
    pygame.draw.rect(surf, (30,30,40), (s//3-2, s*11//12+bob+lw, s//6+4, s//12))
    pygame.draw.rect(surf, (30,30,40), (s*9//16-2, s*11//12+bob-lw, s//6+4, s//12))
    # Torso (breit, gepanzert)
    pygame.draw.rect(surf, metal, (s//5, s//4+bob, s*3//5, s*5//12))
    # Brustpanzerplatte
    pygame.draw.rect(surf, joint, (s//4, s//4+2+bob, s//2, s//4))
    pygame.draw.line(surf, dark, (s//2, s//4+2+bob), (s//2, s*5//12+bob), 2)
    # Plasma-Arm rechts
    sw = int(math.sin(t * math.pi * 2) * 5)
    pygame.draw.rect(surf, dark, (s*4//5, s//3+bob, s//7, s//5))
    plasma_glow = int(100 + 100 * abs(math.sin(t * math.pi * 3)))
    pygame.draw.circle(surf, (0, plasma_glow, 255), (s*4//5+s//14, s//3+s//10+bob), 5)
    pygame.draw.circle(surf, (150, 230, 255), (s*4//5+s//14, s//3+s//10+bob), 2)
    # Normaler Arm links
    pygame.draw.line(surf, dark, (s//5, s//3+bob), (s//12, s//2+sw+bob), 5)
    # Kopf
    hx, hy = s//2, s//7+bob
    pygame.draw.rect(surf, metal, (hx-s//8, hy-s//10, s//4, s//5))
    # Visor (leuchtend blau)
    visor_b = int(150 + 80 * math.sin(t * math.pi * 2))
    pygame.draw.rect(surf, (0, 80, visor_b), (hx-s//9, hy-s//14, s//4-2, s//12))
    for ex in (hx-4, hx+4):
        pygame.draw.circle(surf, (0, 160, 255), (ex, hy-s//20), 2)

def _draw_hal(surf, s, t, bob):
    """HAL: schwebendes Sentry-Geschütz, Tripod-Sockel, Laserauge."""
    bc = (55, 60, 80)
    accent = (0, 200, 255)
    # Tripod-Beine (3 Stützen)
    for angle_deg in (210, 330, 90):
        ang = math.radians(angle_deg)
        lx2 = int(s//2 + math.cos(ang) * (s//3))
        ly2 = int(s*4//5 + math.sin(ang) * (s//8) + bob)
        pygame.draw.line(surf, (70, 70, 90), (s//2, s*3//5+bob), (lx2, ly2), 3)
    # Kugel-Körper
    pulse_r = int(s * 0.30 + 2 * math.sin(t * math.pi * 4))
    pygame.draw.circle(surf, bc, (s//2, s//2+bob), pulse_r)
    pygame.draw.circle(surf, (80, 85, 110), (s//2, s//2+bob), pulse_r - 4)
    # Zentrales Laserauge (rot, pulsierend)
    eye_size = int(s//10 + 2 * abs(math.sin(t * math.pi * 5)))
    pygame.draw.circle(surf, (200, 10, 10), (s//2, s//2+bob), eye_size + 2)
    pygame.draw.circle(surf, (255, 60, 60), (s//2, s//2+bob), eye_size)
    pygame.draw.circle(surf, (255, 230, 230), (s//2, s//2+bob), max(1, eye_size//2))
    # Laser-Ring um das Auge
    ring_col = (255, int(30 + 80*math.sin(t*math.pi*4)), 30)
    pygame.draw.circle(surf, ring_col, (s//2, s//2+bob), eye_size + 5, 1)
    # Antenne oben
    pygame.draw.line(surf, accent, (s//2, s//2+bob-pulse_r), (s//2, s//6+bob), 2)
    pygame.draw.circle(surf, accent, (s//2, s//6+bob), 3)
    # Rotierendes Detail-Ring
    for ri in range(6):
        ang2 = math.radians(ri * 60 + t * 180)
        dx2 = int(math.cos(ang2) * (pulse_r - 3))
        dy2 = int(math.sin(ang2) * (pulse_r - 3))
        pygame.draw.circle(surf, accent, (s//2+dx2, s//2+dy2+bob), 2)

def _draw_sentinel(surf, s, t, bob):
    """Sentinel: massiver Kampfpanzer-Roboter, Schildwall."""
    metal = (60, 70, 85)
    shield_col = (80, 90, 120)
    accent = (0, 150, 220)
    # Breite Kettenlaufwerk-Basis
    pygame.draw.rect(surf, (40, 45, 55), (s//8, s*3//4+bob, s*3//4, s//5))
    for xi in range(4):
        pygame.draw.circle(surf, (30,35,45), (s//8 + xi*(s*3//16), s*3//4+s//10+bob), s//14)
    # Massiver Torso-Panzer
    pygame.draw.rect(surf, metal, (s//6, s//5+bob, s*2//3, s*7//12))
    # Schildplatten (links/rechts überstehend)
    pygame.draw.rect(surf, shield_col, (s//12, s//4+bob, s//6, s*5//12))
    pygame.draw.rect(surf, shield_col, (s*9//12, s//4+bob, s//6, s*5//12))
    # Torso-Details
    pygame.draw.rect(surf, (70, 80, 100), (s//4, s//3+bob, s//2, s//3))
    # Energie-Kern (pulsierend)
    core_glow = int(100 + 100 * abs(math.sin(t * math.pi * 2)))
    pygame.draw.circle(surf, (0, core_glow, 200), (s//2, s//2+bob), s//10)
    pygame.draw.circle(surf, (100, 200, 255), (s//2, s//2+bob), s//16)
    # Kopf (Panzerturm)
    pygame.draw.rect(surf, (70, 80, 95), (s*3//8, s//8+bob, s//4, s//6))
    # Kanone oben
    pygame.draw.rect(surf, (40,45,55), (s*7//16, s//14+bob, s//8, s//8))
    pygame.draw.circle(surf, accent, (s//2, s//14+bob), 3)

def _draw_space_boss(surf, s, t, bob):
    """SpaceBoss (Omega-Commander): riesige mechanische Spinne, Orbitalkanone."""
    metal = (55, 65, 85)
    energy = int(120 + 100 * abs(math.sin(t * math.pi * 3)))
    # 4 Spinnenbeine (animiert)
    lw = int(math.sin(t * math.pi * 2) * 8)
    legs = [(s//6, s//2, s//12, s*7//8+lw),
            (s//4, s//3, 0,     s*7//8+lw//2),
            (s*3//4, s//3, s-1, s*7//8-lw//2),
            (s*5//6, s//2, s-s//12, s*7//8-lw)]
    for x1, y1, x2, y2 in legs:
        pygame.draw.line(surf, (40, 50, 70), (x1, y1+bob), (x2, y2+bob), 4)
    # Hauptkörper (Ovoid)
    pygame.draw.ellipse(surf, metal, (s//6, s//5+bob, s*2//3, s//2))
    pygame.draw.ellipse(surf, (80, 95, 120), (s//4, s//4+bob, s//2, s//3))
    # Orbitalkanone (oben, pulsierend)
    pygame.draw.rect(surf, (40, 45, 60), (s*3//8, s//10+bob, s//4, s//4))
    pygame.draw.circle(surf, (0, energy, 255), (s//2, s//8+bob), s//10)
    pygame.draw.circle(surf, (180, 230, 255), (s//2, s//8+bob), s//18)
    # Multi-Auge (5 Augen in einer Reihe)
    for ei in range(5):
        ex = s//5 + ei * (s*3//20)
        ey = s*3//8+bob
        eye_b = int(180 + 75 * math.sin(t * math.pi * 4 + ei))
        pygame.draw.circle(surf, (eye_b, 20, 20), (ex, ey), 4)
        pygame.draw.circle(surf, (255,200,180), (ex, ey), 2)
    # Boss-Gesundheitsbalken
    pygame.draw.rect(surf, (180, 0, 0),  (s//8, 2, s*3//4, 5))
    pygame.draw.rect(surf, (0, 200, 50), (s//8, 2, int(s*3//4*0.75), 5))


# ── WELT 3: EISWELT ───────────────────────────────────────────────────

def _draw_ice_soldier(surf, s, t, bob):
    """IceSoldier: Krieger in Eis-Rüstung, Eis-Lanze."""
    armor = (140, 190, 230)
    dark_armor = (80, 120, 170)
    ice_glow = (200, 235, 255)
    # Beine
    lw = int(math.sin(t * math.pi * 2) * 5)
    pygame.draw.rect(surf, dark_armor, (s//3, s*2//3+bob, s//7, s//4+lw))
    pygame.draw.rect(surf, dark_armor, (s*9//16, s*2//3+bob, s//7, s//4-lw))
    # Eisstiefel
    pygame.draw.ellipse(surf, armor, (s//4, s*11//12+bob+lw, s//5, s//10))
    pygame.draw.ellipse(surf, armor, (s*7//12, s*11//12+bob-lw, s//5, s//10))
    # Torso (Eis-Brustpanzer)
    pygame.draw.rect(surf, armor, (s//4, s//4+bob, s//2, s*5//12))
    pygame.draw.rect(surf, ice_glow, (s//3, s//4+2+bob, s//3, s//5))
    # Schulterpanzer (Eisspitzen)
    pygame.draw.polygon(surf, armor, [(s//5, s//4+bob), (s//8, s//5+bob), (s//3, s//4+bob)])
    pygame.draw.polygon(surf, armor, [(s*4//5, s//4+bob), (s*7//8, s//5+bob), (s*2//3, s//4+bob)])
    # Kopf (Eis-Helm)
    hx, hy = s//2, s//7+bob
    pygame.draw.circle(surf, armor, (hx, hy), s//8)
    pygame.draw.polygon(surf, ice_glow, [(hx-4, hy-s//8), (hx, hy-s//4), (hx+4, hy-s//8)])
    # Augen (eisblau)
    pygame.draw.circle(surf, (100, 180, 255), (hx-3, hy), 3)
    pygame.draw.circle(surf, (100, 180, 255), (hx+3, hy), 3)
    # Eis-Lanze (rechter Arm)
    sw = int(math.sin(t * math.pi * 2) * 4)
    pygame.draw.line(surf, ice_glow, (s*3//4, s//3+bob), (s-2, s//6+sw+bob), 3)
    pygame.draw.polygon(surf, (220, 245, 255),
        [(s-2, s//6+sw+bob), (s-6, s//8+sw+bob), (s*7//8, s//5+sw+bob)])
    # Schild (linker Arm)
    pygame.draw.ellipse(surf, dark_armor, (s//10, s//3+bob, s//6, s//4))
    pygame.draw.ellipse(surf, ice_glow, (s//10+2, s//3+2+bob, s//6-4, s//4-4))

def _draw_snow_wolf(surf, s, t, bob):
    """SnowWolf: vierbeiniges Eiswolf-Ungeheuer, Reißzähne, weiß-bläulich."""
    bc = (200, 215, 240)
    dk = (140, 155, 180)
    mane = (230, 240, 255)
    # Vierbeiner-Körper
    lw = int(math.sin(t * math.pi * 2) * 6)
    # Beine (4)
    for leg_x, leg_off in [(s//5, lw), (s*3//8, -lw), (s*5//8, lw//2), (s*4//5, -lw//2)]:
        pygame.draw.line(surf, dk, (leg_x, s*3//5+bob), (leg_x-4, s*5//6+leg_off+bob), 4)
        pygame.draw.ellipse(surf, (160, 175, 200), (leg_x-6, s*5//6+leg_off+bob, 10, 5))
    # Körper (flache Ellipse)
    pygame.draw.ellipse(surf, bc, (s//8, s//3+bob, s*3//4, s//3))
    # Fell/Mähne (Rücken)
    pygame.draw.arc(surf, mane, (s//8, s//4+bob, s*3//4, s//3), 0, math.pi, 4)
    # Kopf
    hx, hy = s//5, s//3+bob
    pygame.draw.ellipse(surf, bc, (s//12, s//5+bob, s//3, s//4))
    # Spitze Ohren
    pygame.draw.polygon(surf, dk, [(s//10, s//5+bob), (s//6, s//12+bob), (s//4, s//5+bob)])
    pygame.draw.polygon(surf, dk, [(s//4, s//5+bob), (s//3, s//12+bob), (s*3//8, s//5+bob)])
    # Augen (leuchtend eisblau)
    eye_g = int(180 + 70 * math.sin(t * math.pi * 5))
    pygame.draw.circle(surf, (80, eye_g, 255), (s//5, s//4+bob), 4)
    pygame.draw.circle(surf, (200, 235, 255), (s//5, s//4+bob), 2)
    # Reißzähne
    for ti in range(3):
        tx = s//10 + ti * (s//14)
        pygame.draw.polygon(surf, (240, 245, 255),
            [(tx, s//3+bob), (tx+3, s*3//8+bob), (tx+6, s//3+bob)])
    # Atem-Dampf
    if abs(math.sin(t * math.pi * 3)) > 0.6:
        pygame.draw.circle(surf, (220, 230, 245, 100), (s//8, s//4+bob), 5)

def _draw_glacier(surf, s, t, bob):
    """Glacier: schwebender Eis-Elementar, Kristallform, Frost-Strahlen."""
    # Rotierender Eiskristall-Körper
    crystal_angle = t * math.pi
    cx, cy = s//2, s//2+bob
    # 6 Kristallspitzen (rotierend)
    for ci in range(6):
        ang = crystal_angle + ci * math.pi / 3
        r_outer = int(s * 0.38)
        r_inner = int(s * 0.18)
        px_out = int(cx + math.cos(ang) * r_outer)
        py_out = int(cy + math.sin(ang) * r_outer)
        px_in1 = int(cx + math.cos(ang + math.pi/6) * r_inner)
        py_in1 = int(cy + math.sin(ang + math.pi/6) * r_inner)
        px_in2 = int(cx + math.cos(ang - math.pi/6) * r_inner)
        py_in2 = int(cy + math.sin(ang - math.pi/6) * r_inner)
        blue_v = int(180 + 60 * math.sin(t * math.pi * 4 + ci))
        pygame.draw.polygon(surf, (140, 200, blue_v),
            [(px_out, py_out), (px_in1, py_in1), (cx, cy), (px_in2, py_in2)])
        pygame.draw.polygon(surf, (200, 235, 255),
            [(px_out, py_out), (px_in1, py_in1), (cx, cy), (px_in2, py_in2)], 1)
    # Leuchtender Kern
    glow = int(200 + 55 * abs(math.sin(t * math.pi * 5)))
    pygame.draw.circle(surf, (glow, glow, 255), (cx, cy), s//10)
    pygame.draw.circle(surf, (255, 255, 255), (cx, cy), s//18)
    # Frost-Partikel (umlaufend)
    for pi_i in range(8):
        ang2 = t * math.pi * 2 + pi_i * math.pi / 4
        px2 = int(cx + math.cos(ang2) * (r_outer + 5))
        py2 = int(cy + math.sin(ang2) * (r_outer + 5))
        pygame.draw.circle(surf, (200, 230, 255), (px2, py2), 2)

def _draw_yeti(surf, s, t, bob):
    """Yeti: riesiger Eisriese, weißes Fell, Fels-Keule."""
    bc = (220, 225, 245)
    dk = (160, 165, 190)
    fur = (235, 240, 255)
    # Massive Beine
    lw = int(math.sin(t * math.pi * 2) * 7)
    pygame.draw.rect(surf, dk, (s//5,    s*3//5+bob, s//4, s//3+lw))
    pygame.draw.rect(surf, dk, (s*8//16, s*3//5+bob, s//4, s//3-lw))
    pygame.draw.ellipse(surf, bc, (s//8, s*11//12+bob+lw, s//3, s//9))
    pygame.draw.ellipse(surf, bc, (s*7//16, s*11//12+bob-lw, s//3, s//9))
    # Breiter Torso (Fell)
    pygame.draw.ellipse(surf, bc, (s//8, s//5+bob, s*3//4, s*5//8))
    # Fell-Detail (heller Bauch)
    pygame.draw.ellipse(surf, fur, (s//4, s//3+bob, s//2, s//3))
    # Langer linker Arm mit Keule
    sw = int(math.sin(t * math.pi * 2) * 8)
    pygame.draw.line(surf, dk, (s//8, s//3+bob), (s//16, s*3//5+sw+bob), 6)
    pygame.draw.ellipse(surf, (90, 80, 70), (s//16-6, s*3//5+sw-5+bob, 12, 18))
    # Rechter Arm
    pygame.draw.line(surf, dk, (s*7//8, s//3+bob), (s*15//16, s//2-sw+bob), 6)
    # Kopf (groß, mit Hörnern)
    hx, hy = s//2, s//7+bob
    pygame.draw.circle(surf, bc, (hx, hy), s//6)
    pygame.draw.ellipse(surf, fur, (hx-s//8, hy-s//14, s//4, s//6))
    # Kleine Eis-Hörner
    pygame.draw.polygon(surf, (180, 215, 240),
        [(hx-s//6, hy-s//8), (hx-s//5, hy-s//4), (hx-s//10, hy-s//9)])
    pygame.draw.polygon(surf, (180, 215, 240),
        [(hx+s//6, hy-s//8), (hx+s//5, hy-s//4), (hx+s//10, hy-s//9)])
    # Rote Augen
    pygame.draw.circle(surf, (255, 80, 40), (hx-5, hy-2), 4)
    pygame.draw.circle(surf, (255, 80, 40), (hx+5, hy-2), 4)

def _draw_frost_boss(surf, s, t, bob):
    """FrostBoss (Frostkönigin): Eiskönigin, Eiskrone, Frost-Magie."""
    robe = (100, 150, 220)
    ice  = (180, 220, 255)
    crown = (200, 235, 255)
    glow = int(180 + 75 * abs(math.sin(t * math.pi * 2)))
    # Umhang (dreieckig, unten breit)
    pygame.draw.polygon(surf, robe,
        [(s//3, s//4+bob), (s*2//3, s//4+bob), (s*3//4, s*7//8+bob), (s//4, s*7//8+bob)])
    # Umhang-Muster (Eis-Kristalle)
    for yi_f in range(3):
        for xi_f in range(2):
            px_f = s//3 + xi_f * s//5 + s//12
            py_f = s//3 + yi_f * s//6 + bob
            pygame.draw.line(surf, ice, (px_f-4, py_f), (px_f+4, py_f), 1)
            pygame.draw.line(surf, ice, (px_f, py_f-4), (px_f, py_f+4), 1)
    # Torso
    pygame.draw.ellipse(surf, (120, 170, 235), (s//3, s//4+bob, s//3, s//3))
    # Schwebende Eis-Schultern
    sw = int(math.sin(t * math.pi * 2) * 5)
    for sign in (-1, 1):
        sx_f = s//2 + sign * (s//4)
        pygame.draw.ellipse(surf, ice, (sx_f-s//10, s//4+sw*sign+bob, s//5, s//10))
    # Arme ausgestreckt
    pygame.draw.line(surf, (80, 130, 200),
        (s//3, s//3+bob), (s//10, s//2+sw+bob), 3)
    pygame.draw.line(surf, (80, 130, 200),
        (s*2//3, s//3+bob), (s*9//10, s//2-sw+bob), 3)
    pygame.draw.circle(surf, (glow, glow, 255), (s//10, s//2+sw+bob), 6)
    pygame.draw.circle(surf, (glow, glow, 255), (s*9//10, s//2-sw+bob), 6)
    # Kopf
    hx, hy = s//2, s//8+bob
    pygame.draw.circle(surf, (210, 225, 245), (hx, hy), s//9)
    # Eiskrone (5 Spitzen)
    for ci in range(5):
        cx_c = hx - s//5 + ci * (s//10)
        pygame.draw.polygon(surf, crown,
            [(cx_c, hy-s//9-2), (cx_c+4, hy-s//9-12-ci%2*4), (cx_c+8, hy-s//9-2)])
    pygame.draw.circle(surf, (0, 180, glow), (hx-4, hy+1), 3)
    pygame.draw.circle(surf, (0, 180, glow), (hx+4, hy+1), 3)
    # Boss-Gesundheitsbalken
    pygame.draw.rect(surf, (180, 0, 0),  (s//8, 2, s*3//4, 5))
    pygame.draw.rect(surf, (0, 200, 220),(s//8, 2, int(s*3//4*0.7), 5))


# ── WELT 4: CYBER-DIMENSION ───────────────────────────────────────────

def _draw_glitch(surf, s, t, bob):
    """Glitch: pixelierter, fragmentierter Gegner – erscheint/verschwindet."""
    base_col = (180, 50, 200)
    glitch_col = (255, 100, 255)
    bg_col = (20, 0, 30)
    # Zufällige Pixel-Fragmente (deterministisch via t)
    import random
    rng = random.Random(int(t * 20))
    for _ in range(40):
        px_g = rng.randint(s//5, s*4//5)
        py_g = rng.randint(s//6+bob, s*5//6+bob)
        pw = rng.randint(2, 8)
        ph = rng.randint(2, 6)
        alpha = rng.random()
        col = glitch_col if alpha > 0.5 else base_col
        pygame.draw.rect(surf, col, (px_g, py_g, pw, ph))
    # Grundriss (fragmentierter Humanoid)
    # Rumpf-Blöcke
    pygame.draw.rect(surf, base_col, (s//3, s//4+bob, s//3, s//2))
    # Horizontale Glitch-Linien
    for gi in range(3):
        gy = s//4 + gi * (s//8) + bob
        offset = int(8 * math.sin(t * math.pi * 7 + gi * 2))
        pygame.draw.rect(surf, bg_col, (s//3+offset, gy, s//3, 3))
        pygame.draw.rect(surf, glitch_col, (s//3+offset, gy, s//3, 1))
    # Kopf (blinkt)
    if math.sin(t * math.pi * 8) > 0:
        pygame.draw.rect(surf, base_col, (s*5//12, s//8+bob, s//6, s//7))
    # Augen (RGB-Kanal-Split)
    pygame.draw.circle(surf, (255, 0, 0),   (s//2-3+2, s//6+bob), 3)
    pygame.draw.circle(surf, (0, 255, 0),   (s//2-3,   s//6+bob), 3)
    pygame.draw.circle(surf, (0, 0, 255),   (s//2-3-2, s//6+bob), 3)
    pygame.draw.circle(surf, (255, 0, 0),   (s//2+3+2, s//6+bob), 3)
    pygame.draw.circle(surf, (0, 255, 0),   (s//2+3,   s//6+bob), 3)

def _draw_data_wraith(surf, s, t, bob):
    """DataWraith: ätherisch, durchsichtig, fließende Datenstrom-Tentakel."""
    base = (0, 220, 255)
    dark = (0, 100, 160)
    alpha_v = int(160 + 80 * math.sin(t * math.pi * 3))
    # Tentakel (5 fließende Linien nach unten)
    for ti_w in range(5):
        phase = t * math.pi * 4 + ti_w * 0.8
        tx_start = s//4 + ti_w * (s//8)
        points = []
        for seg in range(6):
            seg_y = s//2 + seg * (s//10) + bob
            seg_x = tx_start + int(8 * math.sin(phase + seg * 0.7))
            points.append((seg_x, seg_y))
        if len(points) > 1:
            pygame.draw.lines(surf, dark, False, points, 2)
    # Geisterförmiger Körper (wellig)
    body_pts = []
    for bi in range(20):
        ang_b = bi / 20 * math.pi
        bx_b = int(s//2 + math.cos(ang_b) * (s//3 + 5*math.sin(t*math.pi*6 + bi*0.5)))
        by_b = int(s//3 + math.sin(ang_b) * (s//4) + bob)
        body_pts.append((bx_b, by_b))
    if len(body_pts) >= 3:
        pygame.draw.polygon(surf, (0, 140, 200), body_pts)
        pygame.draw.polygon(surf, base, body_pts, 2)
    # Leuchtende Augen (binär: 0/1)
    eye_pulse = int(200 + 55 * abs(math.sin(t * math.pi * 5)))
    pygame.draw.circle(surf, (eye_pulse, 255, eye_pulse), (s//2-6, s//3+bob), 4)
    pygame.draw.circle(surf, (eye_pulse, 255, eye_pulse), (s//2+6, s//3+bob), 4)
    pygame.draw.circle(surf, (0, 0, 0), (s//2-6, s//3+bob), 2)
    pygame.draw.circle(surf, (0, 0, 0), (s//2+6, s//3+bob), 2)
    # Daten-Partikel (aufsteigend)
    for dp in range(6):
        dphase = (t * 2 + dp * 0.3) % 1.0
        dpx = s//4 + dp * (s//10)
        dpy = int(s*3//4 - dphase * s//2 + bob)
        pygame.draw.rect(surf, base, (dpx, dpy, 2, 4))

def _draw_compiler(surf, s, t, bob):
    """Compiler: kubisches Wesen aus Code-Blöcken, schießt Syntax-Projektile."""
    code_green = (0, 255, 80)
    dark_green  = (0, 100, 30)
    block_col   = (10, 30, 10)
    # Stack aus Code-Blöcken (animiert)
    blocks = 5
    for bi in range(blocks):
        bh_b = s // (blocks + 2)
        by_b = s//6 + bi * bh_b + bob
        bw_b = s//2 + int(10 * math.sin(t * math.pi * 2 + bi * 0.7))
        bx_b = s//2 - bw_b//2
        pygame.draw.rect(surf, block_col, (bx_b, by_b, bw_b, bh_b-2))
        pygame.draw.rect(surf, code_green, (bx_b, by_b, bw_b, bh_b-2), 1)
        # Code-Zeilen (grüne Linien)
        for li in range(2):
            lw_b = int(bw_b * (0.3 + 0.4 * abs(math.sin(t*math.pi*3 + bi + li))))
            pygame.draw.line(surf, dark_green,
                (bx_b + 3, by_b + 3 + li*4),
                (bx_b + 3 + lw_b, by_b + 3 + li*4), 1)
    # Schwebende Projektil-Orbs (rotierend)
    orb_r = int(s * 0.35)
    for oi in range(3):
        oang = t * math.pi * 3 + oi * (2*math.pi/3)
        ox = int(s//2 + math.cos(oang) * orb_r)
        oy = int(s//2 + math.sin(oang) * (orb_r//2) + bob)
        orb_glow = int(150 + 100 * abs(math.sin(t * math.pi * 4 + oi)))
        pygame.draw.circle(surf, (0, orb_glow, 50), (ox, oy), 4)
        pygame.draw.circle(surf, code_green, (ox, oy), 2)
    # Scanline-Augen
    pygame.draw.rect(surf, code_green, (s//3, s//4+bob, s//8, 4))
    pygame.draw.rect(surf, code_green, (s*9//16, s//4+bob, s//8, 4))

def _draw_null_entity(surf, s, t, bob):
    """NullEntity: massives schwarzes Void-Wesen, Anti-Materie-Hände."""
    void_col = (10, 0, 20)
    edge_col = (180, 0, 255)
    anti_col = int(100 + 130 * abs(math.sin(t * math.pi * 2)))
    # Beine (aus Leere, mit lila Rand)
    lw = int(math.sin(t * math.pi * 2) * 6)
    pygame.draw.rect(surf, void_col,  (s//4,    s*3//5+bob, s//5, s//3+lw))
    pygame.draw.rect(surf, edge_col,  (s//4,    s*3//5+bob, s//5, s//3+lw), 1)
    pygame.draw.rect(surf, void_col,  (s*9//16, s*3//5+bob, s//5, s//3-lw))
    pygame.draw.rect(surf, edge_col,  (s*9//16, s*3//5+bob, s//5, s//3-lw), 1)
    # Massiver Void-Torso
    pygame.draw.rect(surf, void_col, (s//6, s//5+bob, s*2//3, s//2))
    # Animierter Lila-Rand (pulsiert)
    pulse_offset = int(3 * math.sin(t * math.pi * 3))
    pygame.draw.rect(surf, (anti_col, 0, anti_col),
        (s//6-pulse_offset, s//5+bob-pulse_offset,
         s*2//3+pulse_offset*2, s//2+pulse_offset*2), 2)
    # Anti-Materie-Sphären an Händen
    sw = int(math.sin(t * math.pi * 2) * 8)
    pygame.draw.line(surf, edge_col, (s//6, s//3+bob), (s//14, s//2+sw+bob), 4)
    pygame.draw.circle(surf, (anti_col, 0, 255), (s//14, s//2+sw+bob), 7)
    pygame.draw.circle(surf, (255, 200, 255), (s//14, s//2+sw+bob), 3)
    pygame.draw.line(surf, edge_col, (s*5//6, s//3+bob), (s*13//14, s//2-sw+bob), 4)
    pygame.draw.circle(surf, (anti_col, 0, 255), (s*13//14, s//2-sw+bob), 7)
    pygame.draw.circle(surf, (255, 200, 255), (s*13//14, s//2-sw+bob), 3)
    # Kopf (schwarzes Void mit strahlendem Halo)
    hx, hy = s//2, s//8+bob
    pygame.draw.circle(surf, void_col, (hx, hy), s//8)
    pygame.draw.circle(surf, (anti_col, 0, anti_col), (hx, hy), s//8, 2)
    # Augen (weiße Void-Schlitze)
    pygame.draw.rect(surf, (255, 255, 255), (hx-7, hy-2, 5, 3))
    pygame.draw.rect(surf, (255, 255, 255), (hx+2,  hy-2, 5, 3))

def _draw_cyber_boss(surf, s, t, bob):
    """CyberBoss (Der Göttliche Algorithmus): transzendenter digitaler Gott."""
    gold   = (255, 200, 0)
    dark_g = (160, 120, 0)
    cyber  = (0, 255, 200)
    void   = (5, 0, 15)
    pulse  = int(150 + 105 * abs(math.sin(t * math.pi * 2)))
    # Äußerer rotierender Ring (30 Segmente)
    ring_r = int(s * 0.44)
    for ri in range(30):
        ang_r = t * math.pi + ri * (2*math.pi/30)
        x1_r = int(s//2 + math.cos(ang_r) * ring_r)
        y1_r = int(s//2 + math.sin(ang_r) * ring_r + bob)
        x2_r = int(s//2 + math.cos(ang_r) * (ring_r-5))
        y2_r = int(s//2 + math.sin(ang_r) * (ring_r-5) + bob)
        col_r = gold if ri % 3 == 0 else dark_g
        pygame.draw.line(surf, col_r, (x1_r, y1_r), (x2_r, y2_r), 2)
    # Innerer Void-Kern
    pygame.draw.circle(surf, void, (s//2, s//2+bob), int(ring_r * 0.75))
    # Leuchtender Energie-Kern
    pygame.draw.circle(surf, (0, pulse, pulse//2), (s//2, s//2+bob), int(ring_r*0.4))
    pygame.draw.circle(surf, cyber, (s//2, s//2+bob), int(ring_r*0.25))
    pygame.draw.circle(surf, (200, 255, 255), (s//2, s//2+bob), int(ring_r*0.12))
    # 4 Energie-Tentakel
    for ti_c in range(4):
        ang_t = t * math.pi * 1.5 + ti_c * (math.pi/2)
        points = [(s//2, s//2+bob)]
        for seg in range(5):
            seg_ang = ang_t + seg * 0.4
            seg_r2 = ring_r + seg * (s//12)
            px_t = int(s//2 + math.cos(seg_ang) * seg_r2)
            py_t = int(s//2 + math.sin(seg_ang) * seg_r2 + bob)
            points.append((px_t, py_t))
        if len(points) > 1:
            pygame.draw.lines(surf, (0, pulse, 150), False, points, 2)
    # 6 Augen (im Kreis um Kern, pulsierend)
    eye_r_pos = int(ring_r * 0.55)
    for ei in range(6):
        ang_e = t * math.pi * 0.5 + ei * (math.pi/3)
        ex = int(s//2 + math.cos(ang_e) * eye_r_pos)
        ey = int(s//2 + math.sin(ang_e) * eye_r_pos + bob)
        eye_b = int(180 + 75 * math.sin(t*math.pi*4 + ei*0.8))
        pygame.draw.circle(surf, (eye_b, 20, 30), (ex, ey), 4)
        pygame.draw.circle(surf, (255, 200, 220), (ex, ey), 2)
    # Boss-Gesundheitsbalken
    pygame.draw.rect(surf, (180, 0, 0),  (s//8, 2, s*3//4, 5))
    pygame.draw.rect(surf, (0, 220, 200),(s//8, 2, int(s*3//4*0.6), 5))


# ── Neue Einträge in die Draw-Tabelle ─────────────────────────────────
_DRAW_FNS.update({
    # Welt 2
    "Drone":      _draw_drone,
    "Android":    _draw_android,
    "HAL":        _draw_hal,
    "Sentinel":   _draw_sentinel,
    "SpaceBoss":  _draw_space_boss,
    # Welt 3
    "IceSoldier": _draw_ice_soldier,
    "SnowWolf":   _draw_snow_wolf,
    "Glacier":    _draw_glacier,
    "Yeti":       _draw_yeti,
    "FrostBoss":  _draw_frost_boss,
    # Welt 4
    "Glitch":     _draw_glitch,
    "DataWraith": _draw_data_wraith,
    "Compiler":   _draw_compiler,
    "NullEntity": _draw_null_entity,
    "CyberBoss":  _draw_cyber_boss,
})
