import json
import re
import zipfile
from pathlib import Path

ROOT = Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
OLD_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK.zip"
NEW_ZIP = ROOT / "ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip"
CMD_FILE = ROOT / "R3_CLIENT_TEST_COMMANDS.txt"


def snbt_single_quote_json(obj) -> str:
    """Serialize a JSON text component as a single-quoted SNBT string for MC 1.21.4."""
    raw = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    raw = raw.replace("\\", "\\\\").replace("'", "\\'")
    return f"'{raw}'"


def fix_give_line(line: str) -> str:
    """Convert inline SNBT custom_name={...} and lore=[{...},...] to 1.21.4 single-quoted JSON strings."""
    if "minecraft:custom_name=" not in line and "minecraft:lore=" not in line:
        return line

    # Replace minecraft:custom_name={...}
    def _repl_custom_name(m: re.Match) -> str:
        s = m.group(0)
        prefix = "minecraft:custom_name="
        json_str = s[len(prefix):]
        obj = json.loads(json_str)
        return prefix + snbt_single_quote_json(obj)

    # Find minecraft:custom_name={...} using balanced brace scan
    out = line
    idx = out.find("minecraft:custom_name={")
    if idx != -1:
        start = idx + len("minecraft:custom_name=")
        depth = 0
        in_str = False
        esc = False
        end = -1
        for i in range(start, len(out)):
            ch = out[i]
            if esc:
                esc = False
                continue
            if ch == "\\" and in_str:
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if not in_str:
                if ch == "{":
                    depth += 1
                elif ch == "}":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        if end != -1:
            obj = json.loads(out[start:end])
            out = out[:start] + snbt_single_quote_json(obj) + out[end:]

    # Find minecraft:lore=[...] using balanced bracket scan
    idx = out.find("minecraft:lore=[")
    if idx != -1:
        start = idx + len("minecraft:lore=")
        depth = 0
        in_str = False
        esc = False
        end = -1
        for i in range(start, len(out)):
            ch = out[i]
            if esc:
                esc = False
                continue
            if ch == "\\" and in_str:
                esc = True
                continue
            if ch == '"':
                in_str = not in_str
                continue
            if not in_str:
                if ch == "[":
                    depth += 1
                elif ch == "]":
                    depth -= 1
                    if depth == 0:
                        end = i + 1
                        break
        if end != -1:
            arr = json.loads(out[start:end])
            quoted_items = ",".join(snbt_single_quote_json(el) for el in arr)
            out = out[:start] + f"[{quoted_items}]" + out[end:]

    return out


def build_ping_function() -> str:
    lines = [
        "# ASHEN REALMS M3-UX-S0 R3 HOTFIX_01 — Parser & Datapack Health Check",
        'tellraw @s {"text":"[ASHEN R3 HOTFIX_01] Datapack loaded (8/8 functions, MC 1.21.4).","color":"green","bold":true}',
    ]
    return "\n".join(lines) + "\n"


def build_spawn_character_gallery() -> str:
    races = [
        ("Beastfolk", "beastfolk"),
        ("Drakari", "drakari"),
        ("Dwarf", "dwarf"),
        ("High Elf", "high_elf"),
        ("Human", "human"),
        ("Seraphim", "seraphim"),
        ("Umbrakin", "umbrakin"),
    ]
    lines = [
        "# ASHEN REALMS M3-UX-S0 R3 HOTFIX_01 — 7 Race Bays (4.5m bay spacing, 1.6m M/F spacing, scale 1.6f, 360-deg walk-around)",
        "kill @e[type=minecraft:item_display,tag=ashen_r3_gallery]",
        "kill @e[type=minecraft:text_display,tag=ashen_r3_gallery]",
        'tellraw @s {"text":"[ASHEN R3 HOTFIX_01] Spawning 7 Race Bays (14 Character item_display + 21 text_display labels)...","color":"gold"}',
    ]

    bay_spacing = 4.5
    half_pair = 0.8  # Male at -0.8, Female at +0.8 => 1.6 blocks apart
    z_pos = 6.0
    start_x = -((len(races) - 1) * bay_spacing) / 2.0  # -13.5 to +13.5

    for idx, (race_name, race_id) in enumerate(races):
        bay_x = round(start_x + idx * bay_spacing, 2)
        male_x = round(bay_x - half_pair, 2)
        female_x = round(bay_x + half_pair, 2)

        banner_text = snbt_single_quote_json({
            "text": f"=== {race_name.upper()} ===",
            "color": "gold",
            "bold": True,
        })
        lines.append(
            f'summon minecraft:text_display ~{bay_x} ~3.5 ~{z_pos} '
            f'{{Tags:["ashen_r3_gallery"],billboard:"center",alignment:"center",'
            f'background:1073741824,see_through:false,'
            f'transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.25f,1.25f,1.25f]}},'
            f'text:{banner_text}}}'
        )

        for gender_label, gender_color, gx, suffix in [
            ("MALE", "aqua", male_x, "male"),
            ("FEMALE", "light_purple", female_x, "female"),
        ]:
            asset_id = f"ashen:character/{race_id}_{suffix}"
            lines.append(
                f'summon minecraft:item_display ~{gx} ~1.35 ~{z_pos} '
                f'{{Tags:["ashen_r3_gallery"],billboard:"fixed",item_display:"fixed",'
                f'transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[1.6f,1.6f,1.6f]}},'
                f'item:{{id:"minecraft:paper",count:1,components:{{"minecraft:item_model":"{asset_id}"}}}}}}'
            )
            label_text = snbt_single_quote_json([
                {"text": f"{race_name} {gender_label}", "color": gender_color, "bold": True},
                {"text": f"\n{asset_id}", "color": "gray", "bold": False},
            ])
            lines.append(
                f'summon minecraft:text_display ~{gx} ~2.75 ~{z_pos} '
                f'{{Tags:["ashen_r3_gallery"],billboard:"center",alignment:"center",'
                f'background:1073741824,see_through:false,'
                f'transformation:{{left_rotation:[0f,0f,0f,1f],right_rotation:[0f,0f,0f,1f],translation:[0f,0f,0f],scale:[0.85f,0.85f,0.85f]}},'
                f'text:{label_text}}}'
            )

    return "\n".join(lines) + "\n"


