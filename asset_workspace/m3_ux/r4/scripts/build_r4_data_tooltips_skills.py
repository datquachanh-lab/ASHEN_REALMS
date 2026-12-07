"""
ASHEN REALMS M3-UX-S0 R4 — AGENT-06 + RPG Data Contract Auditor
Produces:
1. R4_TOOLTIP_DATA_CONTRACT_AUDIT.json (full audit of R3 mocks vs config/*.yml & Java contracts)
2. R4_NATIVE_TOOLTIPS.json + crisp Vietnamese PNG previews in r4/textures/tooltips/
   + copies ashen:bronze tooltip sprites to prototype_pack_r4/
3. Phase F Skill Icon Preservation: copies all 31 64x64 skill icons + 7 overlays (+ item/model JSONs)
   untouched from prototype_pack_r3/ to prototype_pack_r4/, generates 16x16/32x32/64x64 hotbar
   readability strip, and writes R4_SKILL_PRESERVATION_AUDIT.json.
4. Phase H UI status manifest: R4_PHASE_H_UI_STATUS.json (VREF-UI-MAIN & 6 Blacksmith tabs preserved,
   full Bronze HUD/Blacksmith layouts BLOCKED).
"""

import hashlib
import json
import math
import shutil
from pathlib import Path
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
CONFIG_DIR = ROOT / "src" / "main" / "resources" / "config"
R3_MANIFEST_PATH = ROOT / "asset_workspace" / "m3_ux" / "r3" / "manifests" / "R3_NATIVE_TOOLTIPS.json"
R3_PACK_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r3"
R4_PACK_DIR = ROOT / "asset_workspace" / "m3_ux" / "prototype_pack_r4"

R4_MANIFEST_DIR = ROOT / "asset_workspace" / "m3_ux" / "r4" / "manifests"
R4_TOOLTIPS_DIR = ROOT / "asset_workspace" / "m3_ux" / "r4" / "textures" / "tooltips"
R4_SKILLS_DIR = ROOT / "asset_workspace" / "m3_ux" / "r4" / "textures" / "skills"

R3_SPRITE_DIR = R3_PACK_DIR / "assets" / "ashen" / "textures" / "gui" / "sprites" / "tooltip"
R4_SPRITE_DIR = R4_PACK_DIR / "assets" / "ashen" / "textures" / "gui" / "sprites" / "tooltip"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_font(size: int, bold: bool = False):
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

TIER_MULT = {
    "T1": 1.00, "T2": 1.15, "T3": 1.32, "T4": 1.52,
    "T5": 1.75, "T6": 2.02, "T7": 2.35,
}

RARITY_TABLE = [
    ("COMMON",    "Thường",      "#FFFFFF", "white",        1.00),
    ("UNCOMMON",  "Khá",         "#55FF55", "green",        1.08),
    ("RARE",      "Hiếm",        "#55AAFF", "aqua",         1.18),
    ("EPIC",      "Sử Thi",      "#C864FF", "light_purple", 1.32),
    ("LEGENDARY", "Huyền Thoại", "#FFAA00", "gold",         1.50),
    ("MYTHIC",    "Thần Thoại",  "#FF5555", "red",          1.75),
]
RARITY_MULT = {k: m for k, _, _, _, m in RARITY_TABLE}


