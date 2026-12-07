"""
ASHEN REALMS M3-UX-S0 R3 — Domain G: Native MC 1.21.4 Tooltips Generator
Produces:
1. 9-slice tooltip sprites (48x48 bronze_background, bronze_frame, background, frame + .mcmeta,
   rarity_bar_*, socket_*) in prototype_pack_r3/assets/ashen/textures/gui/sprites/tooltip/
2. PNG tooltip previews in r3/textures/tooltips/ covering:
   - 11 categories
   - 6 rarities
   - T1..T7 tiers
   - 1/2/3 sockets x 4 states (LOCKED, EMPTY, INFUSED, BROKEN)
   - ashen_sentinel_set 2/4/6
   - Compact & Detailed/Comparison variants
   - Contact sheets for QA
3. R3_NATIVE_TOOLTIPS.json with MC 1.21.4 /give commands, component JSONs, and 1280x720 / 1920x1080 @ Scale 2/3/4 analysis.
"""

import json
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
R3_TOOLTIPS_DIR = ROOT / "asset_workspace" / "m3_ux" / "r3" / "textures" / "tooltips"
R3_MANIFEST_PATH = ROOT / "asset_workspace" / "m3_ux" / "r3" / "manifests" / "R3_NATIVE_TOOLTIPS.json"
PROTO_SPRITE_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r3" / "assets" / "ashen" / "textures" / "gui" / "sprites" / "tooltip"

