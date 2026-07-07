"""
weapons.py  –  Waffen-Klassen mit echtem Reservemunitions-System und Nachladen.
"""
import math
import random
import time
import pygame

try:
    import doom_clone.raycast as rc
    import doom_clone.sounds as sounds
except ModuleNotFoundError:
    import raycast as rc
    import sounds


class Weapon:
    """
    Eine Waffe mit Magazin + Reservemunition.
    Nachladen zieht Munition aus self.reserve_ammo.
    """
    def __init__(self, name, damage, cooldown, range_,
                 mag_size, reserve_ammo,
                 pellets=1, spread_deg=0.0):
        self.name        = name
        self.damage      = damage
        self.cooldown    = cooldown
        self.range       = range_
        self.mag_size    = mag_size          # Magazingröße
        self.ammo        = mag_size          # aktuelle Schuss im Magazin
        self.reserve_ammo = reserve_ammo     # Reservemunition
        self.max_reserve = reserve_ammo      # Maximum Reserve
        self.pellets     = int(pellets)
        self.spread      = math.radians(spread_deg)
        self.last_shot   = -999.0
        self.is_reloading = False
        self.reload_start = 0.0
        self.reload_time  = self._default_reload_time()

    def _default_reload_time(self):
        times = {
            "Pistol": 1.0, "Shotgun": 1.8, "Rifle": 1.4,
            "Plasma Rifle": 1.2, "Rocket Launcher": 2.0,
        }
        return times.get(self.name, 1.2)

    @property
    def max_ammo(self):
        """Rückwärts-Kompatibilität: max_ammo = Reserve + Magazin."""
        return self.mag_size + self.max_reserve

    def can_fire(self, now):
        if self.is_reloading:
            return False
        return self.ammo > 0 and (now - self.last_shot) >= self.cooldown

    def start_reload(self):
        """Nachladen starten, wenn Reserve vorhanden und Magazin nicht voll."""
        if self.is_reloading:
            return False
        if self.reserve_ammo <= 0:
            return False
        if self.ammo >= self.mag_size:
            return False
        self.is_reloading = True
        self.reload_start = time.time()
        return True

    def update_reload(self):
        """Wird jeden Frame aufgerufen; gibt True zurück, wenn Reload abgeschlossen."""
        if not self.is_reloading:
            return False
        if time.time() - self.reload_start >= self.reload_time:
            needed = self.mag_size - self.ammo
            taken  = min(needed, self.reserve_ammo)
            self.ammo        += taken
            self.reserve_ammo -= taken
            self.is_reloading = False
            return True
        return False

    def add_reserve_ammo(self, amount):
        self.reserve_ammo = min(self.max_reserve, self.reserve_ammo + amount)

    def fire(self, px, py, angle, grid, map_w, map_h, enemies, muzzle_flashes):
        now = time.time()
        if not self.can_fire(now):
            # Auto-Reload wenn Magazin leer
            if self.ammo == 0 and not self.is_reloading:
                self.start_reload()
            return []
        self.ammo -= 1
        self.last_shot = now

        # Mündungsfeuer
        muzzle_flashes.append({
            'x': px, 'y': py, 'angle': angle,
            'start': now, 'dur': 0.12,
        })

        # Waffen-Sound
        try:
            sounds.play_weapon_fire(self.name.lower())
        except Exception:
            pass

        # Auto-Reload nach letztem Schuss
        if self.ammo == 0:
            self.start_reload()

        if self.name == "Rocket Launcher":
            return self._fire_rocket(px, py, angle, grid, map_w, map_h, enemies)

        hits = []
        for _ in range(self.pellets):
            pellet_angle = angle + (random.random() - 0.5) * self.spread
            pdx = math.cos(pellet_angle)
            pdy = math.sin(pellet_angle)
            # Nächsten Gegner entlang des Strahls finden
            closest_enemy = None
            closest_dist  = float('inf')
            for e in enemies:
                if hasattr(e, 'is_alive') and e.is_alive():
                    ed = _ray_circle_intersection(
                        px, py, pdx, pdy,
                        e.x, e.y, getattr(e, 'radius', 0.45)
                    )
                    if ed < closest_dist:
                        closest_dist  = ed
                        closest_enemy = e
            # Wandabstand tf2 rocket jump
            wall_dist, _, _, _, _ = rc.cast_ray(
                px, py, pellet_angle, grid, map_w, map_h,
                ray_dir_x=pdx, ray_dir_y=pdy
            )
            if wall_dist <= 0:
                wall_dist = float('inf')
            if (closest_enemy is not None
                    and closest_dist < wall_dist
                    and closest_dist <= self.range):
                closest_enemy.take_damage(self.damage)
                hits.append((closest_enemy, self.damage,
                              closest_enemy.x, closest_enemy.y))
        return hits

    def _fire_rocket(self, px, py, angle, grid, map_w, map_h, enemies):
        rdx = math.cos(angle)
        rdy = math.sin(angle)
        closest_enemy = None
        closest_dist = float('inf')
        for e in enemies:
            if hasattr(e, 'is_alive') and e.is_alive():
                ed = _ray_circle_intersection(
                    px, py, rdx, rdy,
                    e.x, e.y, getattr(e, 'radius', 0.45)
                )
                if ed < closest_dist:
                    closest_dist = ed
                    closest_enemy = e

        wall_dist, _, _, _, _ = rc.cast_ray(
            px, py, angle, grid, map_w, map_h,
            ray_dir_x=rdx, ray_dir_y=rdy
        )
        if wall_dist <= 0:
            wall_dist = float('inf')

        impact_dist = min(wall_dist, self.range)
        if closest_enemy is not None and closest_dist < impact_dist:
            impact_dist = closest_dist

        impact_x = px + rdx * impact_dist
        impact_y = py + rdy * impact_dist
        radius = 2.4
        max_damage = self.damage * 3
        hits = []

        for e in enemies:
            if not (hasattr(e, 'is_alive') and e.is_alive()):
                continue
            dist = math.hypot(e.x - impact_x, e.y - impact_y)
            if dist > radius:
                continue
            falloff = 1.0 - (dist / radius)
            damage = max(self.damage, int(max_damage * falloff))
            e.take_damage(damage)
            hits.append((e, damage, e.x, e.y))

        return {
            'type': 'rocket_explosion',
            'x': impact_x,
            'y': impact_y,
            'radius': radius,
            'hits': hits,
        }


