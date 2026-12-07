"""
ASHEN REALMS M3-UX-S0 R3 — Full 31 Skill Icons + 7 Visual States Generator (64x64 Crisp RGBA)
Imports painterly engine from build_r3_skill_icons.py and produces:
- All 31 skills in r3/textures/skills/64x64/<id>.png
- All 31 skills in prototype_pack_r3/assets/ashen/textures/item/skill/<id>.png
- 7 visual state overlays + applied state previews
- MC 1.21.4 item model & items JSONs for prototype_pack_r3/
- Contact sheets for QA inspection
"""

import json
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_r3_skill_icons as eng

SIZE = eng.SIZE
hex_rgb = eng.hex_rgb
lerp_c = eng.lerp_c
ramp_color = eng.ramp_color
add_glow = eng.add_glow
apply_vignette_and_rays = eng.apply_vignette_and_rays
PixelLayer = eng.PixelLayer
draw_thick_arc = eng.draw_thick_arc
draw_ornate_border = eng.draw_ornate_border
BG_PRESETS = eng.BG_PRESETS

# Add extra border & background presets for remaining races/utilities
eng.BORDER_THEMES.update({
    "human": {
        "dark": hex_rgb("#1B1D26"), "mid": hex_rgb("#5A73A8"), "hi": hex_rgb("#C9DAFF"),
        "gem": hex_rgb("#F2C94C"), "gem_hi": hex_rgb("#FFF7C2"),
    },
    "high_elf": {
        "dark": hex_rgb("#11211E"), "mid": hex_rgb("#3C8C78"), "hi": hex_rgb("#A8FFE8"),
        "gem": hex_rgb("#66FFE0"), "gem_hi": hex_rgb("#FFFFFF"),
    },
    "dwarf": {
        "dark": hex_rgb("#211914"), "mid": hex_rgb("#8C6239"), "hi": hex_rgb("#E8B97E"),
        "gem": hex_rgb("#FF9E3B"), "gem_hi": hex_rgb("#FFE7B3"),
    },
    "beastfolk": {
        "dark": hex_rgb("#211810"), "mid": hex_rgb("#8C5828"), "hi": hex_rgb("#E8AE68"),
        "gem": hex_rgb("#FF7B29"), "gem_hi": hex_rgb("#FFE59E"),
    },
    "umbrakin": {
        "dark": hex_rgb("#160E24"), "mid": hex_rgb("#6638A6"), "hi": hex_rgb("#C99EFF"),
        "gem": hex_rgb("#B84DFF"), "gem_hi": hex_rgb("#F4DBFF"),
    },
    "seraphim": {
        "dark": hex_rgb("#241F16"), "mid": hex_rgb("#D4AF37"), "hi": hex_rgb("#FFF6C9"),
        "gem": hex_rgb("#FFF080"), "gem_hi": hex_rgb("#FFFFFF"),
    },
})

