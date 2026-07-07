"""
gfx_utils.py – Hilfsfunktionen für verbesserte Grafik.
Gradient-Bars, abgerundete Rechtecke, Glow-Effekte.
"""
import math
import pygame


def _clamp(v, lo=0, hi=255):
    return max(lo, min(hi, int(v)))


def draw_gradient_bar(screen, x, y, width, height, top_color, bottom_color):
    """Zeichnet einen vertikalen Gradient-Balken."""
    for yi in range(height):
        t = yi / max(1, height - 1)
        r = int(top_color[0] + (bottom_color[0] - top_color[0]) * t)
        g = int(top_color[1] + (bottom_color[1] - top_color[1]) * t)
        b = int(top_color[2] + (bottom_color[2] - top_color[2]) * t)
        pygame.draw.line(screen, (_clamp(r), _clamp(g), _clamp(b)),
                        (x, y + yi), (x + width - 1, y + yi))


def draw_rounded_rect(surface, color, x, y, w, h, radius=5):
    """Zeichnet ein gefülltes Rechteck mit abgerundeten Ecken."""
    r = min(radius, w // 2, h // 2)
    # Zentrum (Rechteck)
    pygame.draw.rect(surface, color, (x + r, y, w - 2*r, h))
    pygame.draw.rect(surface, color, (x, y + r, w, h - 2*r))
    # Vier Ecken als Kreise
    pygame.draw.circle(surface, color, (x + r, y + r), r)
    pygame.draw.circle(surface, color, (x + w - r - 1, y + r), r)
    pygame.draw.circle(surface, color, (x + r, y + h - r - 1), r)
    pygame.draw.circle(surface, color, (x + w - r - 1, y + h - r - 1), r)


def draw_hp_bar(screen, hp, max_hp, x, y, bar_w, bar_h):
    """HP-Bar mit Farbverlauf (grün -> gelb -> rot) und Glow."""
    ratio = max(0.0, hp / max_hp)

    # Hintergrund (dunkelrot)
    for yi in range(bar_h):
        pygame.draw.line(screen, (25, 8, 8), (x, y + yi), (x + bar_w - 1, y + yi))

    fill_w = int(bar_w * ratio)

    # Farbauswahl basierend auf HP
    if ratio > 0.65:
        hp_col = (40, 230, 70) if ratio > 0.8 else (190, 230, 50)
    elif ratio > 0.35:
        hp_col = (230, 200, 50) if ratio > 0.5 else (230, 130, 30)
    else:
        blink_on = (int(pygame.time.get_ticks() / 167) % 2 == 0) if hp < 20 else True
        hp_col = (255, int(50 * (1 - blink_on)), 30 + int(40 * (1 - blink_on)))

    # Füllung mit Glow am oberen Rand
    for xi in range(fill_w):
        t = xi / max(1, bar_w)
        r_val = int(hp_col[0] * (0.85 + 0.15 * t))
        g_val = int(hp_col[1] * (0.85 + 0.15 * t))
        b_val = int(hp_col[2] * (0.85 + 0.15 * t))
        pygame.draw.line(screen, (_clamp(r_val), _clamp(g_val), _clamp(b_val)),
                        (x + xi, y + 1), (x + xi, y + bar_h - 1))

    # Glow-Linie oben
    glow_col = (_clamp(hp_col[0] + 50), _clamp(hp_col[1] + 80), _clamp(hp_col[2] + 60))
    if fill_w > 1:
        pygame.draw.line(screen, glow_col, (x + 1, y + 1), (x + fill_w - 1, y + 1))

    # Rahmen
    pygame.draw.rect(screen, (50, 50, 60), (x, y, bar_w, bar_h), 1)


def draw_ammo_bar(screen, ammo, mag_size, x, y, bar_w, bar_h):
    """Ammo-Bar mit blauem Gradient."""
    ratio = max(0.0, ammo / mag_size) if mag_size > 0 else 0

    # Hintergrund
    for yi in range(bar_h):
        pygame.draw.line(screen, (8, 12, 25), (x, y + yi), (x + bar_w - 1, y + yi))

    fill_w = int(bar_w * ratio)

    # Blauer Gradient-Füllung
    for xi in range(fill_w):
        t = xi / max(1, bar_w)
        r_val = int(30 + 40 * t)
        g_val = int(80 + 120 * t)
        b_val = int(200 + 55 * t)
        pygame.draw.line(screen, (_clamp(r_val), _clamp(g_val), _clamp(b_val)),
                        (x + xi, y + 1), (x + xi, y + bar_h - 1))

    # Glow oben
    if fill_w > 1:
        pygame.draw.line(screen, (70, 200, 255), (x + 1, y + 1), (x + fill_w - 1, y + 1))

    pygame.draw.rect(screen, (30, 40, 60), (x, y, bar_w, bar_h), 1)


def draw_weapon_slot(screen, index, name, active, unlocked, x, y, slot_w=64, slot_h=32):
    """Waffenslot mit Glow-Effekt."""
    if not unlocked:
        pygame.draw.rect(screen, (25, 25, 28), (x, y, slot_w, slot_h))
        font = pygame.font.SysFont(None, 16)
        lbl = font.render(f"{index+1} ???", True, (60, 60, 60))
        screen.blit(lbl, (x + 4, y + 8))
        return

    # Slot-Hintergrund mit Glow wenn aktiv
    if active:
        glow_col = (50, 40, 0)
        for yi in range(slot_h):
            fade = 1 - yi / slot_h
            g = int(60 * fade)
            pygame.draw.line(screen, (_clamp(g + 30), _clamp(g + 40), _clamp(g)),
                            (x, y + yi), (x + slot_w - 1, y + yi))

    base_col = (70, 55, 5) if active else ((55, 75, 55) if unlocked else (28, 28, 30))
    pygame.draw.rect(screen, base_col, (x, y, slot_w, slot_h))

    # Rahmen mit Glow-Farbe
    border_col = (255, 220, 50) if active else ((100, 160, 100) if unlocked else (55, 55, 58))
    pygame.draw.rect(screen, border_col, (x, y, slot_w, slot_h), 1)

    # Text
    font = pygame.font.SysFont(None, 18, bold=active)
    lbl_text = f"{index+1} {name[:6]}" if unlocked else f"{index+1} ???"
    txt_color = (255, 240, 100) if active else ((200, 230, 200) if unlocked else (65, 65, 65))
    lbl = font.render(lbl_text, True, txt_color)
    screen.blit(lbl, (x + 4, y + 7))


def draw_rounded_rect(surface, rect, color):
    """Zeichnet ein gefülltes abgerundetes Rechteck."""
    x, y, w, h = rect
    r = min(8, w // 2, h // 2)
    pygame.draw.rect(surface, color, (x + r, y, w - 2*r, h))
    pygame.draw.rect(surface, color, (x, y + r, w, h - 2*r))
    pygame.draw.circle(surface, color, (x + r, y + r), r)
    pygame.draw.circle(surface, color, (x + w - r - 1, y + r), r)
    pygame.draw.circle(surface, color, (x + r, y + h - r - 1), r)
    pygame.draw.circle(surface, color, (x + w - r - 1, y + h - r - 1), r)