def _ray_circle_intersection(px, py, rdx, rdy, ex, ey, radius):
    dx = ex - px; dy = ey - py
    t = dx * rdx + dy * rdy
    if t < 0:
        return float('inf')
    cx = px + t * rdx; cy = py + t * rdy
    dist_sq = (cx - ex)**2 + (cy - ey)**2
    if dist_sq <= radius * radius:
        chord_half = math.sqrt(max(0.0, radius*radius - dist_sq))
        return max(0.01, t - chord_half)
    return float('inf')


# ── Fabrik-Funktionen ──────────────────────────────────────────────────────
def make_pistol():
    return Weapon("Pistol",       damage=10, cooldown=0.28, range_=24.0,
                  mag_size=12,  reserve_ammo=60,  pellets=1, spread_deg=2.0)

def make_shotgun():
    return Weapon("Shotgun",      damage=5,  cooldown=0.90, range_=14.0,
                  mag_size=8,   reserve_ammo=32,  pellets=7, spread_deg=8.0)

def make_rifle():
    return Weapon("Rifle",        damage=8,  cooldown=0.18, range_=30.0,
                  mag_size=30,  reserve_ammo=90,  pellets=1, spread_deg=1.0)

def make_plasma():
    return Weapon("Plasma Rifle", damage=6,  cooldown=0.08, range_=18.0,
                  mag_size=40,  reserve_ammo=100, pellets=1, spread_deg=0.5)

def make_rocket():
    return Weapon("Rocket Launcher", damage=20, cooldown=0.50, range_=16.0,
                  mag_size=4,   reserve_ammo=16,  pellets=1, spread_deg=1.0)