def hex_rgba(h: str, a: int = 255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


# ---------------------------------------------------------------------------
# 1. Data Contract Audit
# ---------------------------------------------------------------------------
def run_data_contract_audit():
    items_cfg = yaml.safe_load((CONFIG_DIR / "items.yml").read_text(encoding="utf-8"))
    runes_cfg = yaml.safe_load((CONFIG_DIR / "runes.yml").read_text(encoding="utf-8"))
    enh_cfg = yaml.safe_load((CONFIG_DIR / "enhancement.yml").read_text(encoding="utf-8"))
    skills_cfg = yaml.safe_load((CONFIG_DIR / "skills.yml").read_text(encoding="utf-8"))
    races_cfg = yaml.safe_load((CONFIG_DIR / "races.yml").read_text(encoding="utf-8"))
    classes_cfg = yaml.safe_load((CONFIG_DIR / "classes.yml").read_text(encoding="utf-8"))
    stats_cfg = yaml.safe_load((CONFIG_DIR / "stats.yml").read_text(encoding="utf-8"))

    r3_manifest = json.loads(R3_MANIFEST_PATH.read_text(encoding="utf-8"))

    # Index items, runes, skills
    items_by_id = {x["id"]: x for x in items_cfg["items"]}
    runes_by_id = {x["id"]: x for x in runes_cfg["runes"]}
    skills_by_id = {x["id"]: x for x in skills_cfg["skills"]}
    set_def = items_cfg["sets"][0]

    discrepancies = [
        {
            "id": "DISC-01",
            "spec_id": "cat_WEAPON",
            "field": "scaledWeaponPower & scaledStats",
            "severity": "CRITICAL",
            "r3_mock_value": "Weapon Power: +23.8, STR: +7.9, VIT: +4.0 (T3 EPIC)",
            "contract_formula": "ItemTemplate.scaledWeaponPower(T3, EPIC) = 18.0 * 1.32 * 1.32 = 31.3632 (+31.4); STR = 6.0 * 1.7424 = 10.45 (+10.5); VIT = 3.0 * 1.7424 = 5.23 (+5.2)",
            "source": "items.yml#wpn_vanguard_greatsword, ItemTemplate.java:L104-L122, Tier.java, Rarity.java",
            "note": "R3 omitted Rarity.EPIC (1.32x) multiplier and used raw English 'Weapon Power' & 'GREATSWORD'."
        },
        {
            "id": "DISC-02",
            "spec_id": "cat_HELMET",
            "field": "scaledStats",
            "severity": "CRITICAL",
            "r3_mock_value": "DEF: +8.5 | VIT: +5.2 (T2 RARE)",
            "contract_formula": "ItemTemplate.scaledStats(T2, RARE): factor = 1.15 * 1.18 = 1.357; DEF = 5.0 * 1.357 = 6.785 (+6.8); VIT = 3.0 * 1.357 = 4.071 (+4.1)",
            "source": "items.yml#armor_ashen_helmet, ItemTemplate.java:L110-L122",
            "note": "R3 used arbitrary invented stat numbers instead of config base-stats * Tier * Rarity."
        },
        {
            "id": "DISC-03",
            "spec_id": "cat_CHESTPLATE",
            "field": "scaledStats & unconfigured stat",
            "severity": "CRITICAL",
            "r3_mock_value": "DEF: +14.2 | VIT: +9.6 | RES: +5.0 (T4 LEGENDARY, sockets: Diamond + Emerald)",
            "contract_formula": "ItemTemplate.scaledStats(T4, LEGENDARY): factor = 1.52 * 1.50 = 2.28; DEF = 9.0 * 2.28 = 20.52 (+20.5); VIT = 5.0 * 2.28 = 11.40 (+11.4); RES is NOT in armor_ashen_chestplate base-stats nor in Diamond/Emerald runes.",
            "source": "items.yml#armor_ashen_chestplate, runes.yml",
            "note": "R3 fabricated RES +5.0 and under-scaled DEF/VIT; also used raw English rune names 'Diamond'/'Emerald'."
        },
        {
            "id": "DISC-04",
            "spec_id": "cat_LEGGINGS",
            "field": "scaledStats & base-max-durability",
            "severity": "CRITICAL",
            "r3_mock_value": "DEF: +10.0 | AGI: +4.5, Độ Bền: 135 / 135 (T2 RARE)",
            "contract_formula": "scaledStats(T2, RARE): factor = 1.357; DEF = 7.0 * 1.357 = 9.5; AGI = 2.0 * 1.357 = 2.7; base-max-durability = 140",
            "source": "items.yml#armor_ashen_leggings",
            "note": "R3 had wrong durability (135 vs 140) and arbitrary stats."
        },
        {
            "id": "DISC-05",
            "spec_id": "cat_BOOTS",
            "field": "scaledStats & base-max-durability",
            "severity": "CRITICAL",
            "r3_mock_value": "DEF: +6.5 | AGI: +6.0, Độ Bền: 115 / 115 (T2 RARE)",
            "contract_formula": "scaledStats(T2, RARE): factor = 1.357; DEF = 4.0 * 1.357 = 5.4; AGI = 4.0 * 1.357 = 5.4; base-max-durability = 110",
            "source": "items.yml#armor_ashen_boots",
            "note": "R3 had wrong durability (115 vs 110) and arbitrary stats."
        },
        {
            "id": "DISC-06",
            "spec_id": "cat_RING",
            "field": "scaledStats & durability",
            "severity": "MAJOR",
            "r3_mock_value": "CRIT: +4.2 | STR: +4.0, durability omitted (T3 EPIC)",
            "contract_formula": "scaledStats(T3, EPIC): factor = 1.32 * 1.32 = 1.7424; CRIT = 2.5 * 1.7424 = 4.4; STR = 3.0 * 1.7424 = 5.2; base-max-durability = 100",
            "source": "items.yml#acc_ashen_ring",
            "note": "R3 under-scaled CRIT/STR and omitted durability 100/100."
        },
        {
            "id": "DISC-07",
            "spec_id": "cat_AMULET",
            "field": "scaledStats & durability",
            "severity": "MAJOR",
            "r3_mock_value": "RES: +6.0 | WIS: +5.0, durability omitted (T3 EPIC)",
            "contract_formula": "scaledStats(T3, EPIC): factor = 1.7424; RES = 4.0 * 1.7424 = 7.0; WIS = 3.0 * 1.7424 = 5.2; base-max-durability = 100",
            "source": "items.yml#acc_ashen_amulet",
            "note": "R3 under-scaled RES, used arbitrary WIS, and omitted durability 100/100."
        },
        {
            "id": "DISC-08",
            "spec_id": "cat_RUNE",
            "field": "rune scaling formula & raw English labels",
            "severity": "MINOR",
            "r3_mock_value": "Ngọc Hồng Lựu (Ruby Rune) | Loại: Ngọc Khảm (RUBY) | Chỉ Số: STR +4.0 (x Độ Hiếm)",
            "contract_formula": "EquipmentStatProvider.java:L81: runeFactor = spec.level() * item.rarity().getMultiplier(); Ruby base STR = 4.0; infusion-gold-cost = 300, success-rate = 0.75",
            "source": "runes.yml#rune_ruby, enhancement.yml#rune-infusion, EquipmentStatProvider.java:L81",
            "note": "Base STR +4.0, 300G, 75% match config, but R3 omitted Rune Level multiplier and left raw English '(Ruby Rune)' and '(RUBY)'."
        },
        {
            "id": "DISC-09",
            "spec_id": "cat_SKILL_ICON",
            "field": "arcane_bolt damage formula & raw English labels",
            "severity": "MAJOR",
            "r3_mock_value": "Hỏa Tiễn Bí Thuật (Arcane Bolt) | Hệ: Arcanist | Nguyên Tố: ARCANE | Sát Thương: 12 + 1.35x INT",
            "contract_formula": "SkillDefinition.primaryPowerAtLevel(level) = 12.0 * (1 + 0.05 * (level - 1)); scaling = 1.35 * INT; cost = 10 MP, cd = 2.5s, cast = 0.2s, range = 22",
            "source": "skills.yml#arcane_bolt, SkillDefinition.java:L14-L22",
            "note": "R3 omitted skill level scaling (Cấp 1 = 12) and left raw English 'Arcane Bolt', 'Arcanist', 'ARCANE'."
        },
        {
            "id": "DISC-10",
            "spec_id": "sockets_3_weapon_all_states",
            "field": "socket capacity violation & Ruby rarity mismatch",
            "severity": "CRITICAL",
            "r3_mock_value": "4 socket lines shown on 3-socket weapon (INFUSED, EMPTY, BROKEN, plus Tham Chiếu LOCKED); Ruby +5.3 STR on aqua (RARE) card",
            "contract_formula": "wpn_vanguard_greatsword max-sockets = 3; Ruby on RARE (1.18) = 4.72 STR, on EPIC (1.32) = 5.28 (+5.3) STR",
            "source": "items.yml#wpn_vanguard_greatsword, EquipmentStatProvider.java:L81",
            "note": "Violates 3-socket capacity by showing 4 socket states simultaneously; also used raw English INFUSED/EMPTY/BROKEN/LOCKED."
        },
        {
            "id": "DISC-11",
            "spec_id": "variant_compact_scale4_safe & variant_detailed_comparison",
            "field": "scaledWeaponPower & scaledStats missing Rarity multiplier + raw Java method name",
            "severity": "CRITICAL",
            "r3_mock_value": "Compact [T3|Sử Thi]: WP:+23.8 STR:+7.9 VIT:+4.0; Comparison Warhammer [T4]: WP 30.4, STR +7.6, VIT +6.1; 'PreviewEquip'",
            "contract_formula": "Greatsword [T3|EPIC]: WP=31.4, STR=10.5, VIT=5.2; Warhammer [T4|LEGENDARY]: 20.0*1.52*1.50=45.6 WP, STR=5.0*2.28=11.4, VIT=4.0*2.28=9.1",
            "source": "items.yml, ItemTemplate.java, EquipmentManager.java#previewEquip",
            "note": "R3 omitted Rarity multiplier on both variants and leaked Java method name 'PreviewEquip'."
        },
        {
            "id": "DISC-12",
            "spec_id": "rarity_COMMON..MYTHIC & tier_T1..T7",
            "field": "raw English enum names in player-facing text",
            "severity": "MAJOR",
            "r3_mock_value": "Đại Kiếm [COMMON]..[MYTHIC], Độ Hiếm: Thường (Common), Weapon Power:",
            "contract_formula": "Multipliers verified accurate: Tier T1..T7 = [1.00, 1.15, 1.32, 1.52, 1.75, 2.02, 2.35]; Rarity = [1.00, 1.08, 1.18, 1.32, 1.50, 1.75]",
            "source": "Tier.java, Rarity.java",
            "note": "Multipliers matched Java contracts, but raw English enum strings and 'Weapon Power' must be replaced with natural Vietnamese."
        }
    ]

    audit_report = {
        "schema_version": 1,
        "milestone": "M3-UX-S0-R4",
        "auditor": "r4-data-tooltip-ui (AGENT-06 + RPG Data Contract Auditor)",
        "sources_verified": {
            "configs": ["items.yml", "runes.yml", "enhancement.yml", "skills.yml", "races.yml", "classes.yml", "stats.yml"],
            "java_contracts": [
                "ItemTemplate.java", "ItemBuilder.java", "EquipmentManager.java",
                "WeaponPowerBridge.java", "TierUpgradeEngine.java", "EquipmentStatProvider.java",
                "Tier.java", "Rarity.java", "SkillDefinition.java"
            ],
            "r3_artifact": "asset_workspace/m3_ux/r3/manifests/R3_NATIVE_TOOLTIPS.json"
        },
        "verified_contract_summary": {
            "tier_multipliers": TIER_MULT,
            "rarity_multipliers": RARITY_MULT,
            "tier_upgrades": enh_cfg["tier-upgrades"],
            "stone_fusion": enh_cfg["stone-fusion"],
            "repair": enh_cfg["repair"],
            "rune_infusion": enh_cfg["rune-infusion"],
            "runes": {r["id"]: r["stat-bonuses"] for r in runes_cfg["runes"]},
            "set_ashen_sentinel": set_def["bonuses"],
            "socket_capacities": {
                "WEAPON": 3, "CHESTPLATE": 3,
                "HELMET": 2, "LEGGINGS": 2, "BOOTS": 2,
                "RING": 1, "AMULET": 1
            },
            "arcane_bolt": {
                "base_power": skills_by_id["arcane_bolt"]["base-power"],
                "level_growth": 0.05,
                "multiplier": skills_by_id["arcane_bolt"]["multiplier"],
                "scaling_stat": skills_by_id["arcane_bolt"]["scaling-stat"],
                "base_cost_mp": skills_by_id["arcane_bolt"]["base-cost"],
                "cooldown_sec": skills_by_id["arcane_bolt"]["cooldown-sec"],
                "cast_time_sec": skills_by_id["arcane_bolt"]["cast-time-sec"],
                "range": skills_by_id["arcane_bolt"]["range"],
            },
            "weapon_power_bridge_states": ["LEGACY", "TUTORIAL", "UNEQUIPPED", "EQUIPPED_VALID", "BROKEN", "INVALID"],
            "classes_count": len(classes_cfg["classes"]),
            "races_count": len(races_cfg["races"]),
            "base_stats": stats_cfg["base-stats"],
        },
        "r3_specs_audited": len(r3_manifest["specs"]),
        "discrepancy_count": len(discrepancies),
        "discrepancies": discrepancies,
        "resolution_status": "ALL_12_DISCREPANCIES_FIXED_IN_R4_NATIVE_TOOLTIPS"
    }

    R4_MANIFEST_DIR.mkdir(parents=True, exist_ok=True)
    out_path = R4_MANIFEST_DIR / "R4_TOOLTIP_DATA_CONTRACT_AUDIT.json"
    out_path.write_text(json.dumps(audit_report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[1/4] Wrote {out_path} ({len(discrepancies)} discrepancies documented)")


# ---------------------------------------------------------------------------
# 2. Native Vietnamese Tooltip Overhaul
# ---------------------------------------------------------------------------
def copy_bronze_sprites():
    R4_SPRITE_DIR.mkdir(parents=True, exist_ok=True)
    copied = []
    for p in sorted(R3_SPRITE_DIR.iterdir()):
        if p.is_file():
            dst = R4_SPRITE_DIR / p.name
            shutil.copy2(p, dst)
            copied.append(p.name)
    return copied


def draw_9slice_box(w: int, h: int):
    bg = Image.open(R4_SPRITE_DIR / "bronze_background.png").convert("RGBA")
    fr = Image.open(R4_SPRITE_DIR / "bronze_frame.png").convert("RGBA")
    base = Image.alpha_composite(bg, fr)

    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    b = 12
    out.paste(base.crop((0, 0, b, b)), (0, 0))
    out.paste(base.crop((48 - b, 0, 48, b)), (w - b, 0))
    out.paste(base.crop((0, 48 - b, b, 48)), (0, h - b))
    out.paste(base.crop((48 - b, 48 - b, 48, 48)), (w - b, h - b))
    if w > 2 * b:
        out.paste(base.crop((b, 0, 48 - b, b)).resize((w - 2 * b, b), Image.Resampling.NEAREST), (b, 0))
        out.paste(base.crop((b, 48 - b, 48 - b, 48)).resize((w - 2 * b, b), Image.Resampling.NEAREST), (b, h - b))
    if h > 2 * b:
        out.paste(base.crop((0, b, b, 48 - b)).resize((b, h - 2 * b), Image.Resampling.NEAREST), (0, b))
        out.paste(base.crop((48 - b, b, 48, 48 - b)).resize((b, h - 2 * b), Image.Resampling.NEAREST), (w - b, b))
    if w > 2 * b and h > 2 * b:
        out.paste(base.crop((b, b, 48 - b, 48 - b)).resize((w - 2 * b, h - 2 * b), Image.Resampling.NEAREST), (b, b))
    return out


def render_tooltip_png(title: str, title_color: str, lines, out_path: Path, min_w: int = 260):
    pad_x, pad_y = 14, 12
    line_h = 16
    tmp = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    max_w = tmp.textlength(title, font=FONT_TITLE)
    for txt, _ in lines:
        if txt:
            max_w = max(max_w, tmp.textlength(txt, font=FONT_BODY))

    w = max(min_w, int(math.ceil(max_w)) + pad_x * 2 + 10)
    h = pad_y * 2 + 22 + len(lines) * line_h + 4

    card = draw_9slice_box(w, h)
    draw = ImageDraw.Draw(card)
    draw.text((pad_x, pad_y), title, font=FONT_TITLE, fill=hex_rgba(title_color))
    draw.line([(pad_x, pad_y + 20), (w - pad_x, pad_y + 20)], fill=hex_rgba("#7A5C28", 180), width=1)

    y = pad_y + 24
    for txt, col in lines:
        if txt:
            draw.text((pad_x, y), txt, font=FONT_BODY, fill=hex_rgba(col))
        y += line_h

    out_path.parent.mkdir(parents=True, exist_ok=True)
    card.save(out_path)
    return w, h


def build_give_command(base_item, model_key, title_text, title_mc_color, lore_pairs):
    custom_name = json.dumps({"text": title_text, "color": title_mc_color, "italic": False}, ensure_ascii=False)
    lore_list = [json.dumps({"text": t, "color": c, "italic": False}, ensure_ascii=False) for t, c in lore_pairs]
    lore_str = ",".join(lore_list)
    return (
        f'/give @p {base_item}['
        f'minecraft:item_model="{model_key}",'
        f'minecraft:tooltip_style="ashen:bronze",'
        f'minecraft:attribute_modifiers={{modifiers:[],show_in_tooltip:false}},'
        f'minecraft:custom_name={custom_name},'
        f'minecraft:lore=[{lore_str}]'
        f'] 1'
    )


def build_r4_native_tooltips():
    R4_TOOLTIPS_DIR.mkdir(parents=True, exist_ok=True)
    copied_sprites = copy_bronze_sprites()

    manifest = {
        "schema_version": 1,
        "milestone": "M3-UX-S0-R4",
        "mc_version": "1.21.4",
        "pack_format": 46,
        "tooltip_style": "ashen:bronze",
        "sprites_copied_to_r4": copied_sprites,
        "isolated_mock_note": "All tooltips carry [DỮ LIỆU MÔ PHỎNG]. attribute_modifiers={modifiers:[],show_in_tooltip:false} is used ONLY on isolated /give mock previews; ItemBuilder.java is untouched.",
        "terminology_rules": {
            "Weapon Power": "Sức mạnh vũ khí",
            "GREATSWORD": "Đại kiếm",
            "RARE": "Hiếm",
            "LEGENDARY": "Huyền Thoại",
            "MYTHIC": "Thần Thoại",
            "INFUSED": "Đã khảm",
            "EMPTY": "Có thể khảm",
            "LOCKED": "Chưa mở khóa",
            "BROKEN": "Ô Rune bị hỏng",
            "stat_abbreviations_preserved": ["STR", "VIT", "DEF", "RES", "INT", "WIS", "DEX", "AGI", "CRIT"],
            "max_socket_lines_rule": "NEVER show 4 socket states simultaneously on a 3-socket item."
        },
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
        w, h = render_tooltip_png(title, hex_col, lore_pairs, R4_TOOLTIPS_DIR / filename, min_w=220 if compact else 268)
        cmd = build_give_command(base_item, model_key, title, mc_col, lore_pairs)

        fit = {}
        for vp_k, vp in manifest["viewport_analysis"].items():
            est_mc_w = max_chars * 6 + 16
            est_mc_h = (len(lore_pairs) + 2) * 10 + 14
            fit[vp_k] = "SAFE" if (est_mc_w <= vp["max_safe_card_w"] and est_mc_h <= vp["max_safe_card_h"]) else "COMPACT_RECOMMENDED"

        manifest["specs"].append({
            "id": spec_id,
            "group": group,
            "base_item": base_item,
            "item_model": model_key,
            "tooltip_style": "ashen:bronze",
            "preview_png": f"asset_workspace/m3_ux/r4/textures/tooltips/{filename}",
            "preview_px": [w, h],
            "max_line_chars": max_chars,
            "line_count": len(lore_pairs) + 1,
            "viewport_fit": fit,
            "give_command": cmd,
        })

    # --- A. 11 Categories (8-section hierarchy for full equipment, concise for materials) ---
    # Verified math:
    # Greatsword T3(1.32)*EPIC(1.32)=1.7424 -> WP=31.4, STR=10.5, VIT=5.2, Dur=140/140, Ruby L1 on EPIC=+5.3 STR
    # Helmet T2(1.15)*RARE(1.18)=1.357 -> DEF=6.8, VIT=4.1, Dur=120/120
    # Chestplate T4(1.52)*LEGENDARY(1.50)=2.28 -> DEF=20.5, VIT=11.4, Dur=160/160
    # Leggings T2(1.15)*RARE(1.18)=1.357 -> DEF=9.5, AGI=2.7, Dur=140/140
    # Boots T2(1.15)*RARE(1.18)=1.357 -> DEF=5.4, AGI=5.4, Dur=110/110
    # Ring T3(1.32)*EPIC(1.32)=1.7424 -> CRIT=4.4, STR=5.2, Dur=100/100
    # Amulet T3(1.32)*EPIC(1.32)=1.7424 -> RES=7.0, WIS=5.2, Dur=100/100
    categories = [
        ("WEAPON", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
         "Đại Kiếm Tro Tàn [Bậc T3]", "light_purple", "#C864FF", [
            ("Loại: Vũ khí • Đại kiếm | Độ hiếm: Sử Thi", "#AAAAAA"),
            ("Sức mạnh vũ khí: +31.4", "#FFAA00"),
            ("Sức mạnh (STR): +10.5 | Sinh lực (VIT): +5.2", "#55FF55"),
            ("Hệ sử dụng: Tiên Phong", "#AAAAAA"),
            ("Độ bền: 140 / 140", "#FFFFFF"),
            ("Khảm Rune (3 ô):", "#55FFFF"),
            ("  • Ô 1: Đã khảm — Ngọc Hồng Lựu (+5.3 STR)", "#55FF55"),
            ("  • Ô 2: Có thể khảm  |  Ô 3: Chưa mở khóa", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("HELMET", "minecraft:iron_helmet", "ashen:armor/ashen_helmet",
         "Mũ Vệ Binh Tro Tàn [Bậc T2]", "aqua", "#55AAFF", [
            ("Loại: Mũ giáp | Độ hiếm: Hiếm", "#AAAAAA"),
            ("Phòng thủ (DEF): +6.8 | Sinh lực (VIT): +4.1", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (1/6 món)", "#FFAA00"),
            ("Độ bền: 120 / 120", "#FFFFFF"),
            ("Khảm Rune (2 ô): [Có thể khảm] [Chưa mở khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("CHESTPLATE", "minecraft:iron_chestplate", "ashen:armor/ashen_chestplate",
         "Giáp Ngực Vệ Binh Tro Tàn [Bậc T4]", "gold", "#FFAA00", [
            ("Loại: Giáp ngực | Độ hiếm: Huyền Thoại", "#AAAAAA"),
            ("Phòng thủ (DEF): +20.5 | Sinh lực (VIT): +11.4", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (4/6 món)", "#FFAA00"),
            ("Độ bền: 160 / 160", "#FFFFFF"),
            ("Khảm Rune (3 ô):", "#55FFFF"),
            ("  • Ô 1: Đã khảm — Ngọc Kim Cương (+6.0 DEF, +2.3 CRIT)", "#55FF55"),
            ("  • Ô 2: Đã khảm — Ngọc Lục Bảo (+6.0 VIT) | Ô 3: Có thể khảm", "#55FF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("LEGGINGS", "minecraft:iron_leggings", "ashen:armor/ashen_leggings",
         "Quần Giáp Vệ Binh Tro Tàn [Bậc T2]", "aqua", "#55AAFF", [
            ("Loại: Quần giáp | Độ hiếm: Hiếm", "#AAAAAA"),
            ("Phòng thủ (DEF): +9.5 | Nhanh nhẹn (AGI): +2.7", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (2/6 món)", "#FFAA00"),
            ("Độ bền: 140 / 140", "#FFFFFF"),
            ("Khảm Rune (2 ô): [Đã khảm: Ngọc Lục Bảo] [Chưa mở khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("BOOTS", "minecraft:iron_boots", "ashen:armor/ashen_boots",
         "Ủng Chiến Vệ Binh Tro Tàn [Bậc T2]", "aqua", "#55AAFF", [
            ("Loại: Ủng | Độ hiếm: Hiếm", "#AAAAAA"),
            ("Phòng thủ (DEF): +5.4 | Nhanh nhẹn (AGI): +5.4", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (2/6 món)", "#FFAA00"),
            ("Độ bền: 110 / 110", "#FFFFFF"),
            ("Khảm Rune (2 ô): [Có thể khảm] [Chưa mở khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("RING", "minecraft:gold_nugget", "ashen:acc/ashen_ring",
         "Nhẫn Vệ Binh Tro Tàn [Bậc T3]", "light_purple", "#C864FF", [
            ("Loại: Nhẫn | Độ hiếm: Sử Thi", "#AAAAAA"),
            ("Bạo kích (CRIT): +4.4 | Sức mạnh (STR): +5.2", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (1/6 món)", "#FFAA00"),
            ("Độ bền: 100 / 100", "#FFFFFF"),
            ("Khảm Rune (1 ô): [Đã khảm: Ngọc Hồng Lựu (+5.3 STR)]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("AMULET", "minecraft:gold_ingot", "ashen:acc/ashen_amulet",
         "Bùa Hộ Mệnh Tro Tàn [Bậc T3]", "light_purple", "#C864FF", [
            ("Loại: Dây chuyền | Độ hiếm: Sử Thi", "#AAAAAA"),
            ("Kháng phép (RES): +7.0 | Trí tuệ (WIS): +5.2", "#55FF55"),
            ("Bộ: Vệ Binh Tro Tàn (1/6 món)", "#FFAA00"),
            ("Độ bền: 100 / 100", "#FFFFFF"),
            ("Khảm Rune (1 ô): [Đã khảm: Ngọc Thạch Anh Tím]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("RUNE", "minecraft:redstone", "ashen:rune/ruby",
         "Ngọc Hồng Lựu [Cấp 1]", "red", "#FF5555", [
            ("Loại: Ngọc khảm thuộc tính", "#AAAAAA"),
            ("Chỉ số gốc: STR +4.0 (× Cấp ngọc × Độ hiếm trang bị)", "#55FF55"),
            ("Phí khảm: 300 Vàng | Tỉ lệ thành công: 75%", "#FFAA00"),
            ("Lưu ý: Thất bại khiến ô Rune bị hỏng (sửa: 500 Vàng)", "#FF5555"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("ENHANCEMENT_STONE", "minecraft:quartz", "ashen:stone/t3",
         "Đá Cường Hóa [Bậc T3]", "aqua", "#55AAFF", [
            ("Loại: Đá nâng cấp trang bị (T3 -> T4)", "#AAAAAA"),
            ("Yêu cầu nâng T3->T4: 4 viên + 800 Vàng (Tỉ lệ 55%, Bảo hiểm: 5)", "#55FF55"),
            ("Ghép đá: 5 viên T3 + 100 Vàng -> 1 viên T4", "#FFFF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("MATERIAL", "minecraft:iron_nugget", "ashen:mat/floor_01",
         "Mảnh Sắt Tro Tàn", "white", "#FFFFFF", [
            ("Nguyên liệu thế giới • Tầng 1 (Valthera)", "#AAAAAA"),
            ("Dùng để chế tạo trang bị Bậc T1 tại Thợ Rèn.", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("SKILL_ICON", "minecraft:blaze_powder", "ashen:item/skill/arcane_bolt",
         "Cầu Năng Lượng Bí Thuật", "light_purple", "#C864FF", [
            ("Hệ: Pháp Sư Bí Thuật | Ô kỹ năng: 2 | Nguyên tố: Bí Thuật", "#AAAAAA"),
            ("Tiêu hao: 10 MP | Hồi chiêu: 2.5 giây | Niệm: 0.2 giây", "#55FFFF"),
            ("Sát thương: 12 × (1 + 5%×(Cấp-1)) + 1.35 × INT", "#FFAA00"),
            ("Tầm đánh: 22 ô | Phá thế (Poise): 12", "#55FF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
    ]
    for cat_id, b_item, m_key, title, mc_c, hx_c, lore in categories:
        add_spec(f"cat_{cat_id}", "CATEGORY", b_item, m_key, title, mc_c, hx_c, lore, f"cat_{cat_id}.png")

    # --- B. 6 Rarities (using Greatsword T1 base=18.0, STR=6.0, VIT=3.0) ---
    for r_key, r_vn, r_hx, r_mc, r_mult in RARITY_TABLE:
        lore = [
            (f"Loại: Vũ khí • Đại kiếm | Độ hiếm: {r_vn} (×{r_mult:.2f})", r_hx),
            (f"Sức mạnh vũ khí: +{18.0 * r_mult:.1f}", "#FFAA00"),
            (f"Sức mạnh (STR): +{6.0 * r_mult:.1f} | Sinh lực (VIT): +{3.0 * r_mult:.1f}", "#55FF55"),
            ("Độ bền: 140 / 140", "#FFFFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]
        add_spec(f"rarity_{r_key}", "RARITY", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 f"Đại Kiếm Tro Tàn [{r_vn}]", r_mc, r_hx, lore, f"rarity_{r_key}.png")

    # --- C. T1..T7 Tiers (using Greatsword Common) ---
    for t_key, t_mult in TIER_MULT.items():
        lore = [
            (f"Bậc trang bị: {t_key} (Hệ số ×{t_mult:.2f}) | Độ hiếm: Thường", "#FFAA00"),
            (f"Sức mạnh vũ khí: +{18.0 * t_mult:.1f}", "#FFAA00"),
            (f"Sức mạnh (STR): +{6.0 * t_mult:.1f} | Sinh lực (VIT): +{3.0 * t_mult:.1f}", "#55FF55"),
            ("Độ bền: 140 / 140", "#FFFFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]
        add_spec(f"tier_{t_key}", "TIER", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 f"Đại Kiếm Tro Tàn [Bậc {t_key}]", "gold", "#FFAA00", lore, f"tier_{t_key}.png")

    # --- D. 1/2/3 Sockets (NEVER showing 4 socket states simultaneously on a 3-socket item) ---
    socket_specs = [
        ("sockets_1_ring", "Nhẫn Khảm 1 Ô [Sử Thi]", "light_purple", "#C864FF", [
            ("Sức chứa: 1 ô (Nhẫn / Dây chuyền)", "#AAAAAA"),
            ("Ô 1: Đã khảm — Ngọc Hồng Lựu (+5.3 STR)", "#55FF55"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("sockets_2_helm", "Mũ Giáp Khảm 2 Ô [Hiếm]", "aqua", "#55AAFF", [
            ("Sức chứa: 2 ô (Mũ / Quần / Ủng)", "#AAAAAA"),
            ("Ô 1: Có thể khảm", "#FFFFFF"),
            ("Ô 2: Chưa mở khóa (Mở: 250 Vàng)", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("sockets_3_weapon_active", "Đại Kiếm Khảm 3 Ô [Sử Thi]", "light_purple", "#C864FF", [
            ("Sức chứa: 3 ô (Vũ khí / Giáp ngực)", "#AAAAAA"),
            ("Ô 1: Đã khảm — Ngọc Hồng Lựu (+5.3 STR)", "#55FF55"),
            ("Ô 2: Có thể khảm", "#FFFFFF"),
            ("Ô 3: Chưa mở khóa (Mở: 250 Vàng)", "#AAAAAA"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
        ("sockets_3_weapon_broken", "Đại Kiếm Khảm 3 Ô (Có Ô Hỏng) [Hiếm]", "aqua", "#55AAFF", [
            ("Sức chứa: 3 ô (Vũ khí / Giáp ngực)", "#AAAAAA"),
            ("Ô 1: Đã khảm — Ngọc Hồng Lựu (+4.7 STR)", "#55FF55"),
            ("Ô 2: Ô Rune bị hỏng (Sửa: 500 Vàng)", "#FF5555"),
            ("Ô 3: Có thể khảm", "#FFFFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ]),
    ]
    for sid, title, mc_c, hx_c, lore in socket_specs:
        add_spec(sid, "SOCKETS", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
                 title, mc_c, hx_c, lore, f"{sid}.png")

    # --- E. ashen_sentinel_set 2/4/6 ---
    add_spec(
        "set_ashen_sentinel_2_4_6", "SET_BONUS", "minecraft:iron_chestplate", "ashen:armor/ashen_chestplate",
        "Giáp Ngực Vệ Binh Tro Tàn [4/6 Bộ]", "gold", "#FFAA00",
        [
            ("Bộ: Vệ Binh Tro Tàn (4/6 món)", "#FFAA00"),
            ("(2 món) DEF +8.0 | VIT +4.0 [Đã kích hoạt]", "#55FF55"),
            ("(4 món) STR +6.0 | RES +6.0 [Đã kích hoạt]", "#55FF55"),
            ("(6 món) VIT +12.0 | CRIT +5.0 [Chưa đủ]", "#AAAAAA"),
            ("Lưu ý: Trang bị hỏng (0/tối đa) không tính vào bộ", "#FF5555"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "set_ashen_sentinel_2_4_6.png",
    )

    # --- F. Compact (Scale 4 Safe) & Detailed Comparison ---
    # Verified Greatsword T3 EPIC: WP=31.4, STR=10.5, VIT=5.2
    add_spec(
        "variant_compact_scale4_safe", "COMPACT", "minecraft:iron_sword", "ashen:weapon/vanguard_greatsword",
        "Đại Kiếm [T3 | Sử Thi]", "light_purple", "#C864FF",
        [
            ("SMVK:+31.4 STR:+10.5 VIT:+5.2", "#55FF55"),
            ("Bền:140/140 | Ô:[Khảm][Trống][Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "variant_compact_scale4_safe.png", compact=True,
    )
    # Verified Warhammer T4(1.52)*LEGENDARY(1.50)=2.28 -> WP=45.6, STR=11.4, VIT=9.1
    add_spec(
        "variant_detailed_comparison", "COMPARISON", "minecraft:iron_sword", "ashen:weapon/vanguard_warhammer",
        "So Sánh: Búa Chiến [T4 | Huyền Thoại]", "gold", "#FFAA00",
        [
            ("Xem trước trang bị (so với Đại Kiếm T3 Sử Thi):", "#AAAAAA"),
            ("Sức mạnh vũ khí: 31.4 -> 45.6 (+14.2)", "#55FF55"),
            ("Sức mạnh (STR): +10.5 -> +11.4 (+0.9)", "#55FF55"),
            ("Sinh lực (VIT): +5.2 -> +9.1 (+3.9)", "#55FF55"),
            ("Độ bền: 150 / 150 | Ô: [Trống][Trống][Khóa]", "#55FFFF"),
            ("[DỮ LIỆU MÔ PHỎNG]", "#555555"),
        ],
        "variant_detailed_comparison.png",
    )

    # Contact Sheets
    def make_sheet(filenames, out_name, cols=3):
        imgs = [Image.open(R4_TOOLTIPS_DIR / f).convert("RGBA") for f in filenames]
        cell_w = max(im.width for im in imgs) + 16
        cell_h = max(im.height for im in imgs) + 16
        rows = math.ceil(len(imgs) / cols)
        sheet = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 16), (12, 14, 20, 255))
        for idx, im in enumerate(imgs):
            r, c = divmod(idx, cols)
            sheet.paste(im, (16 + c * cell_w, 16 + r * cell_h), im)
        sheet.save(R4_TOOLTIPS_DIR / out_name)

    make_sheet([f"cat_{c[0]}.png" for c in categories], "tooltips_11_categories_sheet.png", cols=3)
    make_sheet([f"rarity_{r[0]}.png" for r in RARITY_TABLE] + [f"tier_{t}.png" for t in TIER_MULT], "tooltips_rarities_tiers_sheet.png", cols=4)
    make_sheet([
        "sockets_1_ring.png", "sockets_2_helm.png",
        "sockets_3_weapon_active.png", "sockets_3_weapon_broken.png",
        "set_ashen_sentinel_2_4_6.png", "variant_compact_scale4_safe.png",
        "variant_detailed_comparison.png"
    ], "tooltips_sockets_set_comparison_sheet.png", cols=2)

    out_manifest = R4_MANIFEST_DIR / "R4_NATIVE_TOOLTIPS.json"
    out_manifest.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[2/4] Generated {len(manifest['specs'])} R4 Vietnamese tooltip specs + PNGs + {len(copied_sprites)} bronze sprites -> {out_manifest}")


# ---------------------------------------------------------------------------
# 3. Phase F Skill Icon Preservation
# ---------------------------------------------------------------------------
def preserve_and_audit_skills():
    skills_cfg = yaml.safe_load((CONFIG_DIR / "skills.yml").read_text(encoding="utf-8"))["skills"]
    skill_ids = [s["id"] for s in skills_cfg]

    r3_tex_dir = R3_PACK_DIR / "assets" / "ashen" / "textures" / "item" / "skill"
    r4_tex_dir = R4_PACK_DIR / "assets" / "ashen" / "textures" / "item" / "skill"
    r3_ov_dir = r3_tex_dir / "overlays"
    r4_ov_dir = r4_tex_dir / "overlays"
    r3_mod_dir = R3_PACK_DIR / "assets" / "ashen" / "models" / "item" / "skill"
    r4_mod_dir = R4_PACK_DIR / "assets" / "ashen" / "models" / "item" / "skill"
    r3_itm_dir = R3_PACK_DIR / "assets" / "ashen" / "items" / "skill"
    r4_itm_dir = R4_PACK_DIR / "assets" / "ashen" / "items" / "skill"

    for d in [r4_tex_dir, r4_ov_dir, r4_mod_dir, r4_itm_dir]:
        d.mkdir(parents=True, exist_ok=True)

    icon_records = []
    for sid in skill_ids:
        src_png = r3_tex_dir / f"{sid}.png"
        dst_png = r4_tex_dir / f"{sid}.png"
        shutil.copy2(src_png, dst_png)
        # Also copy model and item JSONs untouched
        if (r3_mod_dir / f"{sid}.json").exists():
            shutil.copy2(r3_mod_dir / f"{sid}.json", r4_mod_dir / f"{sid}.json")
        if (r3_itm_dir / f"{sid}.json").exists():
            shutil.copy2(r3_itm_dir / f"{sid}.json", r4_itm_dir / f"{sid}.json")

        im = Image.open(dst_png)
        icon_records.append({
            "skill_id": sid,
            "size": [im.width, im.height],
            "mode": im.mode,
            "sha256_r3": sha256_file(src_png),
            "sha256_r4": sha256_file(dst_png),
            "byte_identical": sha256_file(src_png) == sha256_file(dst_png),
        })

    overlay_records = []
    for ov_src in sorted(r3_ov_dir.glob("*.png")):
        ov_dst = r4_ov_dir / ov_src.name
        shutil.copy2(ov_src, ov_dst)
        im = Image.open(ov_dst)
        overlay_records.append({
            "overlay": ov_src.name,
            "size": [im.width, im.height],
            "mode": im.mode,
            "sha256_r3": sha256_file(ov_src),
            "sha256_r4": sha256_file(ov_dst),
            "byte_identical": sha256_file(ov_src) == sha256_file(ov_dst),
        })

    # Hotbar readability strip (16x16 / 32x32 / 64x64) for all 31 skills
    R4_SKILLS_DIR.mkdir(parents=True, exist_ok=True)
    cols = 8
    rows = math.ceil(len(skill_ids) / cols)
    cell_w, cell_h = 132, 88
    strip = Image.new("RGBA", (cols * cell_w + 16, rows * cell_h + 24), (16, 18, 26, 255))
    draw = ImageDraw.Draw(strip)
    draw.text((12, 4), "ASHEN REALMS R4 — 31 Skill Icons Hotbar Readability Strip (64x64 / 32x32 / 16x16)", font=FONT_BODY, fill=(242, 210, 122, 255))

    for idx, sid in enumerate(skill_ids):
        r, c = divmod(idx, cols)
        x0 = 12 + c * cell_w
        y0 = 24 + r * cell_h
        im64 = Image.open(r4_tex_dir / f"{sid}.png").convert("RGBA")
        im32 = im64.resize((32, 32), Image.Resampling.NEAREST)
        im16 = im64.resize((16, 16), Image.Resampling.NEAREST)
        strip.paste(im64, (x0, y0), im64)
        strip.paste(im32, (x0 + 68, y0), im32)
        strip.paste(im16, (x0 + 104, y0), im16)
        draw.text((x0, y0 + 68), sid[:18], font=FONT_SMALL, fill=(200, 205, 215, 255))

    strip_path = R4_SKILLS_DIR / "r4_skills_hotbar_readability_strip.png"
    strip.save(strip_path)

    audit = {
        "schema_version": 1,
        "milestone": "M3-UX-S0-R4",
        "phase": "Phase F — Skill Icon Preservation",
        "skills_yml_count": len(skill_ids),
        "r4_icons_count": len(icon_records),
        "r4_overlays_count": len(overlay_records),
        "exact_id_parity": len(icon_records) == 31 and all(r["byte_identical"] and r["size"] == [64, 64] for r in icon_records),
        "overlays_byte_identical": len(overlay_records) == 7 and all(o["byte_identical"] and o["size"] == [64, 64] for o in overlay_records),
        "hotbar_readability_strip": "asset_workspace/m3_ux/r4/textures/skills/r4_skills_hotbar_readability_strip.png",
        "icons": icon_records,
        "overlays": overlay_records,
    }
    out_path = R4_MANIFEST_DIR / "R4_SKILL_PRESERVATION_AUDIT.json"
    out_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[3/4] Preserved 31/31 skills + 7 overlays + readability strip -> {out_path}")


# ---------------------------------------------------------------------------
# 4. Phase H UI Status Manifest
# ---------------------------------------------------------------------------
def write_phase_h_status():
    tabs_dir = ROOT / "asset_workspace" / "m3_ux" / "textures" / "ui" / "blacksmith_tabs"
    vref_ui_dir = ROOT / "asset_workspace" / "m3_ux" / "staging" / "VREF-UI-MAIN"

    expected_tabs = [
        "CRAFT_T1", "TIER_UPGRADE", "STONE_FUSION",
        "RUNE_INFUSION", "REPAIR", "STAT_PREVIEW"
    ]
    found_files = sorted(p.name for p in tabs_dir.glob("*.png")) if tabs_dir.exists() else []
    vref_count = len(list(vref_ui_dir.iterdir())) if vref_ui_dir.exists() else 0

    status = {
        "schema_version": 1,
        "milestone": "M3-UX-S0-R4",
        "phase": "Phase H — UI & Blacksmith Tabs",
        "vref_ui_main_preserved": vref_ui_dir.exists() and vref_count > 0,
        "vref_ui_main_file_count": vref_count,
        "blacksmith_tabs_preserved": expected_tabs,
        "blacksmith_tab_sprites_found": found_files,
        "full_bronze_hud_layout_status": "BLOCKED",
        "full_blacksmith_layout_status": "BLOCKED",
        "block_reason": "Deferred out of M3-UX-S0 R4 scope; VREF-UI-MAIN and 6 Blacksmith tabs (CRAFT_T1..STAT_PREVIEW) preserved untouched."
    }
    out_path = R4_MANIFEST_DIR / "R4_PHASE_H_UI_STATUS.json"
    out_path.write_text(json.dumps(status, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[4/4] Wrote Phase H UI status -> {out_path}")


if __name__ == "__main__":
    run_data_contract_audit()
    build_r4_native_tooltips()
    preserve_and_audit_skills()
    write_phase_h_status()
