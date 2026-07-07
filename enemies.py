"""
enemies.py – Gegner-Klassen und Level-Spawning.
Ursprüngliche Gegner + neue für Space, Ice, Cyber.
"""
import math
try:
    import doom_clone.sounds as sounds
except ModuleNotFoundError:
    import sounds


class Enemy:
    def __init__(self, x, y, health=10, radius=0.45, speed=0.55,
                 attack_cooldown=1.0, damage=10, enemy_type="Imp",
                 ranged=False, ranged_range=8.0):
        self.x = x
        self.y = y
        self.health = health
        self.max_health = health
        self.radius = radius
        self.alive = True
        self.sprite = None
        self.speed = speed
        self.attack_cooldown = attack_cooldown
        self.last_attack = -999.0
        self.damage = damage
        self.enemy_type = enemy_type
        self.ranged = ranged
        self.ranged_range = ranged_range
        self._roar_played = False
        self.staggered = False

    def take_damage(self, amount):
        if not self.alive:
            return
        self.health -= amount
        is_boss = self.enemy_type in ("CyberDemon", "SpaceBoss", "FrostBoss", "CyberBoss")
        try:
            sounds.play_enemy_hurt(is_boss=is_boss)
        except Exception:
            pass
        if self.health <= 0:
            self.alive = False
            self.staggered = False
        elif self.health <= self.max_health * 0.25:
            self.staggered = True

    def is_alive(self):
        return self.alive

    def update(self, player_x, player_y, dt, grid, map_w, map_h):
        if not self.alive:
            return
        dx = player_x - self.x
        dy = player_y - self.y
        dist = math.hypot(dx, dy)
        if dist <= 0:
            return
        min_dist = 1.1 if not self.ranged else max(self.ranged_range * 0.6, 2.0)
        if dist > min_dist:
            move_dx = (dx / dist) * self.speed * dt
            move_dy = (dy / dist) * self.speed * dt
            self._try_move(move_dx, move_dy, grid, map_w, map_h)
        elif dist < min_dist * 0.7 and not self.ranged:
            move_dx = -(dx / dist) * self.speed * dt
            move_dy = -(dy / dist) * self.speed * dt
            self._try_move(move_dx, move_dy, grid, map_w, map_h)
        if self.sprite:
            self.sprite.x = self.x
            self.sprite.y = self.y

    def _try_move(self, move_dx, move_dy, grid, map_w, map_h):
        new_x = self.x + move_dx
        new_y = self.y + move_dy
        ix, iy = int(new_x), int(self.y)
        if 0 <= ix < map_w and 0 <= iy < map_h and grid[iy][ix] == 0:
            self.x = new_x
        ix2, iy2 = int(self.x), int(new_y)
        if 0 <= ix2 < map_w and 0 <= iy2 < map_h and grid[iy2][ix2] == 0:
            self.y = new_y