# ══════════════════════════════════════════════════════════════════════
#  WAFFEN-SPRITE GENERAToren – Procedural gezeichnete Waffen-Grafiken
# ══════════════════════════════════════════════════════════════════════

_WEAPON_CACHE = {}


def _clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def _draw_pistol_surf(w, h):
    """Pistol: Kompakte Stahl-Pistole, klassisch."""
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Lauf (top-center)
    barrel_w, barrel_h = w // 10, h * 3 // 8
    pygame.draw.rect(surf, (55, 55, 62), (cx - barrel_w//2, 0, barrel_w, barrel_h))
    pygame.draw.rect(surf, (75, 75, 82), (cx - barrel_w//2 + 2, 0, barrel_w - 4, barrel_h // 3))
    # Mündung
    pygame.draw.rect(surf, (40, 40, 45), (cx - barrel_w//2 - 1, barrel_h - 4, barrel_w + 2, 6))
    # Griff
    grip_w, grip_h = w // 9, h * 3 // 8
    grip_x = cx - grip_w // 2
    grip_y = barrel_h - 4
    pygame.draw.polygon(surf, (35, 32, 30), [
        (grip_x, grip_y), (grip_x + grip_w, grip_y),
        (grip_x + grip_w + 6, grip_y + grip_h), (grip_x - 6, grip_y + grip_h)
    ])
    # Griff-Rillen
    for i in range(5):
        gy = grip_y + 8 + i * (grip_h // 6)
        pygame.draw.line(surf, (28, 26, 24), (grip_x + 3, gy), (grip_x + grip_w - 3, gy), 1)
    # Abzugsschutz
    trigger_x = cx
    trigger_y = grip_y + grip_h // 3
    pygame.draw.arc(surf, (60, 60, 65), (trigger_x - 12, trigger_y - 8, 24, 20),
                    math.radians(30), math.radians(150), 2)
    # Visier
    pygame.draw.circle(surf, (90, 90, 95), (cx, 2), 2)
    # Metallische Highlight-Kante
    pygame.draw.line(surf, (100, 100, 108), (cx - barrel_w//2 + 1, 1), (cx - barrel_w//2 + 1, barrel_h - 2), 1)
    return surf


def _draw_shotgun_surf(w, h):
    """Shotgun: massiver Doppelrohr-Bruchverschluss."""
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Doppelläufe
    barrel_h = h * 3 // 8
    for bx in (-w // 16, w // 16):
        bw = w // 14
        bx2 = cx + bx - bw // 2
        pygame.draw.rect(surf, (50, 50, 58), (bx2, 0, bw, barrel_h))
        pygame.draw.rect(surf, (68, 68, 75), (bx2 + 1, 0, bw // 3, barrel_h // 4))
        # Mündungsenden
        pygame.draw.rect(surf, (35, 35, 40), (bx2 - 1, barrel_h - 3, bw + 2, 5))
    # Bruchverschluss-Mittenteil
    receiver_h = h // 12
    receiver_y = barrel_h - receiver_h
    pygame.draw.rect(surf, (70, 65, 45), (cx - w//10, receiver_y, w//5, receiver_h))
    # Kolben
    stock_w, stock_h = w // 8, h * 3 // 8
    stock_x = cx - stock_w // 2
    stock_y = receiver_y + receiver_h - 4
    pygame.draw.polygon(surf, (70, 55, 30), [
        (stock_x, stock_y), (stock_x + stock_w, stock_y),
        (stock_x + stock_w + 10, stock_y + stock_h), (stock_x - 10, stock_y + stock_h)
    ])
    # Kolben-Lederstruktur
    for i in range(6):
        sy = stock_y + 8 + i * (stock_h // 7)
        pygame.draw.line(surf, (55, 42, 22), (stock_x + 4, sy), (stock_x + stock_w - 4, sy), 1)
    # Abzug
    trigger_y = stock_y + stock_h // 4
    pygame.draw.circle(surf, (45, 45, 50), (cx, trigger_y), 3)
    return surf


def _draw_rifle_surf(w, h):
    """Rifle: Modernes Sturmgewehr mit Magazinkurve."""
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Lauf mit Schaft-Übergang
    barrel_h = h * 3 // 8
    barrel_w = w // 12
    bx = cx - barrel_w // 2
    pygame.draw.rect(surf, (50, 52, 58), (bx, 0, barrel_w, barrel_h))
    # Lauf-Highlights
    pygame.draw.line(surf, (72, 75, 82), (bx + 1, 1), (bx + 1, barrel_h // 3), 1)
    # Vorderteil / Handguard
    guard_y = barrel_h - 2
    guard_h = h // 10
    pygame.draw.rect(surf, (45, 48, 52), (cx - w//14, guard_y, w//7, guard_h))
    # Kühlrippen
    for i in range(4):
        ry = guard_y + 3 + i * (guard_h // 5)
        pygame.draw.line(surf, (38, 40, 44), (cx - w//14 + 2, ry), (cx + w//14 - 2, ry), 1)
    # Magazin (kurvt nach vorne)
    mag_y = guard_y + guard_h
    mag_w, mag_h = w // 18, h // 7
    mag_x = cx - mag_w // 2 - 3
    pygame.draw.polygon(surf, (40, 42, 48), [
        (mag_x, mag_y), (mag_x + mag_w, mag_y),
        (mag_x + mag_w + 4, mag_y + mag_h), (mag_x - 2, mag_y + mag_h)
    ])
    # Magazin-Fenster
    pygame.draw.rect(surf, (30, 31, 35), (mag_x + 3, mag_y + 4, mag_w - 6, mag_h // 3))
    # Griff / Schulterstück
    grip_y = mag_y + mag_h
    grip_w, grip_h = w // 10, h * 3 // 10
    pygame.draw.polygon(surf, (42, 40, 38), [
        (cx - grip_w//2, grip_y), (cx + grip_w//2, grip_y),
        (cx + grip_w//2 + 6, grip_y + grip_h), (cx - grip_w//2 - 6, grip_y + grip_h)
    ])
    # Visier-Kranz oben
    pygame.draw.rect(surf, (50, 52, 58), (cx - 3, -4, 6, 8))
    pygame.draw.circle(surf, (65, 68, 75), (cx, -1), 4)
    return surf


def _draw_plasma_surf(w, h):
    """Plasma: Futuristische Waffe mit Energiebogen und Magnetron."""
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Hauptkörper (geschwungen)
    body_h = h * 3 // 10
    body_y = h // 6
    pygame.draw.ellipse(surf, (50, 70, 85), (cx - w//8, body_y, w//4, body_h))
    # Energie-Kern im Körper (pulsierend durch Farbverlauf)
    core_r = w // 16
    pygame.draw.circle(surf, (0, 180, 255), (cx, body_y + body_h // 2), core_r)
    pygame.draw.circle(surf, (100, 230, 255), (cx, body_y + body_h // 2), core_r // 2)
    # Energielitze links/rechts vom Kern
    for sign in (-1, 1):
        ex = cx + sign * w // 12
        pygame.draw.arc(surf, (0, 150, 220),
                        (ex - 8, body_y + 4, 16, body_h - 8),
                        math.radians(sign * 60), math.radians(180 - sign * 60), 2)
    # Lauf-Bögen (zwei gekreuzte Rohre)
    for i, angle in enumerate([-0.35, 0.35]):
        end_x = cx + int(math.sin(angle) * w // 5)
        top_y = -h // 6
        pygame.draw.line(surf, (45, 60, 72), (cx + (-1 if i == 0 else 1) * w//16, body_y),
                        (end_x, top_y), max(3, w // 28))
        # Energie-Glow am Laufende
        glow_r = int(w / 30 + 4 * math.sin(i))
        pygame.draw.circle(surf, (0, 200, 255), (end_x, top_y + 4), glow_r)
    # Griff
    grip_h = h * 3 // 12
    grip_w = w // 12
    pygame.draw.polygon(surf, (35, 48, 60), [
        (cx - grip_w//2, body_y + body_h),
        (cx + grip_w//2, body_y + body_h),
        (cx + grip_w//2 + 4, body_y + body_h + grip_h),
        (cx - grip_w//2 - 4, body_y + body_h + grip_h)
    ])
    # Energiespeicher unten
    pygame.draw.ellipse(surf, (30, 45, 55), (cx - w//16, body_y + body_h + grip_h - 4, w//8, h // 12))
    return surf


def _draw_rocket_surf(w, h):
    """Rocket Launcher: Massiver Schulterwerfer mit sichtbarer Rakete."""
    cx = w // 2
    surf = pygame.Surface((w, h), pygame.SRCALPHA)
    # Hauptrohr (zylindrisch, dick)
    barrel_h = h * 3 // 10
    barrel_w = w // 9
    barrel_y = h // 8
    pygame.draw.rect(surf, (45, 48, 55), (cx - barrel_w//2, barrel_y, barrel_w, h * 3 // 12))
    # Rohr-Highlights
    pygame.draw.line(surf, (65, 70, 78), (cx - barrel_w//2 + 2, barrel_y + 1),
                    (cx - barrel_w//2 + 2, barrel_y + h * 3 // 24), 1)
    # Mündungstrichter (trichterförmiger Auslass)
    muzzle_w = barrel_w * 3 // 2
    muzzle_h = h // 15
    pygame.draw.polygon(surf, (40, 42, 48), [
        (cx - barrel_w//2, barrel_y - 2),
        (cx + barrel_w//2, barrel_y - 2),
        (cx + muzzle_w//2, barrel_y - 2 - muzzle_h),
        (cx - muzzle_w//2, barrel_y - 2 - muzzle_h)
    ])
    # Rakete im Rohr (sichtbar, leuchtend orange Spitze)
    rocket_x = cx
    rocket_y = barrel_y + h * 3 // 30
    pygame.draw.rect(surf, (180, 120, 40), (rocket_x - 3, rocket_y, 6, h // 5))
    # Raketen-Spitze (leuchtend)
    pygame.draw.circle(surf, (255, 150, 30), (rocket_x, rocket_y + h // 8), 4)
    pygame.draw.circle(surf, (255, 200, 60), (rocket_x, rocket_y + h // 8), 2)
    # Schulterpolster
    stock_w = w // 7
    stock_h = h * 3 // 12
    pygame.draw.ellipse(surf, (38, 40, 45), (cx - stock_w//2, barrel_y + h * 3 // 10, stock_w, stock_h))
    # Schulter-Polster-Textur
    for i in range(3):
        sy = barrel_y + h * 3 // 10 + 4 + i * (stock_h // 4)
        pygame.draw.line(surf, (32, 34, 38), (cx - stock_w//2 + 4, sy),
                        (cx + stock_w//2 - 4, sy), 1)
    # sights
    sight_y = barrel_y - 2 - muzzle_h
    pygame.draw.rect(surf, (50, 52, 60), (cx - 2, sight_y - 8, 4, 10))
    pygame.draw.circle(surf, (60, 65, 70), (cx, sight_y - 9), 3)
    return surf


def make_weapon_sprite(weapon_name, base_w=320):
    """Prozeduraler Waffen-Sprite. Cache-basiert für Performance."""
    if not hasattr(make_weapon_sprite, '_cache'):
        make_weapon_sprite._cache = {}

    cache_key = (weapon_name, base_w)
    if cache_key in make_weapon_sprite._cache:
        return make_weapon_sprite._cache[cache_key]

    h = int(base_w * 3 // 4)

    draw_map = {
        "Pistol":         _draw_pistol_surf,
        "Shotgun":        _draw_shotgun_surf,
        "Rifle":          _draw_rifle_surf,
        "Plasma Rifle":   _draw_plasma_surf,
        "Rocket Launcher": _draw_rocket_surf,
    }

    draw_fn = draw_map.get(weapon_name, _draw_pistol_surf)
    sprite = draw_fn(base_w, h)
    make_weapon_sprite._cache[cache_key] = sprite
    return sprite

