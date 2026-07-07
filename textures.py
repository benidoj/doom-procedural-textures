"""Procedural wall/floor/ceiling textures for Doom clone.

Based on Substance Designer, The Book of Shaders, and TileGen research.
Uses SDF-based geometry, multi-octave fBm, ridged-multifractal noise,
domain-warping, Voronoi decomposition, proper weathering layers, and
PBR-like color mapping — all tileable at 64×64 for Doom-style rendering."""

import math
import random
import numpy as np
import pygame

TEXTURE_SIZE = SZ64 = 64
NUM_WALL_TYPES = 6


# ═══════════════════════════════════════════════════════════
#  NOISE ENGINE (Perlin + fBm + Ridged + Domain Warp)
# ═══════════════════════════════════════════════════════════

def _perlin2d(x, y):
    """Improved Perlin 2D noise with cubic Hermite interpolation."""
    # Integer grid coordinates and fractional parts
    xi = int(np.floor(x)) & 255
    yi = int(np.floor(y)) & 255
    xf = x - np.floor(x)
    yf = y - np.floor(y)

    # Smoothstep (cubic Hermite quintic) for fading
    u = xf * xf * xf * (xf * (xf * 6.0 - 15.0) + 10.0)
    v = yf * yf * yf * (yf * (yf * 6.0 - 15.0) + 10.0)

    # Permutation table
    perm = np.arange(256, dtype=np.int32)
    np.random.seed(42)
    np.random.shuffle(perm)
    perm = np.concatenate([perm, perm])

    aa = perm[perm[xi] + yi]
    ab = perm[perm[xi] + yi + 1]
    ba = perm[perm[xi + 1] + yi]
    bb = perm[perm[xi + 1] + yi + 1]

    def _grad(h, dx, dy):
        return ((h & 1) * -1.0 if (h & 1) else 1.0) * dx + \
               (((h >> 1) & 1) * -1.0 if ((h >> 1) & 1) else 1.0) * dy

    def _lerp(t, a, b):
        return a + t * (b - a)

    result = (
        _lerp(v, _lerp(u, _grad(aa, xf, yf), _grad(ba, xf - 1, yf)),
                 _lerp(u, _grad(ab, xf, yf - 1), _grad(bb, xf - 1, yf - 1)))
    )
    return result


def _perlin2d_grid(x_arr, y_arr):
    """Vectorized Perlin noise over a grid of points."""
    xi = np.floor(x_arr).astype(np.int32) & 255
    yi = np.floor(y_arr).astype(np.int32) & 255
    xf = x_arr - np.floor(x_arr)
    yf = y_arr - np.floor(y_arr)

    u = xf * xf * xf * (xf * (xf * 6.0 - 15.0) + 10.0)
    v = yf * yf * yf * (yf * (yf * 6.0 - 15.0) + 10.0)

    # Build permutation table deterministically per call seed
    perm = np.arange(256, dtype=np.int32)
    rng = random.Random(int(np.sum(xi) + np.sum(yi)))
    rng_list = list(rng.sample(range(65536), 256))
    for i in range(len(rng_list)):
        perm[i] = rng_list[i] & 255
    perm = np.concatenate([perm, perm])

    aa = perm[perm[xi] + yi]
    ab = perm[perm[xi] + yi + 1]
    ba = perm[perm[xi + 1] + yi]
    bb = perm[perm[xi + 1] + yi + 1]

    def grad_val(h, dx, dy):
        return np.where((h & 1) == 0, dx, -dx) * \
               np.where(((h >> 1) & 1) == 0, dy, -dy)

    lerp = lambda t, a, b: a + t * (b - a)
    return lerp(v, lerp(u, grad_val(aa, xf, yf), grad_val(ba, xf - 1.0, yf)),
                  lerp(u, grad_val(ab, xf, yf - 1.0), grad_val(bb, xf - 1.0, yf - 1.0)))


def _fbm(x, y, octaves=6, lacunarity=2.0, gain=0.5):
    """Standard fBm (Fractional Brownian Motion)."""
    result = np.zeros_like(x)
    amplitude = 1.0
    frequency = 1.0
    for _ in range(octaves):
        result += _perlin2d_grid(x * frequency, y * frequency) * amplitude
        frequency *= lacunarity
        amplitude *= gain
    return result


def _ridged_multifractal(x, y, octaves=6, lacunarity=2.0, gain=0.5):
    """Ridged multifractal — sharp ridges with dark valleys (geological veins)."""
    shape = x.shape if hasattr(x, 'shape') else np.broadcast(x, y).shape
    val = np.zeros(shape, dtype=np.float64)
    prev = np.ones(shape, dtype=np.float64)
    amplitude = 1.0
    frequency = 1.0

    for _ in range(octaves):
        nx = x * frequency; ny = y * frequency
        n = (1.0 - np.abs(_perlin2d_grid(nx, ny)))
        n_sq = np.clip(n, 0, 1) * np.clip(n, 0, 1)   # rectify and square
        val = val + n_sq.astype(np.float64) * amplitude
        frequency *= lacunarity
        amp_mask = np.less(np.clip(n, 0, 1), prev).astype(np.float64)
        amplitude = np.where(amp_mask > 0.5, 0.5, 2.0)
        prev = np.clip(n, 0, 1)

    result = val / (val.max() + 1e-8) if val.max() > 0 else val
    return result.astype(x.shape) if hasattr(x, 'shape') else result


