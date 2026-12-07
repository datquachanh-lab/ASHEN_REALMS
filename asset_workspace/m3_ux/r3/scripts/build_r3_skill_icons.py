"""
ASHEN REALMS M3-UX-S0 R3 — Skill Icon Pixel Art Generator (64x64 Master + 32x32 Downscaled)
Produces rich painterly high-fantasy RPG pixel art icons with:
- 75-85% focal fill, directional 3D shading, specular & rim highlights, crisp dark ink outlines
- Distinct elemental & atmospheric backgrounds with particles/rays
- Ornate class/race/ultimate sculpted borders
- 7 visual states: READY, SELECTED, CASTING, COOLDOWN, INSUFFICIENT_RESOURCE, DISABLED, ULTIMATE_READY
"""

import argparse
import math
import os
import random
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[4]
R3_SKILLS_DIR = ROOT / "asset_workspace" / "m3_ux" / "r3" / "textures" / "skills"
PILOT_DIR = R3_SKILLS_DIR / "pilot"
PROTO_SKILL_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r3" / "assets" / "ashen" / "textures" / "item" / "skill"

SIZE = 64

# ---------------------------------------------------------------------------
# Color & Pixel-Art Math Helpers
# ---------------------------------------------------------------------------
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

def lerp_c(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(c1[i] + (c2[i] - c1[i]) * t)) for i in range(3))

def ramp_color(ramp, t):
    """Sample a multi-stop color ramp (list of RGB tuples) at t in [0, 1]."""
    t = max(0.0, min(1.0, t))
    if len(ramp) == 1:
        return ramp[0]
    scaled = t * (len(ramp) - 1)
    idx = min(int(scaled), len(ramp) - 2)
    frac = scaled - idx
    return lerp_c(ramp[idx], ramp[idx + 1], frac)

def add_glow(canvas, cx, cy, radius, color, intensity=1.0):
    """Additive radial glow onto float32 RGB canvas (H, W, 3)."""
    y, x = np.ogrid[:SIZE, :SIZE]
    dist = np.sqrt((x - cx) ** 2 + (y - cy) ** 2)
    falloff = np.clip(1.0 - dist / max(radius, 1e-5), 0.0, 1.0) ** 2.2
    for c in range(3):
        canvas[:, :, c] += falloff * color[c] * intensity

def apply_vignette_and_rays(canvas, base_dark, base_mid, glow_col, cx=32, cy=30, seed=42, rays=True, sparkles=18):
    rng = random.Random(seed)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    dx = (x - cx) / 32.0
    dy = (y - cy) / 32.0
    dist = np.sqrt(dx * dx + dy * dy)
    t = np.clip(1.0 - dist * 0.85, 0.0, 1.0) ** 1.4

    for c in range(3):
        canvas[:, :, c] = base_dark[c] * (1.0 - t) + base_mid[c] * t

    if rays:
        ang = np.arctan2(dy, dx)
        ray_pat = (np.sin(ang * 7.0 + seed) * 0.5 + 0.5) ** 3 * np.clip(1.0 - dist * 0.7, 0.0, 1.0)
        for c in range(3):
            canvas[:, :, c] += ray_pat * glow_col[c] * 0.22

    # Subtle painterly grain (deterministic)
    np_rng = np.random.default_rng(seed)
    grain = np_rng.uniform(-6.0, 6.0, (SIZE, SIZE, 1))
    canvas += grain

    # Floating elemental motes
    for _ in range(sparkles):
        sx = rng.randint(6, SIZE - 7)
        sy = rng.randint(6, SIZE - 7)
        rad = rng.choice([1.0, 1.4, 2.0])
        col = lerp_c(glow_col, (255, 255, 255), rng.uniform(0.2, 0.75))
        add_glow(canvas, sx, sy, rad * 2.2, col, rng.uniform(0.35, 0.85))
        if 6 <= sx < SIZE - 6 and 6 <= sy < SIZE - 6:
            canvas[sy, sx] = np.clip(canvas[sy, sx] * 0.3 + np.array(col) * 0.7, 0, 255)