def build_clear_gallery() -> str:
    lines = [
        "# ASHEN REALMS M3-UX-S0 R3 HOTFIX_01 — Remove spawned R3 character gallery entities",
        "kill @e[type=minecraft:item_display,tag=ashen_r3_gallery]",
        "kill @e[type=minecraft:text_display,tag=ashen_r3_gallery]",
        'tellraw @s {"text":"[ASHEN R3 HOTFIX_01] Cleared character gallery (item_display + text_display).","color":"gray"}',
    ]
    return "\n".join(lines) + "\n"


def main() -> None:
    with zipfile.ZipFile(OLD_ZIP, "r") as zin:
        old_files = {name: zin.read(name).decode("utf-8") for name in zin.namelist()}

    pack_meta = {
        "pack": {
            "pack_format": 61,
            "description": "ASHEN REALMS M3-UX-S0 R3 Test Datapack HOTFIX_01 (MC 1.21.4)",
        }
    }

    fixed_files = {
        "pack.mcmeta": json.dumps(pack_meta, indent=2) + "\n",
        "data/ashen_r3/function/ping.mcfunction": build_ping_function(),
        "data/ashen_r3/function/spawn_character_gallery.mcfunction": build_spawn_character_gallery(),
        "data/ashen_r3/function/clear_gallery.mcfunction": build_clear_gallery(),
    }

    for fn in ["weapons", "armor", "characters", "skills", "tooltips_all"]:
        key = f"data/ashen_r3/function/{fn}.mcfunction"
        fixed_lines = [fix_give_line(line) for line in old_files[key].splitlines()]
        fixed_files[key] = "\n".join(fixed_lines) + "\n"

    with zipfile.ZipFile(NEW_ZIP, "w", compression=zipfile.ZIP_DEFLATED) as zout:
        for path, content in fixed_files.items():
            zout.writestr(path, content.encode("utf-8"))

    # Verify zip integrity and check no unquoted custom_name/lore remains
    with zipfile.ZipFile(NEW_ZIP, "r") as zchk:
        assert zchk.testzip() is None
        names = zchk.namelist()
        assert len([n for n in names if n.endswith(".mcfunction")]) == 8
        for n in names:
            if n.endswith(".mcfunction"):
                txt = zchk.read(n).decode("utf-8")
                assert "minecraft:custom_name={" not in txt, f"Unfixed custom_name in {n}"
                assert "minecraft:lore=[{" not in txt, f"Unfixed lore in {n}"

    # Update R3_CLIENT_TEST_COMMANDS.txt
    old_cmd_lines = CMD_FILE.read_text(encoding="utf-8").splitlines()
    new_cmd_lines = []
    for line in old_cmd_lines:
        if line.startswith("Test Datapack ZIP :"):
            new_cmd_lines.append("Test Datapack ZIP : ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK_HOTFIX_01.zip (pack_format: 61)")
        elif line.startswith("  SHA-256         :") and len(new_cmd_lines) > 0 and "HOTFIX_01" in new_cmd_lines[-1]:
            import hashlib
            h = hashlib.sha256(NEW_ZIP.read_bytes()).hexdigest()
            new_cmd_lines.append(f"  SHA-256         : {h}")
        elif line.startswith("/function ashen_r3:weapons"):
            new_cmd_lines.append("/function ashen_r3:ping                    (parser & datapack health check)")
            new_cmd_lines.append(line)
        elif line.startswith("/function ashen_r3:spawn_character_gallery"):
            new_cmd_lines.append("/function ashen_r3:spawn_character_gallery (7 Race bays x 4.5m, M/F 1.6m, scale 1.6f, text_display labels)")
        elif line.startswith("/function ashen_r3:clear_gallery"):
            new_cmd_lines.append("/function ashen_r3:clear_gallery           (removes spawned item_display + text_display entities)")
        elif line.startswith("/give "):
            new_cmd_lines.append(fix_give_line(line))
        else:
            new_cmd_lines.append(line)

    CMD_FILE.write_text("\n".join(new_cmd_lines) + "\n", encoding="utf-8")
    print("Built:", NEW_ZIP)
    print("Updated:", CMD_FILE)


if __name__ == "__main__":
    main()