# ---------------------------------------------------------------------------
# Remaining 25 Skill Painters (+ improved dragon_roar)
# ---------------------------------------------------------------------------
def paint_basic_vanguard(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=32, cy=32, seed=11, sparkles=14)
    add_glow(canvas, 34, 28, 22, hex_rgb("#FF9E44"), 0.5)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 28, 34, 15, 22, -1.9, 0.4, [hex_rgb("#9E3814"), hex_rgb("#FF8C2B"), hex_rgb("#FFF0A8")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#FFAA44"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    steel = [hex_rgb("#2B3340"), hex_rgb("#5D6C82"), hex_rgb("#9EB0C7"), hex_rgb("#E1ECF7"), hex_rgb("#FFFFFF")]
    gold = [hex_rgb("#5C3D14"), hex_rgb("#AA7828"), hex_rgb("#E8B84B"), hex_rgb("#FFF2A6")]
    leather = [hex_rgb("#3B2012"), hex_rgb("#784223"), hex_rgb("#B36B3C")]
    # Diagonal broadsword
    blade = [(49, 13), (51, 15), (27, 41), (23, 37)]
    guard = [(19, 32), (32, 45), (29, 48), (16, 35)]
    grip = [(18, 40), (22, 44), (15, 51), (11, 47)]
    layer.fill_poly_shaded(blade, steel, z_base=2.0, rim_col=hex_rgb("#FFE599"))
    layer.fill_poly_shaded(guard, gold, z_base=2.4)
    layer.fill_poly_shaded(grip, leather, z_base=1.8)
    layer.fill_disc_shaded(13, 49, 3.0, gold, z_base=2.5)
    layer.composite_onto(canvas, outline_col=(10, 10, 14), outline=True)
    draw_ornate_border(canvas, "vanguard")


def paint_heavy_strike(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=34, cy=34, seed=13, sparkles=18)
    add_glow(canvas, 34, 36, 24, hex_rgb("#FF661A"), 0.7)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 30, 32, 16, 24, -1.5, 0.9, [hex_rgb("#8C1E0E"), hex_rgb("#FF6B1A"), hex_rgb("#FFF2A6")], z_base=0.7, glow_canvas=canvas, glow_col=hex_rgb("#FF7722"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    steel = [hex_rgb("#262D38"), hex_rgb("#5A687D"), hex_rgb("#A6B8CE"), hex_rgb("#EDF4FC"), hex_rgb("#FFFFFF")]
    gold = [hex_rgb("#634212"), hex_rgb("#B88428"), hex_rgb("#F5C856"), hex_rgb("#FFF5B8")]
    # Massive greatsword plunging down-right
    blade = [(15, 13), (22, 12), (48, 42), (49, 50), (41, 49)]
    guard = [(14, 24), (27, 13), (29, 16), (17, 27)]
    grip = [(12, 12), (17, 17), (14, 20), (9, 15)]
    layer.fill_poly_shaded(blade, steel, z_base=2.0, rim_col=hex_rgb("#FFBB55"))
    layer.fill_poly_shaded(guard, gold, z_base=2.5)
    layer.fill_poly_shaded(grip, gold, z_base=1.9)
    layer.composite_onto(canvas, outline_col=(14, 8, 8), outline=True)
    draw_ornate_border(canvas, "vanguard")


def paint_iron_wall(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=32, cy=32, seed=14, sparkles=14)
    add_glow(canvas, 32, 32, 22, hex_rgb("#88B8FF"), 0.5)
    layer = PixelLayer()
    iron = [hex_rgb("#232833"), hex_rgb("#485266"), hex_rgb("#7C8BA6"), hex_rgb("#B8C6DB"), hex_rgb("#E8F0FA")]
    gold = [hex_rgb("#5C4014"), hex_rgb("#A87928"), hex_rgb("#E6B84C"), hex_rgb("#FFF0A6")]
    # Tower shield / fortress wall with battlements
    wall = [(14, 15), (20, 15), (20, 19), (26, 19), (26, 15), (38, 15), (38, 19), (44, 19), (44, 15), (50, 15), (50, 46), (32, 52), (14, 46)]
    layer.fill_poly_shaded(wall, iron, z_base=1.6, rim_col=hex_rgb("#A8C8FF"))
    crest = [(27, 25), (37, 25), (37, 41), (32, 46), (27, 41)]
    layer.fill_poly_shaded(crest, gold, z_base=2.2)
    layer.composite_onto(canvas, outline_col=(10, 12, 16), outline=True)
    draw_ornate_border(canvas, "vanguard")


def paint_counter_stance(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=32, cy=32, seed=15, sparkles=20)
    add_glow(canvas, 32, 30, 18, hex_rgb("#FFE066"), 0.8)
    layer = PixelLayer()
    steel = [hex_rgb("#2C3542"), hex_rgb("#65758C"), hex_rgb("#AEBFCF"), hex_rgb("#FFFFFF")]
    gold = [hex_rgb("#6E4814"), hex_rgb("#C8902E"), hex_rgb("#FFE066"), hex_rgb("#FFFFFF")]
    # Two crossed blades
    b1 = [(14, 48), (17, 50), (49, 16), (46, 14)]
    b2 = [(50, 48), (47, 50), (15, 16), (18, 14)]
    layer.fill_poly_shaded(b1, steel, z_base=1.8)
    layer.fill_poly_shaded(b2, steel, z_base=2.0)
    # Central clash starburst
    layer.fill_disc_shaded(32, 31, 6.0, gold, z_base=2.8)
    layer.composite_onto(canvas, outline_col=(12, 10, 14), outline=True)
    draw_ornate_border(canvas, "vanguard")


def paint_unbreakable(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["PHYSICAL_WAR"], cx=32, cy=32, seed=17, sparkles=24)
    add_glow(canvas, 32, 32, 26, hex_rgb("#FFAE2B"), 0.85)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 32, 32, 18, 22, 0.0, math.tau, [hex_rgb("#B86B14"), hex_rgb("#FFD452"), hex_rgb("#FFFFFF")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#FFCC44"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    gold = [hex_rgb("#5C3B0E"), hex_rgb("#B57E22"), hex_rgb("#F7CB4D"), hex_rgb("#FFF6B8"), hex_rgb("#FFFFFF")]
    steel = [hex_rgb("#2E3542"), hex_rgb("#68778E"), hex_rgb("#B8C7DB"), hex_rgb("#FFFFFF")]
    # Winged Aegis Shield
    lw = [(22, 30), (10, 18), (11, 28), (19, 36)]
    rw = [(42, 30), (54, 18), (53, 28), (45, 36)]
    layer.fill_poly_shaded(lw, gold, z_base=1.4)
    layer.fill_poly_shaded(rw, gold, z_base=1.4)
    shield = [(21, 16), (43, 16), (45, 34), (32, 50), (19, 34)]
    layer.fill_poly_shaded(shield, steel, z_base=2.0, rim_col=hex_rgb("#FFE880"))
    crown = [(25, 19), (32, 12), (39, 19), (36, 24), (28, 24)]
    layer.fill_poly_shaded(crown, gold, z_base=2.5)
    layer.fill_disc_shaded(32, 33, 5.0, gold, z_base=2.8)
    layer.composite_onto(canvas, outline_col=(18, 10, 6), outline=True)
    draw_ornate_border(canvas, "ultimate", is_ultimate=True)


def paint_basic_arcanist(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["ARCANE"], cx=32, cy=30, seed=21, sparkles=22)
    add_glow(canvas, 34, 28, 20, hex_rgb("#7A52FF"), 0.8)
    layer = PixelLayer()
    wood = [hex_rgb("#361E3B"), hex_rgb("#6E3D75"), hex_rgb("#A866B0")]
    orb = [hex_rgb("#2B196E"), hex_rgb("#6E44FF"), hex_rgb("#5CEBFF"), hex_rgb("#FFFFFF")]
    staff = [(14, 50), (18, 52), (35, 31), (31, 29)]
    layer.fill_poly_shaded(staff, wood, z_base=1.5)
    layer.fill_disc_shaded(37, 25, 8.5, orb, z_base=2.4, rim_col=hex_rgb("#B8F8FF"))
    layer.composite_onto(canvas, outline_col=(12, 8, 26), outline=True)
    draw_ornate_border(canvas, "arcanist")


def paint_flame_burst(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["FIRE"], cx=32, cy=32, seed=23, sparkles=24)
    add_glow(canvas, 32, 32, 24, hex_rgb("#FF4D1A"), 0.85)
    layer = PixelLayer()
    fire = [hex_rgb("#6E100C"), hex_rgb("#C92C14"), hex_rgb("#FF8822"), hex_rgb("#FFE57F"), hex_rgb("#FFFFFF")]
    # Multi-tongue flame burst star
    pts = []
    for i in range(16):
        ang = i * math.tau / 16.0
        r = 21.0 if i % 2 == 0 else 11.5
        pts.append((32 + math.cos(ang) * r, 32 + math.sin(ang) * r))
    layer.fill_poly_shaded(pts, fire, z_base=1.8, rim_col=hex_rgb("#FFF099"), center=(32, 32))
    layer.fill_disc_shaded(32, 32, 7.5, [hex_rgb("#FF9922"), hex_rgb("#FFF299"), hex_rgb("#FFFFFF")], z_base=2.5)
    layer.composite_onto(canvas, outline_col=(20, 6, 6), outline=True)
    draw_ornate_border(canvas, "arcanist")


def paint_frost_nova(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["FROST"], cx=32, cy=32, seed=24, sparkles=24)
    add_glow(canvas, 32, 32, 24, hex_rgb("#4EE8FF"), 0.8)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 32, 32, 15, 19, 0.0, math.tau, [hex_rgb("#1E5C8C"), hex_rgb("#70E8FF"), hex_rgb("#FFFFFF")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#7BE8FF"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    ice = [hex_rgb("#18426E"), hex_rgb("#3C8AC8"), hex_rgb("#8CEBFF"), hex_rgb("#E8FCFF"), hex_rgb("#FFFFFF")]
    # 6-pointed crystalline ice star
    pts = []
    for i in range(12):
        ang = i * math.tau / 12.0 - math.pi / 2
        r = 21.0 if i % 2 == 0 else 8.0
        pts.append((32 + math.cos(ang) * r, 32 + math.sin(ang) * r))
    layer.fill_poly_shaded(pts, ice, z_base=2.0, rim_col=hex_rgb("#FFFFFF"), center=(32, 32))
    layer.fill_disc_shaded(32, 32, 4.5, ice[2:], z_base=2.6)
    layer.composite_onto(canvas, outline_col=(8, 18, 34), outline=True)
    draw_ornate_border(canvas, "arcanist")


def paint_arcane_shield(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["ARCANE"], cx=32, cy=32, seed=25, sparkles=22)
    add_glow(canvas, 32, 32, 24, hex_rgb("#5CEBFF"), 0.75)
    layer = PixelLayer()
    arc = [hex_rgb("#221C5E"), hex_rgb("#5A44CC"), hex_rgb("#4EE8FF"), hex_rgb("#D6FCFF")]
    hex_pts = [(32 + math.cos(i * math.tau / 6 - math.pi / 6) * 20, 32 + math.sin(i * math.tau / 6 - math.pi / 6) * 20) for i in range(6)]
    layer.fill_poly_shaded(hex_pts, arc, z_base=1.6, rim_col=hex_rgb("#B8F8FF"), center=(32, 32))
    inner_hex = [(32 + math.cos(i * math.tau / 6 - math.pi / 6) * 11, 32 + math.sin(i * math.tau / 6 - math.pi / 6) * 11) for i in range(6)]
    layer.fill_poly_shaded(inner_hex, [hex_rgb("#4EE8FF"), hex_rgb("#C9FAFF"), hex_rgb("#FFFFFF")], z_base=2.2, center=(32, 32))
    layer.composite_onto(canvas, outline_col=(12, 10, 30), outline=True)
    draw_ornate_border(canvas, "arcanist")


def paint_basic_ranger(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["RANGER"], cx=32, cy=32, seed=31, sparkles=16)
    add_glow(canvas, 34, 30, 18, hex_rgb("#8CE058"), 0.45)
    layer = PixelLayer()
    wood = [hex_rgb("#3D2414"), hex_rgb("#824F2B"), hex_rgb("#C28048")]
    steel = [hex_rgb("#3A4554"), hex_rgb("#7C8FA6"), hex_rgb("#D6E4F2"), hex_rgb("#FFFFFF")]
    leaf = [hex_rgb("#246635"), hex_rgb("#54BD5E"), hex_rgb("#B8FA8C")]
    shaft = [(14, 48), (16, 50), (45, 21), (43, 19)]
    tip = [(51, 13), (45, 25), (39, 19)]
    fletch = [(11, 50), (17, 40), (21, 44), (14, 53)]
    layer.fill_poly_shaded(shaft, wood, z_base=1.8)
    layer.fill_poly_shaded(tip, steel, z_base=2.4, rim_col=hex_rgb("#C9FF9E"))
    layer.fill_poly_shaded(fletch, leaf, z_base=2.0)
    layer.composite_onto(canvas, outline_col=(10, 16, 12), outline=True)
    draw_ornate_border(canvas, "ranger")


def paint_rapid_volley(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["RANGER"], cx=32, cy=32, seed=33, sparkles=20)
    add_glow(canvas, 34, 30, 22, hex_rgb("#9EF57A"), 0.55)
    layer = PixelLayer()
    gold = [hex_rgb("#6E5019"), hex_rgb("#C29234"), hex_rgb("#F7D468")]
    steel = [hex_rgb("#485566"), hex_rgb("#9EB0C4"), hex_rgb("#FFFFFF")]
    leaf = [hex_rgb("#246635"), hex_rgb("#5CE068"), hex_rgb("#D6FFB8")]
    for idx, (ox, oy) in enumerate([(-8, -8), (0, 0), (8, 8), (-4, 8), (8, -4)]):
        x0, y0 = 18 + ox, 44 + oy
        x1, y1 = 42 + ox, 20 + oy
        shaft = [(x0, y0), (x0 + 2, y0 + 2), (x1 + 2, y1 + 2), (x1, y1)]
        tip = [(x1 + 5, y1 - 5), (x1 + 2, y1 + 3), (x1 - 3, y1 - 2)]
        fletch = [(x0 - 3, y0 + 3), (x0 + 1, y0 - 2), (x0 + 3, y0 + 1)]
        layer.fill_poly_shaded(shaft, gold, z_base=1.5 + idx * 0.1)
        layer.fill_poly_shaded(tip, steel, z_base=1.8 + idx * 0.1)
        layer.fill_poly_shaded(fletch, leaf, z_base=1.6 + idx * 0.1)
    layer.composite_onto(canvas, outline_col=(10, 16, 12), outline=True)
    draw_ornate_border(canvas, "ranger")


def paint_hunter_trap(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["RANGER"], cx=32, cy=32, seed=34, sparkles=16)
    add_glow(canvas, 32, 32, 20, hex_rgb("#FF8822"), 0.45)
    layer = PixelLayer()
    iron = [hex_rgb("#232730"), hex_rgb("#4E586B"), hex_rgb("#8F9EB5"), hex_rgb("#D6E0EE")]
    gold = [hex_rgb("#6E4414"), hex_rgb("#C8862B"), hex_rgb("#FFE070")]
    # Serrated bear-trap jaws
    top_jaw = [(12, 30), (18, 17), (32, 14), (46, 17), (52, 30), (46, 30), (42, 21), (32, 19), (22, 21), (18, 30)]
    bot_jaw = [(12, 34), (18, 47), (32, 50), (46, 47), (52, 34), (46, 34), (42, 43), (32, 45), (22, 43), (18, 34)]
    layer.fill_poly_shaded(top_jaw, iron, z_base=1.8)
    layer.fill_poly_shaded(bot_jaw, iron, z_base=1.8)
    layer.fill_disc_shaded(32, 32, 5.5, gold, z_base=2.4)
    # Teeth
    for tx in [22, 28, 36, 42]:
        layer.paint_pixel(tx, 29, (240, 248, 255), z=2.5)
        layer.paint_pixel(tx, 35, (240, 248, 255), z=2.5)
    layer.composite_onto(canvas, outline_col=(10, 12, 14), outline=True)
    draw_ornate_border(canvas, "ranger")


def paint_shadow_step(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["SHADOW"], cx=34, cy=30, seed=35, sparkles=22)
    add_glow(canvas, 36, 30, 22, hex_rgb("#A866FF"), 0.65)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 28, 34, 14, 20, -2.2, 0.3, [hex_rgb("#35185C"), hex_rgb("#8C52E8"), hex_rgb("#E0C4FF")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#B975FF"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    cloak = [hex_rgb("#1C142E"), hex_rgb("#483270"), hex_rgb("#8A66CC"), hex_rgb("#DEC9FF")]
    # Hooded leaping phantom silhouette
    hood = [(30, 13), (40, 14), (43, 24), (30, 25)]
    cape = [(29, 24), (42, 24), (48, 45), (35, 42), (24, 51), (15, 42)]
    layer.fill_poly_shaded(cape, cloak, z_base=1.6, rim_col=hex_rgb("#D8B8FF"))
    layer.fill_poly_shaded(hood, cloak, z_base=2.2, rim_col=hex_rgb("#FFFFFF"))
    layer.paint_pixel(37, 19, hex_rgb("#78F0FF"), z=2.8)
    layer.paint_pixel(38, 19, hex_rgb("#FFFFFF"), z=2.8)
    layer.composite_onto(canvas, outline_col=(12, 8, 20), outline=True)
    draw_ornate_border(canvas, "ranger")


def paint_rain_of_arrows(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["RANGER"], cx=32, cy=32, seed=37, sparkles=24)
    add_glow(canvas, 32, 32, 24, hex_rgb("#B8FF66"), 0.65)
    layer = PixelLayer()
    gold = [hex_rgb("#6B4B14"), hex_rgb("#C89632"), hex_rgb("#FFE57A"), hex_rgb("#FFFFFF")]
    leaf = [hex_rgb("#246E36"), hex_rgb("#68E06C"), hex_rgb("#D9FFB8")]
    # 6 downward-diagonal rain of arrows
    coords = [(18, 14), (30, 12), (42, 14), (24, 24), (36, 24), (48, 22)]
    for i, (x0, y0) in enumerate(coords):
        x1, y1 = x0 - 7, y0 + 22
        shaft = [(x0, y0), (x0 + 2, y0), (x1 + 2, y1), (x1, y1)]
        tip = [(x1 - 1, y1 + 5), (x1 - 2, y1 - 1), (x1 + 3, y1)]
        fletch = [(x0 - 1, y0 - 3), (x0 + 3, y0 - 3), (x0 + 1, y0 + 2)]
        layer.fill_poly_shaded(shaft, gold, z_base=1.6 + i * 0.05)
        layer.fill_poly_shaded(tip, [hex_rgb("#6E8299"), hex_rgb("#E8F4FF"), hex_rgb("#FFFFFF")], z_base=1.9 + i * 0.05)
        layer.fill_poly_shaded(fletch, leaf, z_base=1.7 + i * 0.05)
    layer.composite_onto(canvas, outline_col=(10, 16, 12), outline=True)
    draw_ornate_border(canvas, "ultimate", is_ultimate=True)


def paint_basic_warden(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=30, seed=41, sparkles=20)
    add_glow(canvas, 36, 26, 22, hex_rgb("#FFE066"), 0.75)
    layer = PixelLayer()
    gold = [hex_rgb("#5E3E12"), hex_rgb("#B58024"), hex_rgb("#F5C84E"), hex_rgb("#FFF6B8"), hex_rgb("#FFFFFF")]
    handle = [(13, 49), (16, 51), (35, 31), (32, 29)]
    layer.fill_poly_shaded(handle, gold[:4], z_base=1.6)
    # Radiant flanged mace head
    mace = [(29, 23), (36, 13), (45, 16), (48, 25), (39, 34)]
    layer.fill_poly_shaded(mace, gold, z_base=2.2, rim_col=hex_rgb("#FFFFFF"))
    layer.fill_disc_shaded(39, 23, 4.0, [hex_rgb("#FFAE33"), hex_rgb("#FFF5A8"), hex_rgb("#FFFFFF")], z_base=2.8)
    layer.composite_onto(canvas, outline_col=(20, 14, 8), outline=True)
    draw_ornate_border(canvas, "warden")


def paint_sacred_shield(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=32, seed=43, sparkles=22)
    add_glow(canvas, 32, 32, 24, hex_rgb("#FFE270"), 0.75)
    layer = PixelLayer()
    gold = [hex_rgb("#634212"), hex_rgb("#B88428"), hex_rgb("#F5CA56"), hex_rgb("#FFF5B8"), hex_rgb("#FFFFFF")]
    ivory = [hex_rgb("#8C7D6B"), hex_rgb("#D4C9B8"), hex_rgb("#FFF9EB"), hex_rgb("#FFFFFF")]
    shield = [(17, 15), (47, 15), (46, 36), (32, 50), (18, 36)]
    layer.fill_poly_shaded(shield, gold, z_base=1.8, rim_col=hex_rgb("#FFFFFF"))
    inner = [(21, 19), (43, 19), (42, 34), (32, 45), (22, 34)]
    layer.fill_poly_shaded(inner, ivory, z_base=2.1)
    # Sun emblem
    layer.fill_disc_shaded(32, 30, 5.5, gold[1:], z_base=2.6)
    layer.composite_onto(canvas, outline_col=(20, 14, 8), outline=True)
    draw_ornate_border(canvas, "warden")


def paint_purifying_wave(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=32, seed=44, sparkles=24)
    add_glow(canvas, 32, 32, 25, hex_rgb("#FFE875"), 0.85)
    vfx = PixelLayer()
    holy = [hex_rgb("#B87B1E"), hex_rgb("#FFE066"), hex_rgb("#FFFFFF")]
    draw_thick_arc(vfx, 32, 32, 17, 21.5, 0.0, math.tau, holy, z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#FFE880"))
    draw_thick_arc(vfx, 32, 32, 10, 13.5, 0.0, math.tau, holy, z_base=0.8)
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    gold = [hex_rgb("#B58024"), hex_rgb("#FFE066"), hex_rgb("#FFFFFF")]
    # 8-petal lotus / sunburst core
    pts = []
    for i in range(16):
        ang = i * math.tau / 16.0
        r = 12.0 if i % 2 == 0 else 5.5
        pts.append((32 + math.cos(ang) * r, 32 + math.sin(ang) * r))
    layer.fill_poly_shaded(pts, gold, z_base=2.0, center=(32, 32))
    layer.composite_onto(canvas, outline_col=(22, 16, 8), outline=True)
    draw_ornate_border(canvas, "warden")


def paint_guardian_bond(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=32, seed=45, sparkles=20)
    add_glow(canvas, 32, 32, 22, hex_rgb("#FFE066"), 0.7)
    layer = PixelLayer()
    gold = [hex_rgb("#634212"), hex_rgb("#B88428"), hex_rgb("#F5CA56"), hex_rgb("#FFF5B8"), hex_rgb("#FFFFFF")]
    # Two interlocked sacred rings / shields
    draw_thick_arc(layer, 24, 32, 8, 12.5, 0.0, math.tau, gold, z_base=1.8)
    draw_thick_arc(layer, 40, 32, 8, 12.5, 0.0, math.tau, gold, z_base=2.2)
    layer.fill_disc_shaded(32, 32, 4.0, [hex_rgb("#FFAE33"), hex_rgb("#FFF5A8"), hex_rgb("#FFFFFF")], z_base=2.8)
    layer.composite_onto(canvas, outline_col=(20, 14, 8), outline=True)
    draw_ornate_border(canvas, "warden")


def paint_divine_sanctuary(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=30, seed=47, sparkles=28)
    add_glow(canvas, 32, 28, 26, hex_rgb("#FFF099"), 0.9)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 32, 32, 18, 22, 0.0, math.tau, [hex_rgb("#C88A24"), hex_rgb("#FFE875"), hex_rgb("#FFFFFF")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#FFF099"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    gold = [hex_rgb("#634212"), hex_rgb("#B88428"), hex_rgb("#F5CA56"), hex_rgb("#FFF5B8"), hex_rgb("#FFFFFF")]
    ivory = [hex_rgb("#A69882"), hex_rgb("#E8DFCF"), hex_rgb("#FFFFFF")]
    # Cathedral sanctuary arch & radiant sun-pillar
    pillar = [(26, 12), (38, 12), (38, 49), (26, 49)]
    dome = [(14, 48), (16, 30), (24, 20), (32, 17), (40, 20), (48, 30), (50, 48), (44, 48), (42, 32), (32, 24), (22, 32), (20, 48)]
    layer.fill_poly_shaded(pillar, ivory, z_base=1.4, rim_col=hex_rgb("#FFFFFF"))
    layer.fill_poly_shaded(dome, gold, z_base=2.2, rim_col=hex_rgb("#FFFFFF"))
    layer.fill_disc_shaded(32, 34, 5.0, gold[1:], z_base=2.8)
    layer.composite_onto(canvas, outline_col=(20, 14, 8), outline=True)
    draw_ornate_border(canvas, "ultimate", is_ultimate=True)


def paint_human_resolve(canvas):
    apply_vignette_and_rays(canvas, hex_rgb("#111724"), hex_rgb("#2C426B"), hex_rgb("#F5C856"), cx=32, cy=32, seed=61, sparkles=18)
    add_glow(canvas, 32, 30, 22, hex_rgb("#F5C856"), 0.65)
    layer = PixelLayer()
    gold = [hex_rgb("#5C4014"), hex_rgb("#B08228"), hex_rgb("#F2C94C"), hex_rgb("#FFF6B8")]
    steel = [hex_rgb("#2E3847"), hex_rgb("#697B94"), hex_rgb("#B8C9DE"), hex_rgb("#FFFFFF")]
    # Raised armored gauntlet + royal banner crest
    banner = [(18, 13), (46, 13), (46, 42), (32, 51), (18, 42)]
    layer.fill_poly_shaded(banner, [hex_rgb("#1A2D54"), hex_rgb("#2D5299"), hex_rgb("#4E7ED9")], z_base=1.4, rim_col=hex_rgb("#F2C94C"))
    fist = [(24, 24), (40, 24), (41, 35), (36, 38), (36, 46), (28, 46), (28, 38), (23, 35)]
    layer.fill_poly_shaded(fist, steel, z_base=2.2, rim_col=hex_rgb("#FFE588"))
    crown = [(25, 22), (28, 17), (32, 20), (36, 17), (39, 22)]
    layer.fill_poly_shaded(crown, gold, z_base=2.5)
    layer.composite_onto(canvas, outline_col=(10, 12, 18), outline=True)
    draw_ornate_border(canvas, "human")


def paint_elven_focus(canvas):
    apply_vignette_and_rays(canvas, hex_rgb("#0B1C1A"), hex_rgb("#1B5248"), hex_rgb("#66FFE0"), cx=32, cy=32, seed=62, sparkles=24)
    add_glow(canvas, 32, 32, 22, hex_rgb("#66FFE0"), 0.75)
    layer = PixelLayer()
    silver = [hex_rgb("#2E4047"), hex_rgb("#6A8B96"), hex_rgb("#BCE3EC"), hex_rgb("#FFFFFF")]
    gem = [hex_rgb("#1A6E5C"), hex_rgb("#42D9B3"), hex_rgb("#B8FFF0"), hex_rgb("#FFFFFF")]
    # Crescent elven moon + radiant astral star
    crescent = [(34, 13), (22, 18), (17, 32), (22, 46), (34, 51), (26, 42), (25, 32), (26, 22)]
    layer.fill_poly_shaded(crescent, silver, z_base=1.8, rim_col=hex_rgb("#B8FFF0"))
    star = [(39, 21), (42, 29), (50, 32), (42, 35), (39, 43), (36, 35), (28, 32), (36, 29)]
    layer.fill_poly_shaded(star, gem, z_base=2.4, center=(39, 32))
    layer.composite_onto(canvas, outline_col=(8, 18, 16), outline=True)
    draw_ornate_border(canvas, "high_elf")


def paint_mountain_stance(canvas):
    apply_vignette_and_rays(canvas, hex_rgb("#1C140F"), hex_rgb("#4F3422"), hex_rgb("#FF9E3B"), cx=32, cy=32, seed=63, sparkles=16)
    add_glow(canvas, 32, 32, 22, hex_rgb("#FF9E3B"), 0.55)
    layer = PixelLayer()
    stone = [hex_rgb("#292524"), hex_rgb("#574E4A"), hex_rgb("#8C7E77"), hex_rgb("#C9BEB7")]
    gold = [hex_rgb("#634014"), hex_rgb("#BA7F28"), hex_rgb("#FFB84D"), hex_rgb("#FFF0B8")]
    # Runic mountain peak + anvil base
    peak = [(12, 46), (24, 18), (32, 13), (40, 18), (52, 46)]
    layer.fill_poly_shaded(peak, stone, z_base=1.6, rim_col=hex_rgb("#FFB84D"))
    anvil = [(18, 33), (46, 33), (43, 39), (38, 41), (40, 48), (24, 48), (26, 41), (21, 39)]
    layer.fill_poly_shaded(anvil, gold, z_base=2.3)
    layer.composite_onto(canvas, outline_col=(14, 10, 8), outline=True)
    draw_ornate_border(canvas, "dwarf")


def paint_predator_instinct(canvas):
    apply_vignette_and_rays(canvas, hex_rgb("#1C130C"), hex_rgb("#523118"), hex_rgb("#FF882B"), cx=32, cy=32, seed=65, sparkles=18)
    add_glow(canvas, 32, 30, 22, hex_rgb("#FF7722"), 0.65)
    layer = PixelLayer()
    claw = [hex_rgb("#6E1A0E"), hex_rgb("#D94B1A"), hex_rgb("#FFA838"), hex_rgb("#FFF2A6")]
    # Triple diagonal beast claw slashes
    for ox in [-10, 0, 10]:
        s = [(14 + ox, 46), (17 + ox, 48), (40 + ox, 18), (37 + ox, 16)]
        layer.fill_poly_shaded(s, claw, z_base=2.0, rim_col=hex_rgb("#FFF2A6"))
    layer.composite_onto(canvas, outline_col=(18, 8, 6), outline=True)
    draw_ornate_border(canvas, "beastfolk")


def paint_veil_of_shadow(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["SHADOW"], cx=32, cy=32, seed=66, sparkles=24)
    add_glow(canvas, 32, 32, 24, hex_rgb("#B84DFF"), 0.75)
    vfx = PixelLayer()
    draw_thick_arc(vfx, 32, 32, 16, 21, 0.3, 5.2, [hex_rgb("#35145E"), hex_rgb("#9442E8"), hex_rgb("#E8B8FF")], z_base=0.6, glow_canvas=canvas, glow_col=hex_rgb("#B84DFF"))
    vfx.composite_onto(canvas, outline=False)

    layer = PixelLayer()
    void = [hex_rgb("#170D29"), hex_rgb("#442478"), hex_rgb("#8B52DB"), hex_rgb("#E2C4FF")]
    # Crescent shadow mask / occult moon + glowing violet eye
    crescent = [(36, 13), (22, 18), (17, 32), (22, 46), (36, 51), (28, 42), (27, 32), (28, 22)]
    layer.fill_poly_shaded(crescent, void, z_base=1.8, rim_col=hex_rgb("#E8C4FF"))
    layer.fill_disc_shaded(38, 32, 5.0, [hex_rgb("#7A2EE6"), hex_rgb("#D699FF"), hex_rgb("#FFFFFF")], z_base=2.5)
    layer.composite_onto(canvas, outline_col=(10, 6, 18), outline=True)
    draw_ornate_border(canvas, "umbrakin")


def paint_celestial_blessing(canvas):
    apply_vignette_and_rays(canvas, *BG_PRESETS["HOLY"], cx=32, cy=30, seed=67, sparkles=26)
    add_glow(canvas, 32, 28, 24, hex_rgb("#FFF099"), 0.85)
    layer = PixelLayer()
    wing = [hex_rgb("#8C7D68"), hex_rgb("#D9CEB8"), hex_rgb("#FFF9EB"), hex_rgb("#FFFFFF")]
    gold = [hex_rgb("#6E4B14"), hex_rgb("#C89632"), hex_rgb("#FFE57A"), hex_rgb("#FFFFFF")]
    # Seraphim 6-wing halo crest
    lw1 = [(26, 28), (10, 14), (11, 23), (22, 32)]
    rw1 = [(38, 28), (54, 14), (53, 23), (42, 32)]
    lw2 = [(26, 34), (11, 30), (14, 39), (24, 39)]
    rw2 = [(38, 34), (53, 30), (50, 39), (40, 39)]
    layer.fill_poly_shaded(lw1, wing, z_base=1.6)
    layer.fill_poly_shaded(rw1, wing, z_base=1.6)
    layer.fill_poly_shaded(lw2, wing, z_base=1.8)
    layer.fill_poly_shaded(rw2, wing, z_base=1.8)
    # Halo & core star
    draw_thick_arc(layer, 32, 21, 6, 8.5, 0.0, math.tau, gold[1:], z_base=2.2)
    layer.fill_disc_shaded(32, 34, 5.5, gold[1:], z_base=2.6)
    layer.composite_onto(canvas, outline_col=(20, 15, 8), outline=True)
    draw_ornate_border(canvas, "seraphim")


ALL_PAINTERS = {
    "basic_vanguard": paint_basic_vanguard,
    "shield_bash": eng.paint_shield_bash,
    "heavy_strike": paint_heavy_strike,
    "iron_wall": paint_iron_wall,
    "counter_stance": paint_counter_stance,
    "unbreakable": paint_unbreakable,
    "basic_arcanist": paint_basic_arcanist,
    "arcane_bolt": eng.paint_arcane_bolt,
    "flame_burst": paint_flame_burst,
    "frost_nova": paint_frost_nova,
    "arcane_shield": paint_arcane_shield,
    "meteor_fall": eng.paint_meteor_fall,
    "basic_ranger": paint_basic_ranger,
    "precise_shot": eng.paint_precise_shot,
    "rapid_volley": paint_rapid_volley,
    "hunter_trap": paint_hunter_trap,
    "shadow_step": paint_shadow_step,
    "rain_of_arrows": paint_rain_of_arrows,
    "basic_warden": paint_basic_warden,
    "healing_light": eng.paint_healing_light,
    "sacred_shield": paint_sacred_shield,
    "purifying_wave": paint_purifying_wave,
    "guardian_bond": paint_guardian_bond,
    "divine_sanctuary": paint_divine_sanctuary,
    "human_resolve": paint_human_resolve,
    "elven_focus": paint_elven_focus,
    "mountain_stance": paint_mountain_stance,
    "dragon_roar": eng.paint_dragon_roar,
    "predator_instinct": paint_predator_instinct,
    "veil_of_shadow": paint_veil_of_shadow,
    "celestial_blessing": paint_celestial_blessing,
}

# ---------------------------------------------------------------------------
# 7 Visual States (64x64 Crisp RGBA)
# ---------------------------------------------------------------------------
STATES = [
    "READY",
    "SELECTED",
    "CASTING",
    "COOLDOWN",
    "INSUFFICIENT_RESOURCE",
    "DISABLED",
    "ULTIMATE_READY",
]

def make_state_overlay(state):
    ov = Image.new("RGBA", (SIZE, SIZE), (0, 0, 0, 0))
    arr = np.zeros((SIZE, SIZE, 4), dtype=np.uint8)
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    dx = x - 31.5
    dy = y - 31.5
    r = np.sqrt(dx * dx + dy * dy)

    if state == "READY":
        return ov
    elif state == "SELECTED":
        # Bright golden-white border glow & corner brackets
        edge = (x <= 2) | (x >= SIZE - 3) | (y <= 2) | (y >= SIZE - 3)
        arr[edge] = [255, 232, 110, 230]
        inner = ((x == 3) | (x == SIZE - 4) | (y == 3) | (y == SIZE - 4)) & (r > 20)
        arr[inner] = [255, 250, 200, 180]
    elif state == "CASTING":
        # Luminous cyan-gold casting ring
        ring = (r >= 24.0) & (r <= 27.5)
        arr[ring] = [92, 235, 255, 220]
        edge = (x <= 1) | (x >= SIZE - 2) | (y <= 1) | (y >= SIZE - 2)
        arr[edge] = [140, 245, 255, 200]
    elif state == "COOLDOWN":
        # 65% dark radial clock-sweep wedge
        ang = (np.arctan2(dy, dx) + math.pi / 2) % math.tau
        wedge = (ang < math.tau * 0.65) & (x >= 4) & (x < SIZE - 4) & (y >= 4) & (y < SIZE - 4)
        arr[wedge] = [10, 12, 18, 175]
        # Sweep hand line
        hand = (np.abs(ang - math.tau * 0.65) < 0.06) & (r <= 26)
        arr[hand] = [220, 230, 245, 230]
    elif state == "INSUFFICIENT_RESOURCE":
        # Cool blue tint + small warning diamond bottom-right
        inner = (x >= 4) & (x < SIZE - 4) & (y >= 4) & (y < SIZE - 4)
        arr[inner] = [30, 65, 145, 115]
        diam = (np.abs(x - 50) + np.abs(y - 50)) <= 6
        arr[diam] = [70, 165, 255, 240]
        diam_in = (np.abs(x - 50) + np.abs(y - 50)) <= 3
        arr[diam_in] = [220, 245, 255, 255]
    elif state == "DISABLED":
        inner = (x >= 4) & (x < SIZE - 4) & (y >= 4) & (y < SIZE - 4)
        arr[inner] = [18, 20, 24, 160]
        # Subtle diagonal lock slash
        slash = (np.abs((x - 32) - (y - 32)) <= 1.5) & (r <= 14)
        arr[slash] = [150, 155, 165, 210]
    elif state == "ULTIMATE_READY":
        # Blazing gold-crimson outer aura + corner starbursts
        edge = (x <= 2) | (x >= SIZE - 3) | (y <= 2) | (y >= SIZE - 3)
        arr[edge] = [255, 175, 45, 245]
        corner = ((x < 9) & (y < 9)) | ((x >= SIZE - 9) & (y < 9)) | ((x < 9) & (y >= SIZE - 9)) | ((x >= SIZE - 9) & (y >= SIZE - 9))
        arr[corner & ((x + y) % 2 == 0)] = [255, 245, 180, 220]

    return Image.fromarray(arr, mode="RGBA")

def apply_state(base_img, state):
    img = base_img.copy()
    if state == "COOLDOWN":
        img = ImageEnhance.Color(img).enhance(0.35)
        img = ImageEnhance.Brightness(img).enhance(0.75)
    elif state == "INSUFFICIENT_RESOURCE":
        img = ImageEnhance.Color(img).enhance(0.45)
    elif state == "DISABLED":
        img = ImageEnhance.Color(img).enhance(0.1)
        img = ImageEnhance.Brightness(img).enhance(0.55)
    elif state == "ULTIMATE_READY":
        img = ImageEnhance.Brightness(img).enhance(1.12)

    ov = make_state_overlay(state)
    return Image.alpha_composite(img, ov)

def build_all():
    dir64 = eng.R3_SKILLS_DIR / "64x64"
    dir_states = eng.R3_SKILLS_DIR / "states"
    proto_tex = eng.PROTO_SKILL_DIR
    proto_ov = proto_tex / "overlays"
    proto_models = eng.ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r3" / "assets" / "ashen" / "models" / "item" / "skill"
    proto_items = eng.ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r3" / "assets" / "ashen" / "items" / "skill"

    for d in [dir64, dir_states, proto_tex, proto_ov, proto_models, proto_items]:
        d.mkdir(parents=True, exist_ok=True)

    # 1. Generate all 31 base 64x64 icons
    rendered = {}
    for sid, fn in ALL_PAINTERS.items():
        img64, _ = eng.render_icon(sid, fn)
        rendered[sid] = img64
        img64.save(dir64 / f"{sid}.png")
        img64.save(proto_tex / f"{sid}.png")

        # MC 1.21.4 item model & items/*.json
        model_json = {
            "parent": "minecraft:item/generated",
            "textures": {"layer0": f"ashen:item/skill/{sid}"},
        }
        (proto_models / f"{sid}.json").write_text(json.dumps(model_json, indent=2), encoding="utf-8")
        item_json = {
            "model": {"type": "minecraft:model", "model": f"ashen:item/skill/{sid}"}
        }
        (proto_items / f"{sid}.json").write_text(json.dumps(item_json, indent=2), encoding="utf-8")

    # 2. Generate 7 state overlays + sample state strip
    for st in STATES:
        ov = make_state_overlay(st)
        ov.save(dir_states / f"overlay_{st.lower()}.png")
        ov.save(proto_ov / f"overlay_{st.lower()}.png")

    # Save 7-state preview contact sheet (using shield_bash, arcane_bolt, meteor_fall)
    st_sheet = Image.new("RGBA", (len(STATES) * 76 + 16, 3 * 76 + 44), (14, 16, 24, 255))
    draw = ImageDraw.Draw(st_sheet)
    for col_i, st in enumerate(STATES):
        x_off = 12 + col_i * 76
        draw.text((x_off, 10), st[:10], fill=(225, 200, 140, 255))
        for row_i, sid in enumerate(["shield_bash", "arcane_bolt", "meteor_fall"]):
            y_off = 30 + row_i * 76
            st_img = apply_state(rendered[sid], st)
            st_img.save(dir_states / f"{sid}_{st}.png")
            st_sheet.paste(st_img, (x_off, y_off))
    st_sheet.save(eng.R3_SKILLS_DIR / "states_7_contact_sheet.png")

    # 3. Full 31-skill contact sheet (8 cols x 4 rows)
    cols = 8
    rows = math.ceil(len(ALL_PAINTERS) / cols)
    sheet = Image.new("RGBA", (cols * 84 + 16, rows * 92 + 16), (14, 16, 24, 255))
    draw_all = ImageDraw.Draw(sheet)
    for idx, (sid, img) in enumerate(rendered.items()):
        r, c = divmod(idx, cols)
        x_off = 14 + c * 84
        y_off = 14 + r * 92
        sheet.paste(img, (x_off + 8, y_off))
        draw_all.text((x_off, y_off + 68), sid[:12], fill=(215, 195, 145, 255))
    sheet.save(eng.R3_SKILLS_DIR / "all_31_skills_contact_sheet.png")

    print(f"Generated {len(rendered)}/31 skill icons (64x64 RGBA) + {len(STATES)} states -> {proto_tex}")

if __name__ == "__main__":
    build_all()