class PixelLayer:
    """Painterly 64x64 pixel layer with height/normal shading + crisp 1px dark outline."""
    def __init__(self):
        self.mask = np.zeros((SIZE, SIZE), dtype=bool)
        self.color = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
        self.alpha = np.zeros((SIZE, SIZE), dtype=np.float32)
        self.z = np.full((SIZE, SIZE), -1e6, dtype=np.float32)

    def paint_pixel(self, x, y, col, z=0.0, a=1.0):
        xi, yi = int(round(x)), int(round(y))
        if 0 <= xi < SIZE and 0 <= yi < SIZE:
            if z >= self.z[yi, xi]:
                self.mask[yi, xi] = True
                self.color[yi, xi] = col
                self.alpha[yi, xi] = a
                self.z[yi, xi] = z

    def fill_poly_shaded(self, pts, ramp, light_dir=(-0.65, -0.75), z_base=0.0, rim_col=None, rim_strength=0.35, center=None, bevel_pow=0.65):
        """Fill polygon with directional + bevel 3D shading."""
        img = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(img).polygon([(p[0], p[1]) for p in pts], fill=255)
        poly_mask = np.array(img) > 0
        if not np.any(poly_mask):
            return

        if center is None:
            xs = [p[0] for p in pts]
            ys = [p[1] for p in pts]
            cx, cy = sum(xs) / len(xs), sum(ys) / len(ys)
        else:
            cx, cy = center

        # Distance from edge inside polygon for bevel height
        dist_in = scipy_fallback.edt_approx(poly_mask)
        max_d = max(float(dist_in.max()), 1.0)
        bevel = np.clip(dist_in / max_d, 0.0, 1.0) ** bevel_pow

        y_idx, x_idx = np.mgrid[0:SIZE, 0:SIZE]
        nx = (x_idx - cx)
        ny = (y_idx - cy)
        norm_len = np.sqrt(nx * nx + ny * ny) + 1e-5
        nx_u = nx / norm_len
        ny_u = ny / norm_len

        ld_len = math.hypot(light_dir[0], light_dir[1])
        lx, ly = light_dir[0] / ld_len, light_dir[1] / ld_len
        dot = nx_u * lx + ny_u * ly  # [-1, 1]

        shade_t = np.clip(0.45 + 0.35 * dot + 0.30 * bevel, 0.0, 1.0)

        ys, xs = np.where(poly_mask)
        for py, px in zip(ys, xs):
            t = float(shade_t[py, px])
            col = list(ramp_color(ramp, t))
            if rim_col is not None and dist_in[py, px] <= 1.8 and dot[py, px] < 0.1:
                col = list(lerp_c(tuple(col), rim_col, rim_strength))
            z_val = z_base + float(bevel[py, px]) * 0.5
            self.paint_pixel(px, py, col, z=z_val, a=1.0)

    def fill_disc_shaded(self, cx, cy, r, ramp, light_dir=(-0.65, -0.75), z_base=0.0, rim_col=None, specular=True):
        y0, y1 = max(0, int(cy - r - 1)), min(SIZE, int(cy + r + 2))
        x0, x1 = max(0, int(cx - r - 1)), min(SIZE, int(cx + r + 2))
        ld_len = math.hypot(light_dir[0], light_dir[1])
        lx, ly = light_dir[0] / ld_len, light_dir[1] / ld_len
        for py in range(y0, y1):
            for px in range(x0, x1):
                dx = (px - cx) / max(r, 1e-5)
                dy = (py - cy) / max(r, 1e-5)
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    nz = math.sqrt(max(0.0, 1.0 - d2))
                    dot = dx * lx + dy * ly + nz * 0.55
                    t = max(0.0, min(1.0, 0.38 + 0.52 * dot))
                    col = ramp_color(ramp, t)
                    if specular and dx * lx + dy * ly > 0.55 and nz > 0.45:
                        col = lerp_c(col, (255, 255, 255), 0.55)
                    elif rim_col is not None and d2 > 0.65 and dx * lx + dy * ly < -0.1:
                        col = lerp_c(col, rim_col, 0.4)
                    self.paint_pixel(px, py, col, z=z_base + nz, a=1.0)

    def composite_onto(self, canvas, outline_col=(10, 12, 18), outline=True):
        if outline:
            # 4-connected 1px crisp pixel-art ink outline around mask
            m = self.mask
            dil = np.zeros_like(m)
            dil[1:, :] |= m[:-1, :]
            dil[:-1, :] |= m[1:, :]
            dil[:, 1:] |= m[:, :-1]
            dil[:, :-1] |= m[:, 1:]
            out_m = dil & (~m)
            canvas[out_m] = np.array(outline_col, dtype=np.float32)

        ys, xs = np.where(self.mask)
        for py, px in zip(ys, xs):
            a = self.alpha[py, px]
            canvas[py, px] = canvas[py, px] * (1.0 - a) + self.color[py, px] * a


# Lightweight pure-numpy EDT approximation for bevels
class _ScipyFallback:
    @staticmethod
    def edt_approx(mask):
        h, w = mask.shape
        dist = np.where(mask, 999.0, 0.0)
        for _ in range(10):
            up = np.pad(dist[:-1, :], ((1, 0), (0, 0)), constant_values=0.0)
            dn = np.pad(dist[1:, :], ((0, 1), (0, 0)), constant_values=0.0)
            lf = np.pad(dist[:, :-1], ((0, 0), (1, 0)), constant_values=0.0)
            rt = np.pad(dist[:, 1:], ((0, 0), (0, 1)), constant_values=0.0)
            dist = np.where(mask, np.minimum(dist, np.minimum(np.minimum(up, dn), np.minimum(lf, rt)) + 1.0), 0.0)
        return dist

scipy_fallback = _ScipyFallback()

