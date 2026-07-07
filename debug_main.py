"""Debug version of main.py — gibt Texture-Status auf Console aus."""
import math, os, random, sys, time
os.environ["SDL_VIDEO_CENTERED"] = "1"
import pygame
pygame.init()

# Texturen laden (selber Code wie main.py)
try:
    import textures as _tx
except ImportError:
    sys.path.insert(0, os.path.dirname(__file__))
    import textures as _tx

# Generiere alle Welten-Texturen
all_textures = {}
for wname in ('hell', 'space', 'ice', 'cyber'):
    all_textures[wname] = _tx.generate_textures(n_types=6, size=_tx.TEXTURE_SIZE, world=wname)
    print(f"=== Welt '{wname}' ===")
    for t_idx, orients in enumerate(all_textures[wname]):
        non_zero_total = 0
        for o_idx, tex in enumerate(orients):
            w, h = tex.get_size()
            arr = pygame.PixelArray(tex)
            nz = sum(1 for y in range(h) for x in range(w) if arr[y][x] != 0)
            del arr
            non_zero_total += nz
        print(f"  Type {t_idx}: {6*4-3} Orientierungen, nicht-null Pixel gesamt: {non_zero_total}")

# Simuliere den Rendering-Pfad für eine Textur-Säule
import numpy as np
tex = all_textures['hell'][0][0]
tw, th = tex.get_size()

# Test: ist die Textur wirklich bunt?
pxarr = pygame.PixelArray(tex)
sample_colors = []
for y in [0, 32, 64, 96, 127]:
    for x in [0, 32, 64, 96, 127]:
        px = tex.get_at((x, y)) if hasattr(tex, 'get_at') else pxarr[y][x]
        sample_colors.append(px)
del pxarr

# Zeige einige Pixel-Werte
print(f"\nTexture Type 0 Orient 0 — Sample Pixel (R,G,B):")
for i in [0, 1, 2, 3, 4]:
    c = sample_colors[i]
    r = c[0]; g = c[1]; b = c[2]
    print(f"  ({r:3d}, {g:3d}, {b:3d})")

# Simuliere den EXAKTEN Rendering-Code aus main.py Zeile 1302-1338
brightness = 0.7
strip_h = 86  # typical strip height
fog_intensity = 0.3
fog_color = (30, 10, 3)

pxarr = pygame.PixelArray(tex)
col_pixels = [pxarr[50][sy] for sy in range(th)]
del pxarr

r_arr = np.array([((col_pixels[sy] >> 16) & 0xFF) * brightness for sy in range(th)], dtype=np.float32)
g_arr = np.array([((col_pixels[sy] >> 8) & 0xFF) * brightness for sy in range(th)], dtype=np.float32)
b_arr = np.array([(col_pixels[sy] & 0xFF) * brightness for sy in range(th)], dtype=np.float32)
col_data = np.stack([r_arr, g_arr, b_arr], axis=0)

if fog_intensity > 0.0:
    fc = np.array(fog_color, dtype=np.float32)[:, np.newaxis]
    inv = max(0.05, 1.0 - fog_intensity)
    col_data = (col_data * inv + fc * fog_intensity).astype(np.uint8)

# BGR umwandeln
bgr = np.empty((th, 3), dtype=np.uint8)
bgr[:, 0] = col_data[2].astype(np.uint8)
bgr[:, 1] = col_data[1].astype(np.uint8)
bgr[:, 2] = col_data[0].astype(np.uint8)

strip_surf = pygame.surfarray.make_surface(bgr)
sw, sh = strip_surf.get_size()
print(f"\nstrip_surf: {sw}x{sh}, dtype={strip_surf.get_bytesize()}")

# Prüfe ob der Strip Surface Pixel hat
test_px = pygame.PixelArray(strip_surf)
non_zero_strip = sum(1 for y in range(sh) for x in range(sw) if test_px[y][x] != 0)
del test_px
print(f"Strip: nicht-null Pixel: {non_zero_strip}/{sw*sh}")

# Zeige einige RGB Werte aus dem Strip
print("\nStrip Pixel Werte (R,G,B):")
for y_idx in [0, 10, 20, 30, 40]:
    px_val = strip_surf.get_at((0, y_idx))
    print(f"  Row {y_idx}: ({px_val[0]}, {px_val[1]}, {px_val[2]})")

print("\n=== Debug abgeschlossen. Texturen werden generiert und verarbeitet ohne Fehler ===")
print("Die Engine sollte funktionieren. Problem liegt evtl. woanders im Rendering-Code.")
print("Drücke ENTER zum Beenden...")

# Öffne ein Fenster zur visuellen Prüfung
screen = pygame.display.set_mode((640, 480))
pygame.display.set_caption("DEBUG")
font = pygame.font.SysFont(None, 16)

# Blitt Texture und Strip auf Screen
screen.blit(tex, (10, 50))
lbl1 = font.render("ORIG TEXTURE:", True, (255,255,0))
screen.blit(lbl1, (10, 30))

for x in range(sw):
    screen.blit(strip_surf, (200 + x, 50))
lbl2 = font.render("RENDERED STRIP:", True, (255,255,0))
screen.blit(lbl2, (200, 30))

# Blitt Texturen aller 6 Typen horizontal
for i in range(6):
    screen.blit(all_textures['hell'][i][0], (10 + i*95, 200))
lbl3 = font.render("ALL 6 TEXTURE TYPES:", True, (255,255,0))
screen.blit(lbl3, (10, 185))

pygame.display.flip()

while True:
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_RETURN):
            pygame.quit(); sys.exit(0)
    time.sleep(0.1)