class BossEnemy(Enemy):
    """Generischer Mehphasen-Boss."""
    PHASE_THRESHOLDS = [0.66, 0.33]

    def __init__(self, x, y, health=400, speed=0.9, attack_cooldown=0.7,
                 damage=30, enemy_type="CyberDemon"):
        super().__init__(x, y, health=health, radius=0.7, speed=speed,
                         attack_cooldown=attack_cooldown, damage=damage,
                         enemy_type=enemy_type, ranged=True, ranged_range=12.0)
        self.phase = 1
        self.base_speed = speed

    def take_damage(self, amount):
        if not self.alive:
            return
        if self.phase == 1 and self.health > self.max_health * 0.66:
            amount = max(1, amount // 2)
        super().take_damage(amount)
        ratio = self.health / self.max_health if self.max_health > 0 else 0
        if ratio < 0.33:
            self.phase = 3
            self.speed = self.base_speed * 1.6
            self.attack_cooldown = max(0.3, self.attack_cooldown - 0.2)
        elif ratio < 0.66:
            self.phase = 2
            self.speed = self.base_speed * 1.2
            self.attack_cooldown = max(0.4, self.attack_cooldown - 0.1)

    def update(self, player_x, player_y, dt, grid, map_w, map_h):
        if not self.alive:
            return
        if not self._roar_played:
            self._roar_played = True
            try:
                sounds.play_boss_roar()
            except Exception:
                pass
        super().update(player_x, player_y, dt, grid, map_w, map_h)


def _safe_pos(gx, gy, grid, map_h, map_w, margin=0.55):
    candidates = [(gx, gy)]
    for drow in range(-2, 3):
        for dcol in range(-2, 3):
            candidates.append((gx + dcol, gy + drow))
    for cx, cy in candidates:
        if 1 <= cx < map_w - 1 and 1 <= cy < map_h - 1:
            if grid[cy][cx] == 0:
                return cx + 0.5, cy + 0.5
    return None


def _place_enemies(specs, grid):
    map_h = len(grid)
    map_w = len(grid[0]) if grid else 0
    result = []
    for (gx, gy, kwargs) in specs:
        pos = _safe_pos(gx, gy, grid, map_h, map_w)
        if pos is None:
            continue
        x, y = pos
        etype = kwargs.get('enemy_type', 'Imp')
        boss_types = ("CyberDemon", "SpaceBoss", "FrostBoss", "CyberBoss")
        if etype in boss_types:
            boss_kwargs = {k: v for k, v in kwargs.items() if k != 'enemy_type'}
            e = BossEnemy(x, y, enemy_type=etype, **boss_kwargs)
        else:
            e = Enemy(x, y, **kwargs)
        result.append(e)
    return result


# ─────────────────────────────────────────────────────────────────────────────
#  SPAWN-TABELLEN – Original (0-9) + Neue Welten (10-21)
# ─────────────────────────────────────────────────────────────────────────────

def spawn_enemies(level_index, grid=None):
    if grid is None:
        return []

    # ── Original Hell-Welt (0-9) ────────────────────────────────────────────
    if level_index == 0:
        specs = [
            (5, 4, dict(health=14, speed=1.0, attack_cooldown=1.3, damage=10, enemy_type="Imp")),
            (9, 5, dict(health=14, speed=1.0, attack_cooldown=1.3, damage=10, enemy_type="Imp")),
            (13,4, dict(health=18, speed=0.8, attack_cooldown=1.4, damage=12, enemy_type="Demon")),
        ]
    elif level_index == 1:
        specs = [
            (4, 3, dict(health=14, speed=1.1, attack_cooldown=1.2, damage=10, enemy_type="Imp")),
            (8, 5, dict(health=18, speed=0.9, attack_cooldown=1.4, damage=12, enemy_type="Demon")),
            (12,4, dict(health=20, speed=0.8, attack_cooldown=1.1, damage=14, enemy_type="Pinky")),
            (6, 7, dict(health=16, speed=1.0, attack_cooldown=1.2, damage=10, enemy_type="Imp")),
        ]
    elif level_index == 2:
        specs = [
            (4, 3, dict(health=18, speed=1.0, attack_cooldown=1.2, damage=10, enemy_type="Imp")),
            (8, 5, dict(health=22, speed=0.9, attack_cooldown=1.3, damage=12, enemy_type="Demon")),
            (12,4, dict(health=24, speed=0.85,attack_cooldown=1.2, damage=14, enemy_type="Pinky")),
            (6, 7, dict(health=20, speed=1.0, attack_cooldown=1.1, damage=12, enemy_type="Imp",
                        ranged=True, ranged_range=7.0)),
        ]
    elif level_index == 3:
        specs = [
            (4, 3, dict(health=25, speed=1.1, attack_cooldown=1.1, damage=12, enemy_type="Demon")),
            (8, 4, dict(health=30, speed=0.9, attack_cooldown=1.0, damage=16, enemy_type="Baron")),
            (12,5, dict(health=20, speed=1.2, attack_cooldown=1.0, damage=10, enemy_type="Cacodemon",
                        ranged=True, ranged_range=8.0)),
            (5, 7, dict(health=22, speed=1.0, attack_cooldown=1.2, damage=14, enemy_type="Imp")),
            (10,7, dict(health=22, speed=1.0, attack_cooldown=1.2, damage=14, enemy_type="Pinky")),
        ]
    elif level_index == 4:
        specs = [
            (4, 3, dict(health=28, speed=1.1, attack_cooldown=1.0, damage=14, enemy_type="Cacodemon",
                        ranged=True, ranged_range=8.0)),
            (8, 4, dict(health=35, speed=0.9, attack_cooldown=1.0, damage=18, enemy_type="Baron")),
            (12,5, dict(health=30, speed=1.0, attack_cooldown=0.9, damage=16, enemy_type="Revenant",
                        ranged=True, ranged_range=9.0)),
            (5, 7, dict(health=25, speed=1.1, attack_cooldown=1.1, damage=14, enemy_type="Demon")),
            (10,7, dict(health=25, speed=1.1, attack_cooldown=1.1, damage=14, enemy_type="Pinky")),
            (7, 2, dict(health=20, speed=1.3, attack_cooldown=1.0, damage=12, enemy_type="Imp")),
        ]
    elif level_index == 5:
        specs = [
            (4, 3, dict(health=32, speed=1.0, attack_cooldown=0.9, damage=16, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
            (8, 4, dict(health=40, speed=0.85,attack_cooldown=0.9, damage=20, enemy_type="Mancubus",
                        ranged=True, ranged_range=8.0)),
            (12,5, dict(health=35, speed=0.9, attack_cooldown=1.0, damage=18, enemy_type="Baron")),
            (5, 7, dict(health=28, speed=1.1, attack_cooldown=1.0, damage=14, enemy_type="Cacodemon",
                        ranged=True, ranged_range=8.0)),
            (10,7, dict(health=30, speed=1.0, attack_cooldown=0.9, damage=16, enemy_type="Demon")),
            (7, 2, dict(health=25, speed=1.2, attack_cooldown=1.0, damage=14, enemy_type="Pinky")),
        ]
    elif level_index == 6:
        specs = [
            (4, 3, dict(health=38, speed=1.0, attack_cooldown=0.8, damage=18, enemy_type="Mancubus",
                        ranged=True, ranged_range=9.0)),
            (8, 4, dict(health=45, speed=0.8, attack_cooldown=0.8, damage=22, enemy_type="Baron")),
            (12,5, dict(health=35, speed=1.1, attack_cooldown=0.9, damage=18, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
            (5, 7, dict(health=30, speed=1.2, attack_cooldown=0.9, damage=16, enemy_type="Cacodemon",
                        ranged=True, ranged_range=8.0)),
            (10,7, dict(health=35, speed=1.0, attack_cooldown=0.8, damage=18, enemy_type="Mancubus",
                        ranged=True, ranged_range=9.0)),
            (7, 2, dict(health=30, speed=1.1, attack_cooldown=0.9, damage=16, enemy_type="Demon")),
            (3, 5, dict(health=20, speed=1.4, attack_cooldown=0.8, damage=14, enemy_type="Imp")),
        ]
    elif level_index == 7:
        specs = [
            (4, 3, dict(health=40, speed=1.1, attack_cooldown=0.7, damage=20, enemy_type="ArchVile",
                        ranged=True, ranged_range=12.0)),
            (8, 4, dict(health=50, speed=0.8, attack_cooldown=0.8, damage=24, enemy_type="Baron")),
            (12,5, dict(health=42, speed=1.0, attack_cooldown=0.7, damage=20, enemy_type="Mancubus",
                        ranged=True, ranged_range=9.0)),
            (5, 7, dict(health=38, speed=1.1, attack_cooldown=0.8, damage=18, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
            (10,7, dict(health=38, speed=1.1, attack_cooldown=0.8, damage=18, enemy_type="Cacodemon",
                        ranged=True, ranged_range=8.0)),
            (7, 2, dict(health=32, speed=1.2, attack_cooldown=0.8, damage=16, enemy_type="Pinky")),
            (3, 5, dict(health=28, speed=1.3, attack_cooldown=0.8, damage=16, enemy_type="Demon")),
        ]
    elif level_index == 8:
        specs = [
            (4, 3, dict(health=45, speed=1.1, attack_cooldown=0.6, damage=22, enemy_type="ArchVile",
                        ranged=True, ranged_range=12.0)),
            (8, 4, dict(health=55, speed=0.85,attack_cooldown=0.7, damage=26, enemy_type="Baron")),
            (12,5, dict(health=50, speed=1.0, attack_cooldown=0.6, damage=22, enemy_type="Mancubus",
                        ranged=True, ranged_range=10.0)),
            (5, 7, dict(health=42, speed=1.2, attack_cooldown=0.7, damage=20, enemy_type="ArchVile",
                        ranged=True, ranged_range=12.0)),
            (10,7, dict(health=45, speed=1.0, attack_cooldown=0.7, damage=20, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
            (7, 2, dict(health=40, speed=1.2, attack_cooldown=0.7, damage=18, enemy_type="Cacodemon",
                        ranged=True, ranged_range=9.0)),
            (3, 5, dict(health=35, speed=1.3, attack_cooldown=0.7, damage=18, enemy_type="Baron")),
            (11,3, dict(health=30, speed=1.4, attack_cooldown=0.7, damage=16, enemy_type="Pinky")),
        ]
    elif level_index == 9:
        specs = [
            (9, 6, dict(enemy_type="CyberDemon", health=400, speed=0.9, attack_cooldown=0.7, damage=30)),
            (4, 3, dict(health=30, speed=1.1, attack_cooldown=0.8, damage=18, enemy_type="Baron")),
            (14,3, dict(health=30, speed=1.1, attack_cooldown=0.8, damage=18, enemy_type="Baron")),
            (4, 9, dict(health=25, speed=1.2, attack_cooldown=0.8, damage=16, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
            (14,9, dict(health=25, speed=1.2, attack_cooldown=0.8, damage=16, enemy_type="Revenant",
                        ranged=True, ranged_range=10.0)),
        ]

    # ── WELT 2: WELTALL-STATION (Level 10-13) ──────────────────────────────
    # Neue Gegnertypen: Drone (schnell, schwach), Android (mittel), HAL (Fernkampf),
    #                   Sentinel (langsam, stark), Commander (Boss-Miniboss)
    elif level_index == 10:   # Space: Andockschleuse
        specs = [
            (5, 4, dict(health=16, speed=1.4, attack_cooldown=1.0, damage=10, enemy_type="Drone")),
            (9, 5, dict(health=16, speed=1.4, attack_cooldown=1.0, damage=10, enemy_type="Drone")),
            (13,4, dict(health=22, speed=1.0, attack_cooldown=1.2, damage=14, enemy_type="Android")),
            (7, 7, dict(health=20, speed=1.1, attack_cooldown=1.1, damage=12, enemy_type="Drone")),
        ]
    elif level_index == 11:   # Space: Reaktorraum
        specs = [
            (4, 3, dict(health=20, speed=1.3, attack_cooldown=0.9, damage=12, enemy_type="Drone")),
            (8, 4, dict(health=28, speed=1.0, attack_cooldown=1.0, damage=16, enemy_type="Android")),
            (12,5, dict(health=25, speed=0.8, attack_cooldown=0.8, damage=18, enemy_type="HAL",
                        ranged=True, ranged_range=10.0)),
            (5, 7, dict(health=20, speed=1.5, attack_cooldown=0.9, damage=12, enemy_type="Drone")),
            (10,7, dict(health=25, speed=1.1, attack_cooldown=1.0, damage=14, enemy_type="Android")),
        ]
    elif level_index == 12:   # Space: Kommandozentrale
        specs = [
            (4, 3, dict(health=30, speed=1.0, attack_cooldown=0.8, damage=16, enemy_type="HAL",
                        ranged=True, ranged_range=11.0)),
            (8, 4, dict(health=38, speed=0.85,attack_cooldown=0.9, damage=20, enemy_type="Sentinel")),
            (12,5, dict(health=28, speed=1.2, attack_cooldown=0.9, damage=14, enemy_type="Android")),
            (6, 7, dict(health=25, speed=1.4, attack_cooldown=0.9, damage=12, enemy_type="Drone")),
            (14,7, dict(health=32, speed=0.9, attack_cooldown=0.8, damage=18, enemy_type="HAL",
                        ranged=True, ranged_range=10.0)),
            (9, 2, dict(health=30, speed=1.1, attack_cooldown=0.9, damage=16, enemy_type="Android")),
        ]
    elif level_index == 13:   # Space: BOSS – Omega-Commander
        specs = [
            (9, 5, dict(enemy_type="SpaceBoss", health=350, speed=0.85, attack_cooldown=0.65, damage=28)),
            (4, 3, dict(health=32, speed=1.1, attack_cooldown=0.9, damage=16, enemy_type="Sentinel")),
            (14,3, dict(health=32, speed=1.1, attack_cooldown=0.9, damage=16, enemy_type="Sentinel")),
            (4, 8, dict(health=28, speed=1.3, attack_cooldown=0.9, damage=14, enemy_type="HAL",
                        ranged=True, ranged_range=10.0)),
            (14,8, dict(health=28, speed=1.3, attack_cooldown=0.9, damage=14, enemy_type="HAL",
                        ranged=True, ranged_range=10.0)),
        ]

    # ── WELT 3: EISWELT (Level 14-17) ─────────────────────────────────────
    # Neue Gegnertypen: IceSoldier (langsam, stark), SnowWolf (schnell, schwach),
    #                   Glacier (Fernkampf), Yeti (Boss-Miniboss), FrostBoss (Boss)
    elif level_index == 14:   # Ice: Eingefrorene Forschungsstation
        specs = [
            (5, 4, dict(health=18, speed=0.9, attack_cooldown=1.2, damage=14, enemy_type="IceSoldier")),
            (9, 5, dict(health=14, speed=1.5, attack_cooldown=1.0, damage=10, enemy_type="SnowWolf")),
            (13,4, dict(health=14, speed=1.5, attack_cooldown=1.0, damage=10, enemy_type="SnowWolf")),
            (7, 7, dict(health=18, speed=0.9, attack_cooldown=1.2, damage=14, enemy_type="IceSoldier")),
        ]
    elif level_index == 15:   # Ice: Gletscherhöhle
        specs = [
            (4, 3, dict(health=22, speed=0.85,attack_cooldown=1.1, damage=16, enemy_type="IceSoldier")),
            (8, 4, dict(health=16, speed=1.6, attack_cooldown=0.9, damage=12, enemy_type="SnowWolf")),
            (12,5, dict(health=20, speed=0.7, attack_cooldown=0.9, damage=18, enemy_type="Glacier",
                        ranged=True, ranged_range=10.0)),
            (5, 7, dict(health=14, speed=1.6, attack_cooldown=0.9, damage=12, enemy_type="SnowWolf")),
            (10,7, dict(health=22, speed=0.85,attack_cooldown=1.1, damage=16, enemy_type="IceSoldier")),
        ]
    elif level_index == 16:   # Ice: Tempel des ewigen Frosts
        specs = [
            (4, 3, dict(health=28, speed=0.8, attack_cooldown=1.0, damage=18, enemy_type="Glacier",
                        ranged=True, ranged_range=11.0)),
            (8, 4, dict(health=35, speed=0.75,attack_cooldown=1.0, damage=22, enemy_type="Yeti")),
            (12,5, dict(health=24, speed=0.9, attack_cooldown=1.0, damage=16, enemy_type="IceSoldier")),
            (6, 7, dict(health=18, speed=1.7, attack_cooldown=0.9, damage=12, enemy_type="SnowWolf")),
            (14,7, dict(health=30, speed=0.7, attack_cooldown=0.9, damage=20, enemy_type="Glacier",
                        ranged=True, ranged_range=10.0)),
            (9, 2, dict(health=35, speed=0.75,attack_cooldown=1.0, damage=22, enemy_type="Yeti")),
        ]
    elif level_index == 17:   # Ice: BOSS – Frostkönigin
        specs = [
            (9, 5, dict(enemy_type="FrostBoss", health=380, speed=0.75, attack_cooldown=0.7, damage=26)),
            (4, 3, dict(health=35, speed=0.8, attack_cooldown=1.0, damage=20, enemy_type="Yeti")),
            (14,3, dict(health=35, speed=0.8, attack_cooldown=1.0, damage=20, enemy_type="Yeti")),
            (4, 8, dict(health=28, speed=0.7, attack_cooldown=0.9, damage=18, enemy_type="Glacier",
                        ranged=True, ranged_range=11.0)),
            (14,8, dict(health=28, speed=0.7, attack_cooldown=0.9, damage=18, enemy_type="Glacier",
                        ranged=True, ranged_range=11.0)),
            (7, 1, dict(health=20, speed=1.6, attack_cooldown=0.9, damage=14, enemy_type="SnowWolf")),
        ]

    # ── WELT 4: CYBER-DIMENSION (Level 18-21) ─────────────────────────────
    # Neue Gegnertypen: Glitch (zufällige Bewegung), DataWraith (sehr schnell),
    #                   Compiler (Fernkampf), NullEntity (stark, langsam), CyberBoss (Boss)
    elif level_index == 18:   # Cyber: Datenebene
        specs = [
            (5, 4, dict(health=18, speed=1.8, attack_cooldown=0.9, damage=12, enemy_type="DataWraith")),
            (9, 5, dict(health=20, speed=1.0, attack_cooldown=1.1, damage=16, enemy_type="Glitch")),
            (13,4, dict(health=18, speed=1.8, attack_cooldown=0.9, damage=12, enemy_type="DataWraith")),
            (7, 7, dict(health=20, speed=1.0, attack_cooldown=1.1, damage=16, enemy_type="Glitch")),
        ]
    elif level_index == 19:   # Cyber: Firewall-Labyrinth
        specs = [
            (4, 3, dict(health=22, speed=1.7, attack_cooldown=0.8, damage=14, enemy_type="DataWraith")),
            (8, 4, dict(health=26, speed=0.9, attack_cooldown=1.0, damage=18, enemy_type="Glitch")),
            (12,5, dict(health=24, speed=0.7, attack_cooldown=0.8, damage=20, enemy_type="Compiler",
                        ranged=True, ranged_range=11.0)),
            (5, 7, dict(health=22, speed=1.7, attack_cooldown=0.8, damage=14, enemy_type="DataWraith")),
            (10,7, dict(health=26, speed=0.9, attack_cooldown=1.0, damage=18, enemy_type="Glitch")),
        ]
    elif level_index == 20:   # Cyber: Kernel-Kern
        specs = [
            (4, 3, dict(health=32, speed=0.7, attack_cooldown=0.8, damage=22, enemy_type="Compiler",
                        ranged=True, ranged_range=12.0)),
            (8, 4, dict(health=42, speed=0.65,attack_cooldown=0.9, damage=26, enemy_type="NullEntity")),
            (12,5, dict(health=28, speed=1.0, attack_cooldown=0.9, damage=18, enemy_type="Glitch")),
            (6, 7, dict(health=22, speed=1.8, attack_cooldown=0.8, damage=14, enemy_type="DataWraith")),
            (14,7, dict(health=32, speed=0.7, attack_cooldown=0.8, damage=22, enemy_type="Compiler",
                        ranged=True, ranged_range=11.0)),
            (9, 2, dict(health=42, speed=0.65,attack_cooldown=0.9, damage=26, enemy_type="NullEntity")),
        ]
    elif level_index == 21:   # Cyber: BOSS – Der Göttliche Algorithmus
        specs = [
            (9, 5, dict(enemy_type="CyberBoss", health=500, speed=0.8, attack_cooldown=0.5, damage=35)),
            (4, 3, dict(health=40, speed=0.7, attack_cooldown=0.9, damage=24, enemy_type="NullEntity")),
            (14,3, dict(health=40, speed=0.7, attack_cooldown=0.9, damage=24, enemy_type="NullEntity")),
            (4, 8, dict(health=30, speed=0.75,attack_cooldown=0.8, damage=20, enemy_type="Compiler",
                        ranged=True, ranged_range=12.0)),
            (14,8, dict(health=30, speed=0.75,attack_cooldown=0.8, damage=20, enemy_type="Compiler",
                        ranged=True, ranged_range=12.0)),
            (7, 1, dict(health=24, speed=1.9, attack_cooldown=0.8, damage=16, enemy_type="DataWraith")),
            (11,1, dict(health=24, speed=1.9, attack_cooldown=0.8, damage=16, enemy_type="DataWraith")),
        ]
    else:
        specs = []

    return _place_enemies(specs, grid)