def draw_thick_arc(layer, cx, cy, r_in, r_out, a_start, a_end, ramp, z_base=1.0, glow_canvas=None, glow_col=None):
    """Draw a tapered energy slash / arc."""
    steps = 140
    for i in range(steps + 1):
        u = i / steps
        ang = a_start + (a_end - a_start) * u
        taper = math.sin(u * math.pi) ** 0.55
        r_mid = (r_in + r_out) * 0.5
        half_w = max(0.6, (r_out - r_in) * 0.5 * taper)
        for rr in np.linspace(r_mid - half_w, r_mid + half_w, 8):
            px = cx + math.cos(ang) * rr
            py = cy + math.sin(ang) * rr
            radial_t = 1.0 - abs(rr - r_mid) / max(half_w, 1e-5)
            col = ramp_color(ramp, min(1.0, 0.25 + 0.75 * radial_t * taper))
            layer.paint_pixel(px, py, col, z=z_base + radial_t * 0.3)
        if glow_canvas is not None and glow_col is not None and i % 10 == 0:
            gx = cx + math.cos(ang) * r_mid
            gy = cy + math.sin(ang) * r_mid
            add_glow(glow_canvas, gx, gy, 5.5, glow_col, 0.35 * taper)

# ---------------------------------------------------------------------------
# Ornate Class / Race / Ultimate Borders (64x64)
# ---------------------------------------------------------------------------
BORDER_THEMES = {
    "vanguard": {
        "dark": hex_rgb("#1E1A16"),
        "mid": hex_rgb("#9E7B3B"),
        "hi": hex_rgb("#F2D27A"),
        "gem": hex_rgb("#D88C3A"),
        "gem_hi": hex_rgb("#FFE5A3"),
    },
    "arcanist": {
        "dark": hex_rgb("#181529"),
        "mid": hex_rgb("#7A5CC7"),
        "hi": hex_rgb("#D7BAFF"),
        "gem": hex_rgb("#4EE8FF"),
        "gem_hi": hex_rgb("#E0FCFF"),
    },
    "ranger": {
        "dark": hex_rgb("#142117"),
        "mid": hex_rgb("#5F8F4E"),
        "hi": hex_rgb("#C9E89C"),
        "gem": hex_rgb("#8CE058"),
        "gem_hi": hex_rgb("#EEFFD1"),
    },
    "warden": {
        "dark": hex_rgb("#241E12"),
        "mid": hex_rgb("#C89B3C"),
        "hi": hex_rgb("#FFF0A8"),
        "gem": hex_rgb("#FFE066"),
        "gem_hi": hex_rgb("#FFFFFF"),
    },
    "drakari": {
        "dark": hex_rgb("#261111"),
        "mid": hex_rgb("#B53D2A"),
        "hi": hex_rgb("#FF9B6A"),
        "gem": hex_rgb("#FF5522"),
        "gem_hi": hex_rgb("#FFE082"),
    },
    "ultimate": {
        "dark": hex_rgb("#26180B"),
        "mid": hex_rgb("#D99B26"),
        "hi": hex_rgb("#FFF2A6"),
        "gem": hex_rgb("#FF6A2B"),
        "gem_hi": hex_rgb("#FFF9D6"),
    },
}

def draw_ornate_border(canvas, theme_key, is_ultimate=False):
    th = BORDER_THEMES.get(theme_key, BORDER_THEMES["vanguard"])
    ink = (9, 10, 15)
    dark, mid, hi = th["dark"], th["mid"], th["hi"]
    gem, gem_hi = th["gem"], th["gem_hi"]

    def put(x, y, col):
        if 0 <= x < SIZE and 0 <= y < SIZE:
            canvas[y, x] = col

    # Outer 4px sculpted metallic frame
    for i in range(SIZE):
        # Outer ink
        put(i, 0, ink); put(i, SIZE - 1, ink); put(0, i, ink); put(SIZE - 1, i, ink)
        # Bevel highlight (top & left)
        if 1 <= i < SIZE - 1:
            put(i, 1, lerp_c(mid, hi, 0.7))
            put(1, i, lerp_c(mid, hi, 0.6))
            put(i, SIZE - 2, dark)
            put(SIZE - 2, i, dark)
        # Mid metallic body
        if 2 <= i < SIZE - 2:
            t_wave = 0.5 + 0.5 * math.sin(i * 0.35)
            c_top = lerp_c(mid, hi, 0.25 * t_wave)
            c_bot = lerp_c(dark, mid, 0.65 + 0.2 * t_wave)
            put(i, 2, c_top); put(2, i, c_top)
            put(i, SIZE - 3, c_bot); put(SIZE - 3, i, c_bot)
        # Inner bevel & ink separator
        if 3 <= i < SIZE - 3:
            put(i, 3, dark); put(3, i, dark)
            put(i, SIZE - 4, lerp_c(mid, hi, 0.35))
            put(SIZE - 4, i, lerp_c(mid, hi, 0.35))
        if 4 <= i < SIZE - 4:
            put(i, 4, ink); put(i, SIZE - 5, ink); put(4, i, ink); put(SIZE - 5, i, ink)

    # Ornate corner brackets & faceted gems
    corners = [(2, 2), (SIZE - 3, 2), (2, SIZE - 3), (SIZE - 3, SIZE - 3)]
    for cx, cy in corners:
        sx = 1 if cx < 32 else -1
        sy = 1 if cy < 32 else -1
        for dx in range(0, 6):
            for dy in range(0, 6):
                if dx + dy <= 6:
                    px, py = cx + sx * dx, cy + sy * dy
                    if dx + dy == 6:
                        put(px, py, ink)
                    elif dx in (1, 2) and dy in (1, 2):
                        put(px, py, gem_hi if (dx == 1 and dy == 1) else gem)
                    elif dx == 0 or dy == 0:
                        put(px, py, hi)
                    else:
                        put(px, py, mid)

    # Mid-edge filigree clasps
    mids = [(31, 1), (32, 1), (31, SIZE - 2), (32, SIZE - 2), (1, 31), (1, 32), (SIZE - 2, 31), (SIZE - 2, 32)]
    for mx, my in mids:
        for ox in (-1, 0, 1):
            for oy in (-1, 0, 1):
                put(mx + ox, my + oy, hi if (ox == 0 and oy == 0) else mid)
        put(mx, my, gem_hi if is_ultimate else gem)

    # Ultimate crown spikes at top-center & corners
    if is_ultimate:
        for ox in range(-5, 6):
            h = 3 - abs(ox) // 2
            for oy in range(h):
                put(32 + ox, 1 + oy, hi if oy == 0 else gem)
            put(32 + ox, 0, ink)