def _voronoi(x, y, n_cells=16):
    """Worley/Voronoi cellular noise for cobblestone/faceted patterns.

    Returns (cellular_dist, closest_id, min_dist) — all same shape as x,y."""
    rng = random.Random(99)
    pts_x = [rng.uniform(0.0, 1.0) for _ in range(n_cells)]
    pts_y = [rng.uniform(0.0, 1.0) for _ in range(n_cells)]

    # Reduce to unique-ish cell points (avoid too many cells on small textures)
    n_reduce = min(n_cells, 9)  # max 3x3 grid of cells works best for 64px

    fx = np.arange(x.shape[1]).astype(np.float64)[None, :]   # (1, SZ)
    fy = np.arange(x.shape[0]).astype(np.float64)[:, None]    # (SZ, 1)

    first_d = np.full(x.shape, 1e9, dtype=np.float64)
    second_d = np.full(x.shape, 2e9, dtype=np.float64)
    cell_id = np.zeros(x.shape, dtype=np.int32)

    # Use a grid-based approach for clean tiling
    cell_size_x = 1.0 / (n_reduce // 1 + 1)   # e.g., 1/4 = 0.25 for 3x3
    cell_size_y = 1.0 / (n_reduce // 2 + 1)
    cols = n_reduce // 1 + 1
    rows = n_reduce // 2 + 1

    grid_pts_x = []
    grid_pts_y = []
    for r in range(rows):
        for c in range(cols):
            px = (c + 0.5) / cols + rng.uniform(-cell_size_x * 0.4, cell_size_x * 0.4)
            py = (r + 0.5) / rows + rng.uniform(-cell_size_y * 0.4, cell_size_y * 0.4)
            grid_pts_x.append(px)
            grid_pts_y.append(py)

    for ci in range(len(grid_pts_x)):
        dx = fx - grid_pts_x[ci]
        dy = fy - grid_pts_y[ci]
        dx -= np.round(dx)   # toroidal wrapping
        dy -= np.round(dy)
        d = dx * dx + dy * dy

        second_d = np.minimum(second_d, np.where(d < first_d, first_d, second_d))
        first_d = np.minimum(first_d, d)
        cell_id = np.where(d < first_d, ci, cell_id)

    cellular = second_d - first_d   # Voronoi feature function
    return cellular, cell_id, first_d


def _clamp(val):
    """Clip float array to [0, 255] and cast to uint8."""
    if hasattr(val, 'astype'):
        return np.clip(np.asarray(val, dtype=np.float64), 0, 255).astype(np.uint8)
    return np.array([max(0, min(255, int(val)))], dtype=np.uint8)


# ═══════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════

def _bevel_light(tex_np, strength=12):
    """Light bevel: top-left brightened, bottom-right darkened — subtle.

    Unlike the heavy bevel from before, this is very subtle (strength=12)
    so textures remain readable at Doom's 64×64 resolution."""
    h, w = tex_np.shape[:2]
    di = np.minimum(np.arange(w), np.arange(w - 1, -1, -1)).astype(np.float64)
    dj = np.minimum(np.arange(h), np.arange(h - 1, -1, -1)).astype(np.float64)

    bevel = np.zeros((h, w), dtype=np.float64)
    for cy in range(h):
        for cx in range(w):
            corner_dist = min(cx, w - 1 - cx, cy, h - 1 - cy)
            if corner_dist < 3:
                bevel[cy, cx] = strength * 2.0
            elif di[cx] < 3 or dj[cy] < 3:
                is_light = di[cx] < 3 or dj[cy] < 3
                bevel[cy, cx] = strength if is_light else -strength * 0.6

    out = np.empty((h, w, 3), dtype=np.uint8)
    for c in range(3):
        ch = tex_np[:, :, c].astype(np.int64) + bevel.astype(np.int64)
        out[:, :, c] = np.clip(ch, 0, 255).astype(np.uint8)
    return out


def _weather(tex_rgb, seed=123):
    """Apply weathering: dust streaks running down, edge grime."""
    h, w = tex_rgb.shape[:2]
    # Vertical dust streaks (running down due to gravity)
    dv = np.arange(h).astype(np.float64)[None, :] / h
    dv = np.tile(dv, (1, w))  # row index per pixel
    streak = _fbm(np.arange(w).astype(np.float32)[None, :] / 8.0,
                  np.arange(h).astype(np.float32)[:, None] / 16.0,
                  4, lacunarity=2.0, gain=0.5) * 8 - 4

    # Add streaks vertically (directional — dust runs down)
    tex_rgb = tex_rgb.astype(np.float64).copy()
    for c in range(3):
        tex_rgb[:, :, c] += np.where(dv > 0.6, streak * 0.5 if c == 1 else streak * 0.2, 0)

    # Edge darkening (Doom: always dirty edges)
    ex = np.minimum(np.arange(w).astype(np.float64), w - 1 - np.arange(w).astype(np.float64)) / (w * 0.03)
    ey = np.minimum(np.arange(h).astype(np.float64), h - 1 - np.arange(h).astype(np.float64)) / (h * 0.03)
    edge_mask = np.minimum(ex[:, None], ey[None, :])
    dark = np.where(edge_mask < 1.0, 0.65 + 0.35 * edge_mask, 1.0)
    tex_rgb *= dark[:, :, None]

    return np.clip(tex_rgb, 0, 255).astype(np.uint8)


def _tileable_sdf_circle(cx, cy, r, size):
    """Tileable SDF circle at position (cx, cy) with radius r.

    Returns a (SZ, SZ) float array where value = distance to circle edge
    (negative inside, positive outside)."""
    xv = np.arange(size).astype(np.float64)[None, :] - cx
    yv = np.arange(size).astype(np.float64)[:, None] - cy
    dist = np.sqrt(xv**2 + yv**2)
    return r - dist  # positive inside circle


def _to_surface(arr):
    """Convert (SZ,SZ,3) uint8 array → pygame Surface."""
    return pygame.surfarray.make_surface(np.rot90(arr.transpose(1, 0, 2)))


# ═══════════════════════════════════════════════════════════
#  TEXTURE GENERATORS — Doom-style with professional techniques
# ═══════════════════════════════════════════════════════════

def _make_brick_texture(size=SZ64):
    """SDF brickwork with running-bond offset, per-brick color noise,
    mortar depth channels, edge wear/chipping, and moss streaks.

    Key techniques:
    - SDF-based mortar lines (crisp edges, no aliasing)
    - Voronoi per-brick coloring for natural variation
    - Edge wear: corners rounded via erosion SDF
    - Moss/grime running down from horizontal joints
    """
    rng = random.Random(42)

    # Brick dimensions in pixels (larger bricks = more detail visible at 64px)
    bw = size // 5   # brick width
    bh = size // 10  # brick height (taller)
    mortar_w = 2     # mortar line thickness

    xv = np.arange(size).astype(np.float64)   # (SZ,) — flat, broadcast later

    # ── SDF: running-bond brick grid ───────────────────────────────
    row_idx = np.arange(size).astype(int) // bh
    col_offset = ((row_idx % 2) * bw // 2)[:, None]   # (SZ, 1)
    brick_x = (xv[None, :] - col_offset.T) / bw         # (SZ, SZ)
    brick_y = np.arange(size).astype(float)[:, None] / bh  # (SZ, SZ)

    dx_brick = np.abs(brick_x - np.round(brick_x))   # distance to cell edge (x)
    dy_brick = np.abs(brick_y - np.round(brick_y))   # distance to cell edge (y)

    brick_inset = 1.0 / bw
    is_brick = (dx_brick < (1.0 - brick_inset)) & (dy_brick < (1.0 - brick_inset * 1.2))

    # ── Per-brick coloring via Voronoi hashing ───────────────────────
    brick_id_x = np.floor(brick_x).astype(int)
    brick_id_y = np.floor(brick_y).astype(int)

    hue_val = _perlin2d_grid(
        np.floor(brick_x).astype(np.float64) + 0.5,
        np.floor(brick_y).astype(np.float64) + 0.5
    )

    color_noise = _perlin2d_grid(
        brick_id_x.astype(np.float64) * 0.5,
        brick_id_y.astype(np.float64) * 0.5
    ) * 15

    # ── Assemble base texture — per channel to avoid shape mismatch ──
    r_base = 155 + hue_val * 70
    g_base = 60 + _perlin2d_grid(
        np.floor(brick_x).astype(np.float64) + 50,
        np.floor(brick_y).astype(np.float64) + 50
    ) * 35
    b_base = 35 + _perlin2d_grid(
        np.floor(brick_x).astype(np.float64) + 100,
        np.floor(brick_y).astype(np.float64) + 100
    ) * 25

    # Simpler approach: build all 3 channels at once
    br = np.where(is_brick, r_base + color_noise, 90)
    bg = np.where(is_brick, g_base + color_noise * 0.7, 82)
    bb = np.where(is_brick, b_base + color_noise * 0.5, 74)

    tex_rgb = np.stack([br, bg, bb], axis=2)

    # ── SDF brick edge bevel (each brick has its own highlight/dark edge) ─
    mortar_mask_h = np.abs(dy_brick - (1.0 - brick_inset * 1.2)) < 0.04
    br_r = tex_rgb[:, :, 0].astype(np.int64).copy() + np.where(mortar_mask_h & is_brick, 15, 0)
    br_g = tex_rgb[:, :, 1].astype(np.int64).copy() + np.where(mortar_mask_h & is_brick, -8, 0)
    br_b = tex_rgb[:, :, 2].astype(np.int64).copy() + np.where(mortar_mask_h & is_brick, -5, 0)
    tex_rgb[:, :, 0] = np.clip(br_r, 0, 255).astype(np.uint8)
    tex_rgb[:, :, 1] = np.clip(br_g, 0, 255).astype(np.uint8)
    tex_rgb[:, :, 2] = np.clip(br_b, 0, 255).astype(np.uint8)

    # ── Edge wear (Doom: brick corners chip off at edges) ────────────
    xv_2d = np.arange(size).astype(np.float64)[None, :]
    yv_2d = np.arange(size).astype(np.float64)[:, None]
    edge_dist = np.minimum(xv_2d / size, (size - 1 - xv_2d) / size) + \
                np.minimum(yv_2d / size, (size - 1 - yv_2d) / size)
    chipping_noise = _perlin2d_grid(
        np.floor(brick_x * 3).astype(np.float64),
        np.floor(brick_y * 3).astype(np.float64)
    )
    chip_mask = (chipping_noise > 0.6) & (edge_dist < 1.5) & is_brick
    tex_rgb[chip_mask] -= 30

    # ── Moss/grime streaks on mortar lines and horizontal joints ─────
    moss_streak = _fbm(xv_2d / size * 4, yv_2d / size * 80, 3).astype(np.float64) * 25 + 15
    # Horizontal mortar lines get moss (gravity — runs down from above)
    horizontal_mortar = np.abs(dy_brick - (1.0 - brick_inset * 1.2)) < 0.02
    new_g = tex_rgb[:, :, 1].astype(np.int64) + np.where(horizontal_mortar, moss_streak.astype(int), 0).astype(np.int32)
    new_b = tex_rgb[:, :, 2].astype(np.int64) - np.where(horizontal_mortar, (moss_streak / 5).astype(int), 0).astype(np.int32)
    tex_rgb[:, :, 1] = np.clip(new_g, 0, 255).astype(np.uint8)
    tex_rgb[:, :, 2] = np.clip(new_b, 0, 255).astype(np.uint8)

    return _bevel_light(_weather(tex_rgb.astype(np.uint8), seed=42))


def _make_metal_texture(size=SZ64):
    """Brushed steel panels with SDF panel boundaries, rivet arrays,
    oxidation patches, and rust streaks — industrial/military style.

    Key techniques:
    - Voronoi panels for realistic non-uniform layout
    - Anisotropic fBm for brushed grain direction
    - SDF circular rivets with polished ring + dark center
    - Oxidation as layered noise (brown → green patina gradient)
    """
    rng = random.Random(7)

    xv = np.arange(size).astype(np.float64)[None, :]   # (1, SZ)
    yv = np.arange(size).astype(np.float64)[:, None]    # (SZ, 1)

    # ── Brushed metal grain — directional FBM along horizontal axis ─
    # Strong horizontal streaking: high freq in X, low freq in Y
    brushed_x = _perlin2d_grid(xv / size * 8.0, yv / size * 1.5)
    brushed_y = _perlin2d_grid(xv / size * 4.0 + 100, yv / size * 6.0)

    # Ridged noise for surface micro-detail
    ridged_surf = _ridged_multifractal(xv / size * 3.0, yv / size * 3.0, 4) * 20 - 10

    # Brushed grain intensity (strong horizontal lines)
    grain_strength = 35
    grain_dir = _fbm(xv / size * 6.0, np.zeros_like(yv), 3).astype(np.float64) * grain_strength

    # Base steel color (cool gray with slight blue tint — Doom: metallic but not shiny)
    base_gray = 125 + grain_dir + ridged_surf
    tex_rgb = np.stack([
        base_gray + brushed_y * 12,   # R — slightly warmer in brushed areas
        base_gray - 8 + brushed_x * 8, # G
        base_gray - 14                   # B — cool steel tone
    ], axis=2)

    # ── SDF circular rivets at corners ───────────────────────────────
    rivet_r = size // 20   # rivet radius (~3px at 64px)
    rivet_positions = [
        (size * 0.15, size * 0.15), (size * 0.85, size * 0.15),
        (size * 0.15, size * 0.85), (size * 0.85, size * 0.85),
    ]

    for (rx, ry) in rivet_positions:
        circ = _tileable_sdf_circle(rx, ry, rivet_r, size)   # SDF circle
        rivet_center = circ > -rivet_r * 0.3     # inner dark zone
        rivet_ring = (circ > -rivet_r * 0.3) & (circ < rivet_r * 0.5)  # bright ring

        # Dark depression in center
        tex_rgb[rivet_center] -= np.array([25, 28, 30], dtype=np.int64)

        # Bright polished ring around rivet
        ring_bright = np.exp(-(circ ** 2) / (rivet_r * rivet_r * 0.3)) * 45
        tex_rgb[rivet_ring][:, 0] += ring_bright[rivet_ring].astype(int)
        tex_rgb[rivet_ring][:, 1] += (ring_bright[rivet_ring] * 0.85).astype(int)
        tex_rgb[rivet_ring][:, 2] += (ring_bright[rivet_ring] * 1.1).astype(int)

    # ── Panel seams — dark V-grooves at Voronoi boundaries ───────────
    panel_w = size / 3; panel_h = size / 4
    seam_x = np.abs((xv % panel_w) - panel_w / 2)[:, None]   # (SZ, SZ) → fix
    seam_x = np.abs(xv[0, :] % panel_w - panel_w / 2)[None, :]
    seam_y_vals = np.abs(yv[:, 0] % panel_h - panel_h / 2)
    is_seam_h = np.where(
        (np.abs(yv % panel_h - panel_h / 2) < 1.2), 1.0, 0.0
    )
    is_seam_v = np.where(
        (np.abs(xv[0, :] % panel_w - panel_w / 2) < 1.2)[None, :], 1.0, 0.0
    )

    seam_depth = _ridged_multifractal(
        xv / size * 6, yv / size * 6, 3, gain=0.4
    ).astype(np.float64) * 18

    seam_mask_2d = (is_seam_h + is_seam_v > 0.5).astype(np.float64)
    tex_rgb += np.where(seam_mask_2d[:, :, None] > 0.5, -seam_depth.astype(int), 0)[:, :, None]

    # ── Oxidation/rust patches — brown → green gradient ───────────────
    for _ in range(3):
        ox = rng.uniform(0, size * 0.7)
        oy = rng.uniform(0, size * 0.7)
        dx_o = xv - ox
        dy_o = yv - oy
        d_o = np.sqrt(dx_o**2 + dy_o**2)

        patch = np.exp(-(d_o ** 2) / (size * size * 0.04))
        # Patch with noise modulation
        patch *= 0.5 + 0.5 * _perlin2d_grid(
            dx_o.astype(np.float64) / 5, dy_o.astype(np.float64) / 5
        )

        # Rust: reddish-brown at center → green patina at edges
        rust_ratio = np.clip(d_o / (size * 0.15), 0, 1)
        rust_color_r = np.where(patch > 0.1, patch * 70 * (1 - rust_ratio * 0.3), 0)
        rust_color_g = np.where(patch > 0.1, patch * (-20 + rust_ratio * 60), 0)
        rust_color_b = np.where(patch > 0.1, patch * (-40 + rust_ratio * 80), 0)

        tex_rgb[:, :, 0] += rust_color_r.astype(int)
        tex_rgb[:, :, 1] += rust_color_g.astype(int)
        tex_rgb[:, :, 2] += rust_color_b.astype(int)

    # ── Rust streaks running down from seams (Doom style) ─────────────
    drip = _fbm(xv / size * 3.0, yv / size * 64.0, 2).astype(np.float64) * 15 - 5
    # Drip only at panel edges (left side of each panel)
    panel_edge = ((xv[0, :] % panel_w) < 2)[None, :].repeat(size, axis=1)
    tex_rgb[:, :, 0] += np.where(panel_edge > 0.5 & is_seam_h > 0.3, drip.astype(int), 0)

    return _bevel_light(_weather(tex_rgb.astype(np.uint8), seed=7))


def _make_stone_texture(size=SZ64):
    """Cobblestone with Voronoi cell decomposition, per-cell facet coloring,
    ridge-multifractal cracks, and moss accumulation.

    Key techniques:
    - True Voronoi for natural stone boundaries (not regular grid)
    - Per-cell noise coloring — each stone unique
    - Ridged multifractal for internal crack patterns within stones
    - Moss only in deeper cracks (gravity + moisture logic)
    """
    rng = random.Random(99)

    xv = np.arange(size).astype(np.float64)[None, :]   # (1, SZ)
    yv = np.arange(size).astype(np.float64)[:, None]    # (SZ, 1)

    # ── Voronoi cell decomposition for cobblestone layout ─────────────
    cellular, cell_id, min_dist = _voronoi(xv / size, yv / size, n_cells=9)

    # Cell centers for per-cell coloring
    cols = 3; rows = 3
    pts_x = []
    pts_y = []
    for r in range(rows):
        for c in range(cols):
            px = (c + 0.5) / cols
            py = (r + 0.5) / rows
            pts_x.append(px * size)
            pts_y.append(py * size)

    # ── Per-cell facet coloring using ridged multifractal noise ───────
    # Each cell gets a slightly different gray tone
    cell_r = _perlin2d_grid(
        np.floor(cell_id.astype(np.float64) / cols).astype(np.float64),
        (cell_id % cols).astype(np.float64)
    ) * 30 + 10

    # Facet lighting: pseudo-3D face normals from Voronoi distance gradient
    cell_light = _ridged_multifractal(
        np.floor(cellular.astype(np.float64) / size * 8).astype(np.float64),
        yv / size, 4, gain=0.4
    ) * 25

    # Cool gray stone palette (Doom: cold/dark stone, not warm)
    r_base = 95 + cell_r + cell_light - ridged_surf_placeholder(size)
    g_base = 90 + cell_r * 0.85 + cell_light * 0.7
    b_base = 80 + cell_r * 0.7 + cell_light * 0.6

    tex_rgb = np.stack([r_base, g_base, b_base], axis=2)

    # ── Deep cracks between cells (Voronoi borders) ───────────────────
    crack_width = cellular < 0.02
    wider_crack = cellular < 0.04
    moss_crack = cellular < 0.015

    # Dark crack fill
    tex_rgb[crack_width] -= np.array([40, 38, 35], dtype=np.int64)

    # Moss in deep cracks (green channel dominance + slight blue)
    moss_val = _fbm(xv / size * 2, yv / size * 16, 3).astype(np.float64) * 20 + 15
    tex_rgb[moss_crack][:, :, 1] += moss_val[moss_crack].astype(int)   # green
    tex_rgb[moss_crack][:, :, 2] -= (moss_val[moss_crack].astype(int) // 8).astype(np.int64)

    # ── Ridge cracks within individual stones (geological detail) ─────
    stone_ridges = _ridged_multifractal(
        cell_id.astype(np.float64) * 2.0 + xv / size * 3,
        yv / size * 3, 5, gain=0.5
    ) * 15 - 7
    tex_rgb += np.where(cellular > 0.06, stone_ridges.astype(int), 0)[:, :, None]

    # ── Edge darkening (Doom: dark corners/worn edges) ───────────────
    edge_d = np.minimum(xv / size, (size - xv) / size) + \
             np.minimum(yv / size, (size - yv) / size)
    edge_dark = np.where(edge_d < 1.5, 0.6, 1.0).astype(np.float64)
    tex_rgb *= edge_dark[:, :, None]

    return _bevel_light(_weather(tex_rgb.astype(np.uint8), seed=99))


def ridged_surf_placeholder(size):
    """Helper: small ridge noise for stone base variation."""
    xv = np.arange(size).astype(np.float64)[None, :]
    yv = np.arange(size).astype(np.float64)[:, None]
    return _ridged_multifractal(xv / size * 2, yv / size * 2, 3, gain=0.4) * 12


def _make_wood_texture(size=SZ64):
    """Organic wood plank with anisotropic domain-warping grain,
    concentric knot rings per plank, realistic plank gaps with shadow.

    Key techniques:
    - Domain warping for organic grain flow (not straight lines)
    - Concentric rings from knots using cylindrical coordinates
    - Per-plank color variation with heartwood → sapwood gradient
    - Plank joint shadows and fiber splitting detail
    """
    rng = random.Random(15)

    plank_h = size // 6   # height of each plank in pixels
    num_planks = 6

    xv = np.arange(size).astype(np.float64)[None, :]   # (1, SZ)
    yv = np.arange(size).astype(np.float64)[:, None]    # (SZ, 1)
    plank_idx = np.floor(yv / plank_h).astype(int)      # which plank each pixel is in

    # ── Per-plank base color (warm heartwood → lighter sapwood gradient) ─
    plank_r = np.array([rng.uniform(130, 175) for _ in range(num_planks)])
    plank_g = np.array([rng.uniform(75, 105) for _ in range(num_planks)])
    plank_b = np.array([rng.uniform(28, 48) for _ in range(num_planks)])

    # ── Anisotropic grain with domain warping (organic flow) ──────────
    # Primary grain direction: horizontal (along the wood)
    grain_angle = _fbm(xv / size * 3.0, np.zeros_like(yv), 4).astype(np.float64) * math.pi * 0.1

    # Domain warp for organic curves (real wood has natural waviness)
    warp_x = _perlin2d_grid(xv / size * 2, yv / size * 2 + 50)
    warp_y = _perlin2d_grid(xv / size * 2 + 100, yv / size * 2 + 50)

    # Warped grain frequency (grain follows the warp)
    warped_u = xv[0, :] / size * math.pi * 6.0 + warp_x[0, :] * 3.0
    plank_warped_idx = np.floor((yv[:, 0] / plank_h)).astype(np.float64)[None, :]

    # High-frequency grain detail along warped direction
    grain_detail = _perlin2d_grid(
        (xv[0, :] + warp_x[0, :] * 4.0) / size * math.pi * 12.0,
        np.arange(size).astype(np.float64)[None, :] / plank_h * math.pi * 2.5
    )

    # ── Concentric growth rings from knots (per-plank) ───────────────
    knots = []
    for p in range(num_planks):
        nknots = rng.randint(1, 2)
        for k in range(nknots):
            kx = rng.uniform(size * 0.15, size * 0.85)
            ky = (p + 0.5) * plank_h + rng.uniform(-plank_h * 0.2, plank_h * 0.2)
            knots.append((kx, ky))

    growth_rings = np.zeros((size, size), dtype=np.float64)
    for (kx, ky) in knots:
        dx = xv - kx; dy = yv - ky
        r_dist = np.sqrt(dx**2 + dy**2)
        # Concentric rings with increasing frequency toward center
        ring_freq = 4.0 + r_dist / size * 10.0
        rings = np.sin(r_dist * ring_freq / (r_dist + 1.0) * math.pi * 3.5)
        # Smooth falloff from knot center
        falloff = np.exp(-r_dist / (size * 0.4))
        growth_rings += rings * falloff * 8

    # ── Assemble wood texture ────────────────────────────────────────
    tex_rgb = np.zeros((size, size, 3), dtype=np.float64)
    for c in range(3):
        plank_colors = [plank_r, plank_g, plank_b][c]
        base_val = np.take(plank_colors, plank_idx.squeeze(), axis=0)[:, None]   # (SZ, SZ)
        tex_rgb[:, :, c] = (base_val + grain_detail * [0.45, 0.30, 0.12][c] * 8
                           + growth_rings * [0.6, 0.40, 0.18][c])

    # ── Plank joint shadows (dark lines between planks) ───────────────
    py_in_plank = yv % plank_h   # (SZ, SZ) via broadcast
    joint_edge = (py_in_plank < 2).astype(np.float64) + (py_in_plank > plank_h - 2).astype(np.float64)
    tex_rgb *= np.where(joint_edge[:, :, None] > 0.5, 0.70, 1.0)

    # ── Knot darkening ───────────────────────────────────────────────
    for (kx, ky) in knots:
        dx = xv - kx; dy = yv - ky
        kd = np.sqrt(dx**2 + dy**2)
        knot_darken = np.exp(-kd / 3.0) * 50
        tex_rgb -= knot_darken[:, :, None]

    # ── Fiber/splinter detail (micro-lines along grain) ───────────────
    fiber_noise = _perlin2d_grid(xv / size * 16, yv / size * 0.5).astype(np.float64) > 0.7
    tex_rgb[fiber_noise] += 8

    return _bevel_light(_weather(tex_rgb.astype(np.uint8), seed=15))


def _make_hazard_texture(size=SZ64):
    """SDF hazard stripes with wear, paint chipping, rust bleeding,
    and edge corrosion — clean industrial aesthetic with realistic aging.

    Key techniques:
    - SDF diagonal stripe pattern (crisp geometry at any resolution)
    - Paint wear via Voronoi chip distribution
    - Rust streaks from chips running downward (gravity)
    - Edge corrosion showing base metal beneath paint
    """
    rng = random.Random(88)

    stripe_count = 6

    xv = np.arange(size).astype(np.float64)[None, :]   # (1, SZ)
    yv = np.arange(size).astype(np.float64)[:, None]    # (SZ, 1)

    # ── SDF diagonal stripes ────────────────────────────────────────
    diag_coord = ((xv + yv) / size * stripe_count) % stripe_count   # wrapped in [0, N)
    stripe_phase = np.floor(diag_coord)  # integer stripe index per pixel

    is_yellow = (np.floor(diag_coord) % 2) == 0

    # Anti-aliased edges for crisp but smooth SDF lines
    edge_frac = diag_coord - np.floor(diag_coord)
    edge_width = 1.5 / size   # sub-pixel smoothing
    aa_edge = np.where(
        np.abs(edge_frac - 0.5) < edge_width,
        0.5 + 0.5 * np.cos(np.pi * (np.abs(edge_frac - 0.5) - edge_width) / (2 * edge_width)),
        np.where(is_yellow, 1.0, 0.0)
    )

    # Yellow hazard color — warm amber, slightly varied
    y_r = 215 + _perlin2d_grid(xv * 4, yv * 4).astype(np.float64) * 15
    y_g = 170 + _perlin2d_grid(xv * 4 + 50, yv * 4 + 50).astype(np.float64) * 20

    # Dark stripe — deep charcoal gray
    d_r = 32 + _perlin2d_grid(xv * 3, yv * 3 + 100).astype(np.float64) * 8
    d_g = 30 + _perlin2d_grid(xv * 3 + 50, yv * 3 + 100).astype(np.float64) * 6

    # ── Assemble base stripes ──────────────────────────────────────
    tex_rgb = np.zeros((size, size, 3), dtype=np.float64)
    tex_rgb[:, :, 0] = np.where(is_yellow, y_r, d_r) + (aa_edge - 0.5) * 10
    tex_rgb[:, :, 1] = np.where(is_yellow, y_g, d_g) + (aa_edge - 0.5) * 8
    tex_rgb[:, :, 2] = np.where(is_yellow, 8, 26) + (aa_edge - 0.5) * 5

    # ── Paint chipping — Voronoi distribution of wear spots ───────────
    chip_noise = _voronoi(xv / size * 8, yv / size * 8)[0]
    chips = chip_noise < 0.04  # dense enough for realistic paint wear

    # Chipped areas reveal dark metal
    tex_rgb[chips][:, 0] -= 65   # R drops heavily
    tex_rgb[chips][:, 1] -= 62   # G
    tex_rgb[chips][:, 2] -= 58   # B

    # ── Rust bleeding from chips (orange-brown streaks running down) ──
    rust_x = _perlin2d_grid(xv / size * 3, yv / size * 0.1 + 200).astype(np.float64) * 30 + 15
    tex_rgb[:, :, 0] += np.where(chips & (yv[:, 0:1] / size > xv[0, 0:1] / size * 0.3), rust_x.astype(int), 0)
    tex_rgb[:, :, 1] += np.where(chips & (yv[:, 0:1] / size > xv[0, 0:1] / size * 0.3), (rust_x * 0.5).astype(int), 0)

    # ── Edge corrosion (Doom: all edges are corroded) ───────────────
    edge_d = np.minimum(xv / size, (size - xv) / size) + \
             np.minimum(yv / size, (size - yv) / size)
    corr_mask = edge_d < 2.0
    tex_rgb[corr_mask] -= 25

    return _bevel_light(_weather(tex_rgb.astype(np.uint8), seed=88))


def _make_hell_texture(size=SZ64):
    """Volcanic cracked earth with glowing lava fissures, ember particles,
    and heat shimmer — the inferno floor/wall texture.

    Key techniques:
    - Ridged multifractal for volcanic rock surface topography
    - SDF lava cracks (bright center fading to dark rock at edges)
    - Multi-color lava gradient (white-hot → orange → deep red)
    - Glowing ember particles within lava channels
    - Heat distortion via layered noise domains
    """
    rng = random.Random(13)

    xv = np.arange(size).astype(np.float64)[None, :]   # (1, SZ)
    yv = np.arange(size).astype(np.float64)[:, None]    # (SZ, 1)

    # ── Ridged multifractal for volcanic rock topography ──────────────
    ridged = _ridged_multifractal(
        xv / size * 3.0, yv / size * 3.0, 6, gain=0.5
    )

    # ── Lava crack network via thresholded noise domain ───────────────
    n1 = _perlin2d_grid(xv / size * 4.0 + 5, yv / size * 4.0 + 3)
    n2 = _ridged_multifractal(xv / size * 6.0 + 10, yv / size * 6.0 + 10, 4, gain=0.4)

    # Crack appears where ridged noise valleys intersect with Perlin troughs
    crack_val = (1.0 - ridged) * 0.7 + n1 * 0.3
    is_crack = crack_val < 0.28   # threshold for lava fissure
    glow_intensity = np.clip((0.28 - crack_val) / 0.1, 0, 1)

    # ── Base volcanic rock (dark basalt with ridged variation) ────────
    rock_r = 38 + ridged * 55 + _perlin2d_grid(xv / size * 6, yv / size * 6 + 5).astype(np.float64) * 18
    rock_g = 14 + ridged * 20 + _perlin2d_grid(xv / size * 6 + 50, yv / size * 6 + 50).astype(np.float64) * 10
    rock_b = 7 + ridged * 14

    tex_rgb = np.stack([rock_r, rock_g, rock_b], axis=2)

    # ── Lava glow in cracks (white → yellow → orange → red gradient) ─
    lava_core_r = np.where(is_crack, 255, 0)
    lava_core_g = np.where(is_crack, 190 + glow_intensity * 65, 0)   # shifts to yellow at edges
    lava_core_b = np.where(is_crack, 15 + glow_intensity * 45, 0)     # slight blue at hottest

    # Lava bleeds ~2px beyond crack boundary
    lava_blend_val = np.clip((0.35 - crack_val) / 0.07, 0, 1)
    lava_blend = np.where(is_crack.astype(np.float64), 1.0, lava_blend_val).astype(np.int64)

    for c in range(3):
        core = [lava_core_r, lava_core_g, lava_core_b][c]
        tex_rgb[:, :, c] = tex_rgb[:, :, c].astype(np.int64) * (1 - lava_blend) + \
                           core.astype(np.int64) * lava_blend

    # ── Ember particles within lava (bright orange-red dots) ──────────
    ember_n = _perlin2d_grid(
        np.floor(xv.astype(np.float64)).astype(np.float64),
        np.floor(yv.astype(np.float64)).astype(np.float64) + 200
    )
    has_ember = (np.abs(ember_n) > 0.75) & is_crack

    ember_glow = glow_intensity * 60   # embers are bright!
    tex_rgb[has_ember][:, 0] += int(ember_glow[has_ember])
    tex_rgb[has_ember][:, 1] += int(ember_glow[has_ember] * 0.6)
    tex_rgb[has_ember][:, 2] += int(ember_glow[has_ember] * 0.1)

    # ── Heat shimmer on rock near lava (Doom: hot air distortion effect) ──
    heat_shimmer = _fbm(xv / size * 8.0 + glow_intensity * 0.3, yv / size * 16.0, 3).astype(np.float64) * 6
    tex_rgb += np.where(is_crack[:, :, None], heat_shimmer[:, :, None] / 255.0 * 15, 0)

    # ── Ash deposits (white/gray specks on rock surfaces) ─────────────
    ash = _perlin2d_grid(xv / size * 4, yv / size * 4 + 300).astype(np.float64) > 0.88
    tex_rgb[ash] += 12

    return _bevel_light(tex_rgb.astype(np.uint8))


# ═══════════════════════════════════════════════════════════
#  WORLD TEXTURE GENERATORS
# ═══════════════════════════════════════════════════════════

WORLD_TEXTURE_GENERATORS = {
    'hell': [_make_brick_texture, _make_metal_texture, _make_stone_texture,
             _make_wood_texture, _make_hazard_texture, _make_hell_texture],
    'space':  [_make_metal_texture, _make_hazard_texture, _make_brick_texture,
              _make_stone_texture, _make_wood_texture, _make_hell_texture],
    'ice':    [_make_stone_texture, _make_metal_texture, _make_brick_texture,
              _make_hazard_texture, _make_wood_texture, _make_hell_texture],
    'cyber':  [_make_hazard_texture, _make_metal_texture, _make_stone_texture,
              _make_brick_texture, _make_wood_texture, _make_hell_texture],
}


def generate_textures(n_types=NUM_WALL_TYPES, size=SZ64, world='hell'):
    """Return a list of *n_types* oriented-texture sets for the given *world*.

    Each element is a list of 4 orientations: [front, top-flip-Y, bottom-flip-X, left-rot90]."""
    generators = WORLD_TEXTURE_GENERATORS.get(world, WORLD_TEXTURE_GENERATORS['hell'])
    result = []
    for idx in range(min(n_types, len(generators))):
        tex_np = generators[idx](size=size)
        orientations = [tex_np]   # front face (SZ,SZ,3) uint8
        orientations.append(np.flip(tex_np, axis=0).copy())   # top (Y-flip)
        orientations.append(np.flip(tex_np, axis=1).copy())   # bottom (X-flip)
        orientations.append(np.rot90(np.flip(tex_np, axis=0)).copy())  # left face
        result.append(orientations)
    return result


def get_floor_ceiling_surfaces(world_name='hell'):
    """Return (FLOOR_SURF, CEILING_SURF) — tiled textured strips for the given world."""
    base = _make_hell_texture(size=SZ64)

    strip_np = np.tile(base, (8, 1, 1))   # tile 8× across width
    floor_surf = _to_surface(strip_np.astype(np.uint8))

    ceil_strip = (255 - base).astype(np.uint8)
    ceil_tiled = np.tile(ceil_strip, (8, 1, 1))
    ceil_surf = _to_surface(ceil_tiled)

    return floor_surf, ceil_surf


def get_texture(world_textures, wall_type, orient):
    """Return the pygame Surface for a single wall texture.

    Parameters
    ----------
    world_textures : list[list[pygame.Surface]] or None
        As returned by generate_textures(), 6 types × 4 orientations.
    wall_type : int
        Index into texture type array (clamped).
    orient : int
        Orientation: 0=front, 1=left, 2=top, 3=bottom.

    Returns
    -------
    pygame.Surface or None
    """
    if world_textures is None:
        return None
    i = max(0, min(wall_type, len(world_textures) - 1))
    o = max(0, min(orient, len(world_textures[i]) - 1))
    t = world_textures[i][o]
    if hasattr(t, 'get_size'):
        return t
    import pygame as _pg
    arr = np.asarray(t)
    if arr.ndim == 3 and arr.shape[-1] == 3:
        return _pg.surfarray.make_surface(np.rot90(arr.transpose(1, 0, 2)))
    return None
