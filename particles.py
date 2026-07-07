"""
particles.py – Welt-spezifische Partikeleffekte für Atmosphäre.
Hölle: aufsteigende Funken | Space: Sterne | Eis: Schneefall | Cyber: digitale Pixel
"""
import math
import random
import pygame


class Particle:
    __slots__ = ('x', 'y', 'vx', 'vy', 'color', 'life', 'max_life', 'size', 'active')

    def __init__(self):
        self.x = self.y = self.vx = self.vy = 0.0
        self.color = (255, 255, 255)
        self.life = self.max_life = 0.0
        self.size = 2
        self.active = False

    def reset(self, x, y, vx, vy, color, life, size=2):
        self.x = x; self.y = y
        self.vx = vx; self.vy = vy
        self.color = color
        self.life = self.max_life = life
        self.size = max(1, int(size))
        self.active = True

    def update(self, dt):
        if not self.active:
            return
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        if self.life <= 0:
            self.active = False


class ParticleSystem:
    """Pooling-basiertes Partikelsystem pro Welt."""

    # Emission rates (Particles pro Sekunde)
    EMIT_RATES = {'hell': 50, 'space': 25, 'ice': 40, 'cyber': 30}
    MAX_PARTICLES = 400

    def __init__(self, world_key='hell', width=1280, height=960):
        self.world_key = world_key
        self.width = width
        self.height = height
        self.particles = [Particle() for _ in range(self.MAX_PARTICLES)]
        self.next_idx = 0
        self.rng = random.Random(42)

    def emit(self, dt):
        rate = self.EMIT_RATES.get(self.world_key, 30)
        count = int(rate * dt)
        for _ in range(count):
            p = self.particles[self.next_idx]
            self.next_idx = (self.next_idx + 1) % self.MAX_PARTICLES

            wkey = self.world_key
            if wkey == 'hell':
                # Aufsteigende Funken aus dem Boden
                px = self.rng.uniform(0, self.width)
                py = self.height * 0.5 + self.rng.uniform(0, self.height * 0.5)
                vx = self.rng.uniform(-15, 15)
                vy = self.rng.uniform(-80, -40)
                rr = self.rng.randint(200, 255)
                gg = self.rng.randint(60, 150)
                bb = 0
                p.reset(px, py, vx, vy, (rr, gg, bb), self.rng.uniform(1.0, 3.0), self.rng.uniform(2, 4))

            elif wkey == 'space':
                # Sterne am Himmel (statisch bis leicht treibend)
                px = self.rng.uniform(0, self.width)
                py = self.rng.uniform(0, self.height * 0.55)
                vx = self.rng.uniform(-1, 1)
                vy = self.rng.uniform(-0.5, 0.5)
                b = self.rng.randint(120, 255)
                p.reset(px, py, vx, vy, (b, b, min(255, b + 5)), self.rng.uniform(8.0, 25.0), self.rng.choice([1, 2]))

            elif wkey == 'ice':
                # Schneefall von oben mit sinusförmiger X-Bewegung
                px = self.rng.uniform(0, self.width)
                py = -8
                vx = self.rng.uniform(-5, 5)
                vy = self.rng.uniform(25, 55)
                snowiness = self.rng.random()
                if snowiness < 0.3:
                    p.reset(px, py, vx, vy, (255, 255, 255), self.rng.uniform(5.0, 9.0), 3)
                else:
                    p.reset(px, py, vx, vy, (210 + self.rng.randint(0, 30), 220 + self.rng.randint(0, 25), 245), self.rng.uniform(3.0, 7.0), self.rng.choice([2, 3]))

            elif wkey == 'cyber':
                # Digitale Teilchen (grün/cyan horizontal scrollend)
                px = self.rng.uniform(-20, self.width + 20)
                py = self.rng.uniform(0, self.height * 0.85)
                dir_sign = self.rng.choice([-1, 1])
                vx = self.rng.uniform(30, 80) * dir_sign
                vy = self.rng.uniform(-10, 10)
                g = self.rng.randint(180, 255)
                b = self.rng.randint(60, 180)
                p.reset(px, py, vx, vy, (0, g, b), self.rng.uniform(0.3, 0.9), self.rng.choice([1, 2]))

    def update(self, dt):
        for p in self.particles:
            if not p.active:
                continue
            # Sinusförmige X-Bewegung für Eis-Schnee
            if self.world_key == 'ice' and p.max_life > 3.0:
                p.vx += math.sin(p.y * 0.05) * 0.3 * dt
            p.update(dt)

    def render(self, screen):
        for p in self.particles:
            if not p.active:
                continue
            alpha_ratio = min(1.0, p.life / (p.max_life * 0.25)) if p.max_life > 0 else 0
            r, g, b = p.color
            fr = _clamp(int(r * alpha_ratio))
            fg = _clamp(int(g * alpha_ratio))
            fb = _clamp(int(b * alpha_ratio))
            sz = max(1, p.size)

            if self.world_key == 'space' and sz <= 2:
                pygame.draw.circle(screen, (fr + 40, fg + 40, fb + 40), (int(p.x), int(p.y)), sz)
            else:
                rect = pygame.Rect(int(p.x - sz), int(p.y - sz), sz * 2 + 1, sz * 2 + 1)
                pygame.draw.rect(screen, (fr, fg, fb), rect)


def _clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))