# ---------------------------------------------------------------------------
# Background Presets
# ---------------------------------------------------------------------------
BG_PRESETS = {
    "PHYSICAL_WAR": (hex_rgb("#161112"), hex_rgb("#4A261E"), hex_rgb("#FF9642")),
    "ARCANE":       (hex_rgb("#100E24"), hex_rgb("#2F246B"), hex_rgb("#68E8FF")),
    "FIRE":         (hex_rgb("#1C0B0B"), hex_rgb("#6E1D12"), hex_rgb("#FF7722")),
    "FROST":        (hex_rgb("#0B1626"), hex_rgb("#1C4B78"), hex_rgb("#7BE8FF")),
    "HOLY":         (hex_rgb("#1A1524"), hex_rgb("#5A4522"), hex_rgb("#FFE680")),
    "RANGER":       (hex_rgb("#0D1A13"), hex_rgb("#214A31"), hex_rgb("#A6FF6E")),
    "SHADOW":       (hex_rgb("#0F0A18"), hex_rgb("#351D52"), hex_rgb("#B975FF")),
}

# ---------------------------------------------------------------------------
# 6 Pilot Skill Painters (Rich 64x64 Painterly Pixel Art)
# ---------------------------------------------------------------------------
def paint_shield_bash(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=30, cy=32, seed=101, sparkles=16)
    add_glow(canvas, 34, 32, 24, hex_rgb("#FF8A2B"), 0.55)

    # Shockwave impact rings on right side
    vfx = PixelLayer()
    draw_thick_arc(vfx, 34, 32, 16, 22, -1.15, 1.15, [hex_rgb("#C84B14"), hex_rgb("#FF9A3C"), hex_rgb("#FFF0B8")], z_base=0.5, glow_canvas=canvas, glow_col=hex_rgb("#FFAA44"))
    draw_thick_arc(vfx, 38, 32, 21, 25, -0.85, 0.85, [hex_rgb("#FF7B29"), hex_rgb("#FFE699")], z_base=0.6)
    vfx.composite_onto(canvas, outline=False)

    # Heavy kite/heater shield tilted dynamically forward
    layer = PixelLayer()
    steel_ramp = [hex_rgb("#2A303C"), hex_rgb("#505C70"), hex_rgb("#8C9BB2"), hex_rgb("#D2DEEE"), hex_rgb("#FFFFFF")]
    gold_ramp = [hex_rgb("#593A12"), hex_rgb("#9E6F24"), hex_rgb("#DAA642"), hex_rgb("#FFE17D"), hex_rgb("#FFF7CC")]
    inner_ramp = [hex_rgb("#1C2C4A"), hex_rgb("#2F4C7E"), hex_rgb("#4C76B8"), hex_rgb("#7EB0F2")]

    # Outer gold rim of shield
    shield_outer = [(16, 14), (36, 11), (45, 19), (43, 39), (28, 52), (14, 41), (12, 23)]
    layer.fill_poly_shaded(shield_outer, gold_ramp, z_base=1.0, rim_col=hex_rgb("#FFE17D"))

    # Inner steel & royal-blue heraldic field
    shield_inner = [(19, 17), (35, 15), (41, 21), (39, 37), (28, 47), (17, 38), (16, 24)]
    layer.fill_poly_shaded(shield_inner, inner_ramp, z_base=1.5, rim_col=hex_rgb("#88B8FF"))

    # Central vertical steel ridge & boss
    ridge = [(26, 16), (31, 16), (31, 45), (27, 45)]
    layer.fill_poly_shaded(ridge, steel_ramp, z_base=2.0)
    layer.fill_disc_shaded(29, 30, 6.2, gold_ramp, z_base=2.5, rim_col=hex_rgb("#FFF0A8"))
    layer.fill_disc_shaded(29, 30, 3.0, [hex_rgb("#802818"), hex_rgb("#E05A2B"), hex_rgb("#FFC168")], z_base=3.0)

    layer.composite_onto(canvas, outline_col=(10, 10, 14), outline=True)

    # Motion speed-lines from left
    for sy, sx0, sx1 in [(20, 7, 14), (28, 6, 12), (37, 7, 14), (44, 10, 16)]:
        for x in range(sx0, sx1):
            canvas[sy, x] = lerp_c(tuple(canvas[sy, x].astype(int)), hex_rgb("#FFD480"), (x - sx0) / max(sx1 - sx0, 1))

    draw_ornate_border(canvas, "vanguard")