# ---------------------------------------------------------------------------
# Font Loader (UTF-8 Vietnamese support on Windows)
# ---------------------------------------------------------------------------
def load_font(size, bold=False):
    candidates = [
        f"C:/Windows/Fonts/{'segoeuib.ttf' if bold else 'segoeui.ttf'}",
        f"C:/Windows/Fonts/{'arialbd.ttf' if bold else 'arial.ttf'}",
        f"C:/Windows/Fonts/{'tahomabd.ttf' if bold else 'tahoma.ttf'}",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()

FONT_TITLE = load_font(15, bold=True)
FONT_BODY = load_font(12, bold=False)
FONT_SMALL = load_font(11, bold=False)

# ---------------------------------------------------------------------------
# Color Palette (MC Formatting + Ashen Realms Bronze/Obsidian)
# ---------------------------------------------------------------------------
MC_COLORS = {
    "white": "#FFFFFF",
    "gray": "#AAAAAA",
    "dark_gray": "#555555",
    "green": "#55FF55",
    "dark_green": "#00AA00",
    "aqua": "#55FFFF",
    "blue": "#5555FF",
    "light_purple": "#FF55FF",
    "dark_purple": "#AA00AA",
    "gold": "#FFAA00",
    "yellow": "#FFFF55",
    "red": "#FF5555",
    "dark_red": "#AA0000",
    "bronze": "#D4A359",
}

RARITIES = [
    ("COMMON",    "Thường (Common)",       "#FFFFFF", "white",        1.00),
    ("UNCOMMON",  "Khá (Uncommon)",        "#55FF55", "green",        1.08),
    ("RARE",      "Hiếm (Rare)",           "#55AAFF", "aqua",         1.18),
    ("EPIC",      "Sử Thi (Epic)",         "#C864FF", "light_purple", 1.32),
    ("LEGENDARY", "Huyền Thoại (Legendary)","#FFAA00", "gold",         1.50),
    ("MYTHIC",    "Thần Thoại (Mythic)",   "#FF5555", "red",          1.75),
]

TIERS = [
    ("T1", 1.00), ("T2", 1.15), ("T3", 1.32), ("T4", 1.52),
    ("T5", 1.75), ("T6", 2.02), ("T7", 2.35),
]

def hex_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

# ---------------------------------------------------------------------------
# 1. Build 9-Slice 48x48 Tooltip Sprites + Rarity Bars + Socket Icons
# ---------------------------------------------------------------------------
def build_sprites():
    PROTO_SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    S = 48

    # Bronze Background (obsidian slate gradient + subtle corner vignette)
    bg = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    bg_px = bg.load()
    for y in range(S):
        for x in range(S):
            if 2 <= x < S - 2 and 2 <= y < S - 2:
                edge_d = min(x - 2, S - 3 - x, y - 2, S - 3 - y)
                t = min(1.0, edge_d / 10.0)
                r = int(14 + 10 * t)
                g = int(16 + 10 * t)
                b = int(24 + 14 * t)
                bg_px[x, y] = (r, g, b, 244)
    bg.save(PROTO_SPRITE_DIR / "bronze_background.png")
    bg.save(PROTO_SPRITE_DIR / "background.png")

    # Bronze Frame (ornate beveled antique bronze + corner rivets)
    fr = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    fr_px = fr.load()
    ink = hex_rgba("#0B0C10")
    dark = hex_rgba("#593E18")
    mid = hex_rgba("#A67B35")
    hi = hex_rgba("#F2D27A")
    gem = hex_rgba("#FF9E3B")

    for i in range(S):
        for b_idx, col in [(0, ink), (1, hi), (2, mid), (3, dark), (4, ink)]:
            if b_idx <= i < S - b_idx:
                fr_px[i, b_idx] = col
                fr_px[b_idx, i] = col
                fr_px[i, S - 1 - b_idx] = dark if b_idx == 1 else col
                fr_px[S - 1 - b_idx, i] = dark if b_idx == 1 else col

    # Corner clasps
    for cx, cy in [(2, 2), (S - 3, 2), (2, S - 3), (S - 3, S - 3)]:
        sx = 1 if cx < 24 else -1
        sy = 1 if cy < 24 else -1
        for dx in range(6):
            for dy in range(6):
                if dx + dy <= 5:
                    px, py = cx + sx * dx, cy + sy * dy
                    if dx in (1, 2) and dy in (1, 2):
                        fr_px[px, py] = gem
                    elif dx == 0 or dy == 0:
                        fr_px[px, py] = hi
                    else:
                        fr_px[px, py] = mid
    fr.save(PROTO_SPRITE_DIR / "bronze_frame.png")
    fr.save(PROTO_SPRITE_DIR / "frame.png")

    mcmeta = {
        "gui": {
            "scaling": {
                "type": "nine_slice",
                "width": 48,
                "height": 48,
                "border": 12
            }
        }
    }
    for name in ["bronze_background.png.mcmeta", "bronze_frame.png.mcmeta", "background.png.mcmeta", "frame.png.mcmeta"]:
        (PROTO_SPRITE_DIR / name).write_text(json.dumps(mcmeta, indent=2), encoding="utf-8")

    # Rarity bars (32x4)
    for key, _, hx, _, _ in RARITIES:
        bar = Image.new("RGBA", (32, 4), (0, 0, 0, 0))
        bpx = bar.load()
        c_mid = hex_rgba(hx)
        c_hi = tuple(min(255, c + 60) for c in c_mid[:3]) + (255,)
        c_dk = tuple(max(0, c - 70) for c in c_mid[:3]) + (255,)
        for x in range(32):
            bpx[x, 0] = c_dk
            bpx[x, 1] = c_hi
            bpx[x, 2] = c_mid
            bpx[x, 3] = c_dk
        bar.save(PROTO_SPRITE_DIR / f"rarity_bar_{key.lower()}.png")

    # Socket state sprites (16x16)
    socket_colors = {
        "locked":  ("#3A3E4A", "#5C6270", "#1E2028"),
        "empty":   ("#4A5264", "#98A6C0", "#181C24"),
        "infused": ("#B8381E", "#FF7838", "#FFE588"),
        "broken":  ("#4A1E24", "#A83A44", "#1A0A0E"),
    }
    for st, (c_mid, c_hi, c_dk) in socket_colors.items():
        sock = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(sock)
        d.ellipse([2, 2, 13, 13], fill=hex_rgba(c_dk), outline=hex_rgba(c_hi), width=2)
        if st == "infused":
            d.ellipse([5, 5, 10, 10], fill=hex_rgba(c_hi))
        elif st == "broken":
            d.line([(4, 4), (11, 11)], fill=hex_rgba("#FF5555"), width=2)
            d.line([(11, 4), (4, 11)], fill=hex_rgba("#FF5555"), width=2)
        elif st == "locked":
            d.rectangle([6, 6, 9, 10], fill=hex_rgba(c_hi))
        sock.save(PROTO_SPRITE_DIR / f"socket_{st}.png")

# ---------------------------------------------------------------------------
# 2. 9-Slice Tooltip PNG Preview Renderer
# ---------------------------------------------------------------------------
def draw_9slice_box(w, h):
    bg = Image.open(PROTO_SPRITE_DIR / "bronze_background.png").convert("RGBA")
    fr = Image.open(PROTO_SPRITE_DIR / "bronze_frame.png").convert("RGBA")
    base = Image.alpha_composite(bg, fr)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    b = 12
    # Corners
    out.paste(base.crop((0, 0, b, b)), (0, 0))
    out.paste(base.crop((48 - b, 0, 48, b)), (w - b, 0))
    out.paste(base.crop((0, 48 - b, b, 48)), (0, h - b))
    out.paste(base.crop((48 - b, 48 - b, 48, 48)), (w - b, h - b))
    # Edges
    if w > 2 * b:
        out.paste(base.crop((b, 0, 48 - b, b)).resize((w - 2 * b, b), Image.Resampling.NEAREST), (b, 0))
        out.paste(base.crop((b, 48 - b, 48 - b, 48)).resize((w - 2 * b, b), Image.Resampling.NEAREST), (b, h - b))
    if h > 2 * b:
        out.paste(base.crop((0, b, b, 48 - b)).resize((b, h - 2 * b), Image.Resampling.NEAREST), (0, b))
        out.paste(base.crop((48 - b, b, 48, 48 - b)).resize((b, h - 2 * b), Image.Resampling.NEAREST), (w - b, b))
    # Center
    if w > 2 * b and h > 2 * b:
        out.paste(base.crop((b, b, 48 - b, 48 - b)).resize((w - 2 * b, h - 2 * b), Image.Resampling.NEAREST), (b, b))
    return out

def render_tooltip_png(title, title_color, lines, out_path, min_w=240):
    """Render a crisp 9-slice bronze tooltip card from title + [(text, hex_color), ...]."""
    pad_x, pad_y = 14, 12
    line_h = 16
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    max_w = tmp.textlength(title, font=FONT_TITLE)
    for txt, _ in lines:
        if txt:
            max_w = max(max_w, tmp.textlength(txt, font=FONT_BODY))

    w = max(min_w, int(math.ceil(max_w)) + pad_x * 2 + 8)
    h = pad_y * 2 + 22 + len(lines) * line_h + 4

    card = draw_9slice_box(w, h)
    draw = ImageDraw.Draw(card)
    # Title
    draw.text((pad_x, pad_y), title, font=FONT_TITLE, fill=hex_rgba(title_color))
    # Subtle divider line
    draw.line([(pad_x, pad_y + 20), (w - pad_x, pad_y + 20)], fill=hex_rgba("#7A5C28", 180), width=1)

    y = pad_y + 24
    for txt, col in lines:
        if txt:
            draw.text((pad_x, y), txt, font=FONT_BODY, fill=hex_rgba(col))
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    card.save(out_path)
    return w, h

def mc_component_text(text, color="white", italic=False):
    obj = {"text": text, "color": color}
    if italic:
        obj["italic"] = True
    else:
        obj["italic"] = False
    return obj

def build_give_command(base_item, model_key, title_text, title_mc_color, lore_pairs):
    """Build exact MC 1.21.4 /give command with tooltip_style='ashen:bronze' and isolated attribute_modifiers suppression."""
    custom_name = json.dumps({"text": title_text, "color": title_mc_color, "italic": False}, ensure_ascii=False)
    lore_list = [json.dumps(mc_component_text(t, c), ensure_ascii=False) for t, c in lore_pairs]
    lore_str = ",".join(lore_list)
    cmd = (
        f'/give @p {base_item}['
        f'minecraft:item_model="{model_key}",'
        f'minecraft:tooltip_style="ashen:bronze",'
        f'minecraft:attribute_modifiers={{modifiers:[],show_in_tooltip:false}},'
        f'minecraft:custom_name={custom_name},'
        f'minecraft:lore=[{lore_str}]'
        f'] 1'
    )
    return cmd

# ---------------------------------------------------------------------------
# 3. Spec Definitions (Zero Invented Fields!)
# ---------------------------------------------------------------------------
def generate_all():
    R3_TOOLTIPS_DIR.mkdir(parents=True, exist_ok=True)
    build_sprites()

    manifest = {
        "schema_version": 1,
        "milestone": "M3-UX-S0-R3",
        "mc_version": "1.21.4",
        "pack_format": 46,
        "tooltip_style": "ashen:bronze",
        "isolated_mock_note": "All tooltips carry [DỮ LIỆU MÔ PHỎNG]. attribute_modifiers={modifiers:[],show_in_tooltip:false} is used ONLY on isolated /give mock previews.",
        "forbidden_invented_fields": ["ASPD", "Attack Speed", "Soulbound", "Crit Damage %", "Level Restriction"],
        "viewport_analysis": {
            "1280x720_scale_2": {"logical_w": 640, "logical_h": 360, "max_safe_card_w": 600, "max_safe_card_h": 340},
            "1280x720_scale_3": {"logical_w": 426, "logical_h": 240, "max_safe_card_w": 400, "max_safe_card_h": 224},
            "1280x720_scale_4": {"logical_w": 320, "logical_h": 180, "max_safe_card_w": 300, "max_safe_card_h": 168},
            "1920x1080_scale_2": {"logical_w": 960, "logical_h": 540, "max_safe_card_w": 900, "max_safe_card_h": 510},
            "1920x1080_scale_3": {"logical_w": 640, "logical_h": 360, "max_safe_card_w": 600, "max_safe_card_h": 340},
            "1920x1080_scale_4": {"logical_w": 480, "logical_h": 270, "max_safe_card_w": 450, "max_safe_card_h": 250},
        },
        "specs": [],
    }

    def add_spec(spec_id, group, base_item, model_key, title, mc_col, hex_col, lore_pairs, filename, compact=False):
        max_chars = max([len(title)] + [len(t) for t, _ in lore_pairs if t])
        w, h = render_tooltip_png(title, hex_col, lore_pairs, R3_TOOLTIPS_DIR / filename, min_w=220 if compact else 255)
        cmd = build_give_command(base_item, model_key, title, mc_col, lore_pairs)

        fit = {}
        for vp_k, vp in manifest["viewport_analysis"].items():
            # In MC 1.21.4 native rendering, width scales with char count (~6px/char), height ~10px/line
            est_mc_w = max_chars * 6 + 16
            est_mc_h = (len(lore_pairs) + 2) * 10 + 14
            fit[vp_k] = "SAFE" if (est_mc_w <= vp["max_safe_card_w"] and est_mc_h <= vp["max_safe_card_h"]) else "COMPACT_RECOMMENDED"

        manifest["specs"].append({
            "id": spec_id,
            "group": group,
            "base_item": base_item,
            "item_model": model_key,
            "tooltip_style": "ashen:bronze",
            "preview_png": f"asset_workspace/m3_ux/r3/textures/tooltips/{filename}",
            "preview_px": [w, h],
            "max_line_chars": max_chars,
            "line_count": len(lore_pairs) + 1,
            "viewport_fit": fit,
            "give_command": cmd,
        })

    # --- A. 11 Categories ---
    categories = [
        ("WEAPON", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
         "Đại Kiếm Tro Tàn [T3]", "light_purple", "#C864FF", [
            ("Loại: Vũ Khí (GREATSWORD) | Hiếm: Sử Thi", "#AAAAAA"),
            ("Weapon Power: +23.8", "#FFAA00"),
            ("STR: +7.9  |  VIT: +4.0", "#55FF55"),
            ("Độ Bền: 140 / 140", "#FFFFFF"),
            ("Khảm (3): [* Ruby] [○ Trống] [× Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("HELMET", "minecraft:iron_helmet", "ashen:armor/ashen_helmet",
         "Mũ Hộ Vệ Tro Tàn [T2]", "aqua", "#55AAFF", [
            ("Loại: Giáp Đầu | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("DEF: +8.5  |  VIT: +5.2", "#55FF55"),
            ("Độ Bền: 120 / 120", "#FFFFFF"),
            ("Khảm (2): [○ Trống] [× Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("CHESTPLATE", "minecraft:iron_chestplate", "ashen:armor/ashen_chestplate",
         "Giáp Ngực Hộ Vệ [T4]", "gold", "#FFAA00", [
            ("Loại: Giáp Ngực | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("DEF: +14.2  |  VIT: +9.6  |  RES: +5.0", "#55FF55"),
            ("Độ Bền: 160 / 160", "#FFFFFF"),
            ("Khảm (3): [* Diamond] [* Emerald] [○ Trống]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("LEGGINGS", "minecraft:iron_leggings", "ashen:armor/ashen_leggings",
         "Quần Giáp Hộ Vệ [T2]", "aqua", "#55AAFF", [
            ("Loại: Giáp Chân | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("DEF: +10.0  |  AGI: +4.5", "#55FF55"),
            ("Độ Bền: 135 / 135", "#FFFFFF"),
            ("Khảm (2): [* Emerald] [× Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("BOOTS", "minecraft:iron_boots", "ashen:armor/ashen_boots",
         "Ủng Chiến Hộ Vệ [T2]", "aqua", "#55AAFF", [
            ("Loại: Giày | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("DEF: +6.5  |  AGI: +6.0", "#55FF55"),
            ("Độ Bền: 115 / 115", "#FFFFFF"),
            ("Khảm (2): [○ Trống] [× Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("RING", "minecraft:gold_nugget", "ashen:acc/ashen_ring",
         "Nhẫn Hộ Vệ Tro Tàn [T3]", "light_purple", "#C864FF", [
            ("Loại: Nhẫn | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("CRIT: +4.2  |  STR: +4.0", "#55FF55"),
            ("Khảm (1): [* Ruby]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("AMULET", "minecraft:gold_ingot", "ashen:acc/ashen_amulet",
         "Bùa Hộ Mệnh Tro Tàn [T3]", "light_purple", "#C864FF", [
            ("Loại: Dây Chuyền | Bộ: Ashen Sentinel", "#AAAAAA"),
            ("RES: +6.0  |  WIS: +5.0", "#55FF55"),
            ("Khảm (1): [* Amethyst]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("RUNE", "minecraft:redstone", "ashen:rune/ruby",
         "Ngọc Hồng Lựu (Ruby Rune)", "red", "#FF5555", [
            ("Loại: Ngọc Khảm (RUBY)", "#AAAAAA"),
            ("Chỉ Số: STR +4.0 (x Độ Hiếm)", "#55FF55"),
            ("Phí Khảm: 300 Gold | Tỉ Lệ: 75%", "#FFAA00"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("ENHANCEMENT_STONE", "minecraft:quartz", "ashen:stone/t3",
         "Đá Cường Hóa [T3]", "aqua", "#55AAFF", [
            ("Loại: Đá Nâng Cấp (T3 -> T4)", "#AAAAAA"),
            ("Ghép Đá: 5 viên T3 -> 1 viên T4", "#FFFF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("MATERIAL", "minecraft:iron_nugget", "ashen:mat/floor_01",
         "Mảnh Sắt Tro Tàn (Valthera)", "white", "#FFFFFF", [
            ("Loại: Nguyên Liệu Thế Giới (Tầng 1)", "#AAAAAA"),
            ("Dùng để chế tạo trang bị T1", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("SKILL_ICON", "minecraft:blaze_powder", "ashen:item/skill/arcane_bolt",
         "Hỏa Tiễn Bí Thuật (Arcane Bolt)", "light_purple", "#C864FF", [
            ("Hệ: Arcanist | Ô: 2 | Nguyên Tố: ARCANE", "#AAAAAA"),
            ("Tiêu Hao: 10 MP | Hồi Chiêu: 2.5s", "#55FFFF"),
            ("Sát Thương: 12 + 1.35x INT", "#FFAA00"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
    ]
    for cat_id, b_item, m_key, title, mc_c, hx_c, lore in categories:
        add_spec(f"cat_{cat_id}", "CATEGORY", b_item, m_key, title, mc_c, hx_c, lore, f"cat_{cat_id}.png")

    # --- B. 6 Rarities ---
    for r_key, r_vn, r_hx, r_mc, r_mult in RARITIES:
        lore = [
            (f"Độ Hiếm: {r_vn} (x{r_mult:.2f})", r_hx),
            (f"Weapon Power: +{18.0 * r_mult:.1f}", "#FFAA00"),
            (f"STR: +{6.0 * r_mult:.1f}  |  VIT: +{3.0 * r_mult:.1f}", "#55FF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]
        add_spec(f"rarity_{r_key}", "RARITY", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 f"Đại Kiếm [{r_key}]", r_mc, r_hx, lore, f"rarity_{r_key}.png")

    # --- C. T1..T7 Tiers ---
    for t_key, t_mult in TIERS:
        lore = [
            (f"Bậc Trang Bị: {t_key} (Hệ Số x{t_mult:.2f})", "#FFAA00"),
            (f"Weapon Power: +{18.0 * t_mult:.1f}", "#FFAA00"),
            (f"STR: +{6.0 * t_mult:.1f}  |  VIT: +{3.0 * t_mult:.1f}", "#55FF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]
        add_spec(f"tier_{t_key}", "TIER", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 f"Đại Kiếm Tro Tàn [{t_key}]", "gold", "#FFAA00", lore, f"tier_{t_key}.png")

    # --- D. 1/2/3 Sockets x 4 States ---
    socket_specs = [
        ("sockets_1_ring", "Nhẫn Khảm 1 Ô", [
            ("Sức Chứa: 1 Ô (RING/AMULET)", "#AAAAAA"),
            ("Ô 1: [* INFUSED - Ruby (+4.0 STR)]", "#FF5555"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("sockets_2_helm", "Mũ Giáp Khảm 2 Ô", [
            ("Sức Chứa: 2 Ô (HELMET/LEGGINGS/BOOTS)", "#AAAAAA"),
            ("Ô 1: [○ EMPTY - Có Thể Khảm]", "#FFFFFF"),
            ("Ô 2: [× LOCKED - Mở Khóa: 250G]", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("sockets_3_weapon_all_states", "Đại Kiếm Khảm 3 Ô (4 Trạng Thái)", [
            ("Sức Chứa: 3 Ô (WEAPON/CHESTPLATE)", "#AAAAAA"),
            ("Ô 1: [* INFUSED - Ruby (+5.3 STR)]", "#55FF55"),
            ("Ô 2: [○ EMPTY - Sẵn Sàng Khảm]", "#FFFFFF"),
            ("Ô 3: [! BROKEN - Sửa: 500G]", "#FF5555"),
            ("Tham Chiếu: [× LOCKED - 250G]", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
    ]
    for sid, title, lore in socket_specs:
        add_spec(sid, "SOCKETS", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 title, "aqua", "#55AAFF", lore, f"{sid}.png")

    # --- E. ashen_sentinel_set 2/4/6 ---
    add_spec(
        "set_ashen_sentinel_2_4_6", "SET_BONUS", "minecraft:iron_chestplate", "ashen:armor/ashen_chestplate",
        "Giáp Ngực Hộ Vệ [4/6 Bộ]", "gold", "#FFAA00",
        [
            ("Bộ: Ashen Sentinel Set (4/6 Món)", "#FFAA00"),
            ("(2) DEF +8.0  |  VIT +4.0 [ĐÃ KÍCH HOẠT]", "#55FF55"),
            ("(4) STR +6.0  |  RES +6.0 [ĐÃ KÍCH HOẠT]", "#55FF55"),
            ("(6) VIT +12.0 |  CRIT +5.0 [CHƯA ĐỦ]", "#AAAAAA"),
            ("Lưu ý: Đồ hỏng (0/max) = 0 chỉ số bộ", "#FF5555"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "set_ashen_sentinel_2_4_6.png",
    )

    # --- F. Compact (Scale 4 Safe) & Detailed/Comparison ---
    add_spec(
        "variant_compact_scale4_safe", "COMPACT", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
        "Đại Kiếm [T3|Sử Thi]", "light_purple", "#C864FF",
        [
            ("WP:+23.8 STR:+7.9 VIT:+4.0", "#55FF55"),
            ("Bền:140/140 | Ô:[*][○][×]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "variant_compact_scale4_safe.png", compact=True,
    )
    add_spec(
        "variant_detailed_comparison", "COMPARISON", "minecraft:iron_sword", "ashen:weapon/vanguard_warhammer",
        "So Sánh: Búa Chiến [T4] vs Đang Đeo", "gold", "#FFAA00",
        [
            ("PreviewEquip (Không Đổi Dữ Liệu):", "#AAAAAA"),
            ("Weapon Power: 23.8 -> 30.4 (+6.6)", "#55FF55"),
            ("STR: +7.9 -> +7.6 (-0.3)", "#FF5555"),
            ("VIT: +4.0 -> +6.1 (+2.1)", "#55FF55"),
            ("Độ Bền: 150 / 150 | Khảm: [○][○][×]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "variant_detailed_comparison.png",
    )

    # --- 4. Contact Sheets ---
    def make_sheet(filenames, out_name, cols=3):
        imgs = [Image.open(R3_TOOLTIPS_DIR / f).convert("RGBA") for f in filenames]
        cell_w = max(im.width for im in imgs) + 16
        cell_h = max(im.height for im in imgs) + 16
        rows = math.ceil(len(imgs) / cols)
        sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (12, 14, 20, 255))
        for idx, im in enumerate(imgs):
            r, c = divmod(idx, cols)
            sheet.paste(im, (16 + c * cell_w, 16 + r * cell_h), im)
        sheet.save(R3_TOOLTIPS_DIR / out_name)

    make_sheet([f"cat_{c[0]}.png" for c in categories], "tooltips_11_categories_sheet.png", cols=3)
    make_sheet([f"rarity_{r[0]}.png" for r in RARITIES] + [f"tier_{t[0]}.png" for t in TIERS], "tooltips_rarities_tiers_sheet.png", cols=4)
    make_sheet([
        "sockets_1_ring.png", "sockets_2_helm.png", "sockets_3_weapon_all_states.png",
        "set_ashen_sentinel_2_4_6.png", "variant_compact_scale4_safe.png", "variant_detailed_comparison.png"
    ], "tooltips_sockets_set_comparison_sheet.png", cols=2)

    R3_MANIFEST_PATH.parent.mkdir(parents=True, exist_ok=True)
    R3_MANIFEST_PATH.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Generated {len(manifest['specs'])} tooltip specs + PNGs + sprites -> {R3_MANIFEST_PATH}")

if __name__ == "__main__":
    generate_all()