def paint_arcane_bolt(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["ARCANE"], cx=35, cy=28, seed=202, sparkles=24)
    add_glow(canvas, 38, 25, 22, hex_rgb("#7A4DFF"), 0.75)
    add_glow(canvas, 42, 22, 12, hex_rgb("#5CEBFF"), 0.85)

    # Swirling arcane vortex / tail
    vfx = PixelLayer()
    tail_ramp = [hex_rgb("#3F1D85"), hex_rgb("#7E42FF"), hex_rgb("#58D8FF"), hex_rgb("#E8FCFF")]
    draw_thick_arc(vfx, 32, 32, 14, 21, 1.9, 3.9, tail_ramp, z_base=0.5, glow_canvas=canvas, glow_col=hex_rgb("#68E8FF"))
    # Diagonal comet trail from bottom-left to top-right
    for i in range(45):
        u = i / 44.0
        px = 13 + u * 27
        py = 50 - u * 27
        w = 1.5 + u * 4.5
        for ox in range(-5, 6):
            for oy in range(-5, 6):
                d = math.hypot(ox, oy)
                if d <= w:
                    col = ramp_color(tail_ramp, min(1.0, u * 0.7 + (1.0 - d / w) * 0.5))
                    vfx.paint_pixel(px + ox, py + oy, col, z=0.8 + u * 0.4)
    vfx.composite_onto(canvas, outline=False)

    # Crystalline faceted Arcane Bolt spearhead
    layer = PixelLayer()
    crystal_ramp = [hex_rgb("#2C186E"), hex_rgb("#6838E8"), hex_rgb("#4AD8FF"), hex_rgb("#B5FAFF"), hex_rgb("#FFFFFF")]
    # Main spearhead
    head = [(49, 14), (39, 35), (32, 31), (28, 24)]
    layer.fill_poly_shaded(head, crystal_ramp, z_base=2.0, rim_col=hex_rgb("#B8F8FF"), center=(39, 24))
    # Side rune fins
    fin1 = [(34, 26), (25, 20), (22, 28), (29, 31)]
    fin2 = [(37, 30), (43, 39), (35, 42), (32, 34)]
    layer.fill_poly_shaded(fin1, crystal_ramp[:4], z_base=1.6)
    layer.fill_poly_shaded(fin2, crystal_ramp[:4], z_base=1.6)
    # Bright core orb
    layer.fill_disc_shaded(38, 25, 4.0, [hex_rgb("#48C8FF"), hex_rgb("#B8FFFF"), hex_rgb("#FFFFFF")], z_base=3.0)
    layer.composite_onto(canvas, outline_col=(12, 8, 28), outline=True)

    draw_ornate_border(canvas, "arcanist")


def paint_precise_shot(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["RANGER"], cx=34, cy=30, seed=303, sparkles=18)
    add_glow(canvas, 34, 30, 22, hex_rgb("#88FF66"), 0.45)

    # Glowing target reticle in top-right
    vfx = PixelLayer()
    ret_ramp = [hex_rgb("#35883C"), hex_rgb("#8CFF66"), hex_rgb("#F2FFD6")]
    draw_thick_arc(vfx, 42, 22, 9, 11.5, 0.0, math.tau, ret_ramp, z_base=0.4, glow_canvas=canvas, glow_col=hex_rgb("#88FF66"))
    # Wind slipstream along arrow path
    draw_thick_arc(vfx, 30, 34, 15, 19, -2.5, -0.4, [hex_rgb("#2E6E40"), hex_rgb("#9EF57A"), hex_rgb("#FFFFFF")], z_base=0.5)
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    wood_ramp = [hex_rgb("#3B2314"), hex_rgb("#734525"), hex_rgb("#AD6D3B"), hex_rgb("#DE9E62")]
    gold_ramp = [hex_rgb("#5E4418"), hex_rgb("#B0832C"), hex_rgb("#F0C85A"), hex_rgb("#FFF5BD")]
    steel_ramp = [hex_rgb("#343E4A"), hex_rgb("#6E8094"), hex_rgb("#BCCAD9"), hex_rgb("#FFFFFF")]
    feather_ramp = [hex_rgb("#1E5C32"), hex_rgb("#48B058"), hex_rgb("#A8F582")]

    # Curved Ranger Bow limbs (arc on left/bottom)
    bow_pts = []
    for i in range(25):
        u = i / 24.0
        ang = math.radians(130 + u * 165)
        r = 18.0 + 2.0 * math.sin(u * math.pi)
        bow_pts.append((28 + math.cos(ang) * r, 35 + math.sin(ang) * r))
    for i in range(24, -1, -1):
        u = i / 24.0
        ang = math.radians(130 + u * 165)
        r = 14.5 + 1.5 * math.sin(u * math.pi)
        bow_pts.append((28 + math.cos(ang) * r, 35 + math.sin(ang) * r))
    layer.fill_poly_shaded(bow_pts, wood_ramp, z_base=1.2, rim_col=hex_rgb("#C9E89C"))

    # Bowstring
    for i in range(36):
        u = i / 35.0
        sx = 16 + u * 23
        sy = 49 - u * 31
        if abs(u - 0.5) < 0.08:
            sx -= 3
            sy += 3
        layer.paint_pixel(sx, sy, hex_rgb("#D8E6D0"), z=1.0)

    # Diagonal Heavy Arrow aiming top-right
    shaft = [(18, 46), (20, 48), (44, 24), (42, 22)]
    layer.fill_poly_shaded(shaft, gold_ramp, z_base=2.0)
    # Broadhead steel tip
    tip = [(50, 14), (44, 27), (41, 23), (37, 20)]
    layer.fill_poly_shaded(tip, steel_ramp, z_base=2.6, rim_col=hex_rgb("#CCFFAA"))
    # Green fletching
    fletch = [(14, 49), (19, 41), (22, 44), (17, 52)]
    layer.fill_poly_shaded(fletch, feather_ramp, z_base=2.2)

    layer.composite_onto(canvas, outline_col=(10, 16, 12), outline=True)
    draw_ornate_border(canvas, "ranger")


def paint_healing_light(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=30, seed=404, sparkles=24)
    add_glow(canvas, 32, 30, 24, hex_rgb("#FFE270"), 0.8)
    add_glow(canvas, 32, 28, 12, hex_rgb("#FFFFFF"), 0.7)

    # Radiant sun halo behind chalice/cross
    vfx = PixelLayer()
    holy_ramp = [hex_rgb("#B87B1E"), hex_rgb("#FFE066"), hex_rgb("#FFFFFF")]
    draw_thick_arc(vfx, 32, 29, 14, 18, 0.0, math.tau, holy_ramp, z_base=0.5, glow_canvas=canvas, glow_col=hex_rgb("#FFE880"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    gold_ramp = [hex_rgb("#634212"), hex_rgb("#B88428"), hex_rgb("#F5CA56"), hex_rgb("#FFF5B8"), hex_rgb("#FFFFFF")]
    ivory_ramp = [hex_rgb("#8C7D6B"), hex_rgb("#D4C9B8"), hex_rgb("#F5F0E6"), hex_rgb("#FFFFFF")]
    wing_ramp = [hex_rgb("#7A6E5D"), hex_rgb("#C9BFA8"), hex_rgb("#FFF8E8"), hex_rgb("#FFFFFF")]

    # Angelic twin wings cradling the sacred cross
    left_wing = [(26, 33), (12, 18), (9, 24), (14, 29), (10, 32), (16, 36), (13, 39), (24, 41)]
    right_wing = [(38, 33), (52, 18), (55, 24), (50, 29), (54, 32), (48, 36), (51, 39), (40, 41)]
    layer.fill_poly_shaded(left_wing, wing_ramp, z_base=1.2, rim_col=hex_rgb("#FFE880"))
    layer.fill_poly_shaded(right_wing, wing_ramp, z_base=1.2, rim_col=hex_rgb("#FFE880"))
    # Feather vane accents
    for fx, fy in [(14, 24), (16, 28), (18, 33), (50, 24), (48, 28), (46, 33)]:
        layer.paint_pixel(fx, fy, hex_rgb("#9E8E78"), z=1.5)
        layer.paint_pixel(fx + (1 if fx < 32 else -1), fy + 1, hex_rgb("#FFFDF5"), z=1.5)

    # Sacred Sunburst Cross
    v_bar = [(29, 13), (35, 13), (35, 49), (29, 49)]
    h_bar = [(19, 25), (45, 25), (45, 31), (19, 31)]
    layer.fill_poly_shaded(v_bar, gold_ramp, z_base=2.0, rim_col=hex_rgb("#FFFFFF"))
    layer.fill_poly_shaded(h_bar, gold_ramp, z_base=2.0, rim_col=hex_rgb("#FFFFFF"))
    # Central luminous gem
    layer.fill_disc_shaded(32, 28, 4.8, [hex_rgb("#FFAE33"), hex_rgb("#FFF099"), hex_rgb("#FFFFFF")], z_base=3.0)

    layer.composite_onto(canvas, outline_col=(20, 14, 8), outline=True)
    draw_ornate_border(canvas, "warden")


def paint_dragon_roar(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["FIRE"], cx=32, cy=32, seed=505, sparkles=24)
    add_glow(canvas, 38, 34, 24, hex_rgb("#FF551A"), 0.8)

    # Sonic flame roar waves & breath stream blasting rightwards
    vfx = PixelLayer()
    fire_ramp = [hex_rgb("#8C190E"), hex_rgb("#E84A1A"), hex_rgb("#FFAA2B"), hex_rgb("#FFF099")]
    for i in range(28):
        u = i / 27.0
        bx = 32 + u * 22
        by = 34 + math.sin(u * 5.0) * 1.5
        rad = 1.5 + u * 4.0
        for ox in range(-5, 6):
            for oy in range(-5, 6):
                if ox * ox + oy * oy <= rad * rad:
                    vfx.paint_pixel(bx + ox, by + oy, ramp_color(fire_ramp, 1.0 - 0.5 * u), z=0.5)
    draw_thick_arc(vfx, 33, 34, 15, 19.5, -0.85, 0.85, fire_ramp, z_base=0.7, glow_canvas=canvas, glow_col=hex_rgb("#FF6622"))
    draw_thick_arc(vfx, 36, 34, 20, 24.5, -0.70, 0.70, fire_ramp[1:], z_base=0.8, glow_canvas=canvas, glow_col=hex_rgb("#FFAA33"))
    vfx.composite_onto(canvas, outline=False)

    # Roaring Drakari Dragon Head (detailed anatomical profile facing right)
    layer = PixelLayer()
    scale_ramp = [hex_rgb("#3B0D0C"), hex_rgb("#8C1E18"), hex_rgb("#D63C24"), hex_rgb("#FF7738"), hex_rgb("#FFBD66")]
    belly_ramp = [hex_rgb("#4A2B18"), hex_rgb("#9E642E"), hex_rgb("#E09E48"), hex_rgb("#FFD988")]
    horn_ramp = [hex_rgb("#261B16"), hex_rgb("#5C4638"), hex_rgb("#A68668"), hex_rgb("#E8CEA8")]

    # Swept-back curved horns & cheek spikes
    horn1 = [(26, 20), (14, 9), (11, 10), (17, 18), (23, 24)]
    horn2 = [(22, 24), (10, 18), (14, 26), (21, 28)]
    cheek1 = [(20, 38), (11, 39), (18, 43)]
    layer.fill_poly_shaded(horn1, horn_ramp, z_base=1.2)
    layer.fill_poly_shaded(horn2, horn_ramp, z_base=1.1)
    layer.fill_poly_shaded(cheek1, horn_ramp, z_base=1.3)

    # Armored throat/neck plates
    neck = [(12, 52), (14, 34), (24, 32), (25, 52)]
    layer.fill_poly_shaded(neck, belly_ramp, z_base=1.4)

    # Upper skull with brow ridge & flared snout
    upper = [(14, 36), (17, 24), (25, 18), (33, 20), (39, 23), (45, 26), (44, 30), (37, 29), (30, 30), (24, 35)]
    layer.fill_poly_shaded(upper, scale_ramp, z_base=2.1, rim_col=hex_rgb("#FFAA44"))

    # Lower roaring jaw with chin spike
    lower = [(22, 41), (32, 39), (42, 42), (40, 46), (31, 47), (24, 49), (18, 46)]
    layer.fill_poly_shaded(lower, scale_ramp[:4], z_base=1.9)

    # Sharp white fangs
    for fx, fy in [(35, 30), (40, 30), (43, 30), (35, 40), (40, 41)]:
        layer.paint_pixel(fx, fy, (255, 245, 225), z=2.6)
        layer.paint_pixel(fx, fy + (1 if fy < 35 else -1), (255, 215, 175), z=2.6)

    # Fierce glowing amber slit eye + brow highlight
    layer.paint_pixel(28, 23, (255, 250, 160), z=3.0)
    layer.paint_pixel(29, 23, (255, 195, 50), z=3.0)
    layer.paint_pixel(27, 22, (255, 150, 80), z=2.9)

    layer.composite_onto(canvas, outline_col=(18, 6, 8), outline=True)
    draw_ornate_border(canvas, "drakari")


def paint_meteor_fall(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["FIRE"], cx=34, cy=34, seed=606, sparkles=28)
    add_glow(canvas, 36, 36, 26, hex_rgb("#FF4D1A"), 0.85)
    add_glow(canvas, 38, 38, 14, hex_rgb("#FFE066"), 0.85)

    # Blazing turbulent meteoric plasma wake from top-left to bottom-right
    vfx = PixelLayer()
    plasma_ramp = [hex_rgb("#5A0D0A"), hex_rgb("#C82E14"), hex_rgb("#FF8A22"), hex_rgb("#FFF099")]
    for i in range(52):
        u = i / 51.0
        px = 10 + u * 27 + math.sin(u * 12.0) * 1.4
        py = 10 + u * 27 + math.cos(u * 10.0) * 1.4
        rad = 1.8 + u * 9.5 + math.sin(u * 18.0) * 1.2
        for ox in range(-12, 13):
            for oy in range(-12, 13):
                d = math.hypot(ox, oy)
                if d <= rad:
                    t = min(1.0, (1.0 - d / rad) * 0.72 + u * 0.38)
                    vfx.paint_pixel(px + ox, py + oy, ramp_color(plasma_ramp, t), z=0.6 + u * 0.5)
    # Impact shockwave ring at bottom-right
    draw_thick_arc(vfx, 38, 39, 13, 17, -0.5, 3.6, plasma_ramp[1:], z_base=0.95, glow_canvas=canvas, glow_col=hex_rgb("#FFAA33"))
    vfx.composite_onto(canvas, outline=False)

    # Craggy Molten Obsidian Meteor Core
    layer = PixelLayer()
    rock_ramp = [hex_rgb("#1E0F12"), hex_rgb("#4A1E1B"), hex_rgb("#96381F"), hex_rgb("#FF7E24"), hex_rgb("#FFE88A")]
    meteor_poly = [(27, 25), (34, 21), (42, 23), (48, 29), (50, 38), (46, 46), (37, 49), (28, 45), (24, 36)]
    layer.fill_poly_shaded(meteor_poly, rock_ramp, z_base=2.0, rim_col=hex_rgb("#FFE070"), center=(37, 35))

    # Glowing magma fissures across the meteor
    cracks = [
        (30, 29), (32, 31), (34, 33), (36, 35), (39, 36), (42, 39), (44, 42),
        (37, 36), (36, 40), (35, 43), (34, 46),
        (38, 34), (41, 32), (44, 31),
    ]
    for cx, cy in cracks:
        layer.paint_pixel(cx, cy, hex_rgb("#FFF7B2"), z=2.8)
        layer.paint_pixel(cx + 1, cy, hex_rgb("#FF9426"), z=2.7)
        layer.paint_pixel(cx, cy + 1, hex_rgb("#FF661A"), z=2.7)

    layer.composite_onto(canvas, outline_col=(20, 8, 6), outline=True)
    draw_ornate_border(canvas, "ultimate", is_ultimate=True)


PILOT_PAINTERS = {
    "shield_bash": paint_shield_bash,
    "arcane_bolt": paint_arcane_bolt,
    "precise_shot": paint_precise_shot,
    "healing_light": paint_healing_light,
    "dragon_roar": paint_dragon_roar,
    "meteor_fall": paint_meteor_fall,
}

def render_icon(skill_id, painter_fn):
    canvas = np.zeros((SIZE, SIZE, 3), dtype=np.float32)
    painter_fn(canvas)
    rgb = np.clip(canvas, 0, 255).astype(np.uint8)
    img64 = Image.fromarray(rgb, mode="RGB").convert("RGBA")
    # Downscale to 32x32 using LANCZOS for crisp painterly downscale, or NEAREST?
    # LANCZOS preserves rich painterly shading at 32x32; let's check both look clean.
    img32 = img64.resize((32, 32), Image.Resampling.LANCZOS)
    return img64, img32

def build_pilot():
    dir64 = PILOT_DIR / "64x64"
    dir32 = PILOT_DIR / "32x32"
    dir64.mkdir(parents=True, exist_ok=True)
    dir32.mkdir(parents=True, exist_ok=True)

    sheet = Image.new("RGBA", (64 * 6 + 7 * 12, 160), (14, 16, 24, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (sid, fn) in enumerate(PILOT_PAINTERS.items()):
        img64, img32 = render_icon(sid, fn)
        img64.save(dir64 / f"{sid}.png")
        img32.save(dir32 / f"{sid}.png")
        # Also save flat in pilot/ for convenience
        img64.save(PILOT_DIR / f"{sid}_64.png")
        img32.save(PILOT_DIR / f"{sid}_32.png")

        x_off = 12 + idx * (64 + 12)
        sheet.paste(img64, (x_off, 16))
        sheet.paste(img32, (x_off + 16, 94))
        draw.text((x_off, 134), sid[:10], fill=(225, 200, 140, 255))

    sheet.save(PILOT_DIR / "pilot_contact_sheet.png")
    print(f"Pilot complete: {len(PILOT_PAINTERS)} icons -> {PILOT_DIR}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot:
        build_pilot()
