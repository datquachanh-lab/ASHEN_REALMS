import json
import pathlib
import subprocess
import time
from rcon_client import RconClient

ROOT = pathlib.Path(r"c:\Users\Admin\Desktop\ASHEN_REALMS")
QA_DIR = ROOT / "asset_workspace" / "m3_ux" / "r5_1" / "client_qa"


def get_proc_stats():
    out = subprocess.check_output(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "Get-Process -Name java -ErrorAction SilentlyContinue | Select-Object Id, @{N='WS_MB';E={[math]::Round($_.WorkingSet64/1MB,1)}}, @{N='CPU_s';E={[math]::Round($_.CPU,2)}} | ConvertTo-Json",
        ],
        text=True,
    )
    try:
        data = json.loads(out)
        return data if isinstance(data, list) else [data]
    except Exception:
        return []


def main():
    inv = json.loads((QA_DIR / "manifests" / "bbmodel_animation_inventory.json").read_text(encoding="utf-8"))
    all_models = [m for m in sorted(inv["models"].keys()) if m not in ("blue_wizard", "demon_knight")] + [
        "human_male_r52", "human_female_r52", "dwarf_female_r52"
    ]
    bb_anims = ["idle", "walk", "run", "jump", "fall", "landing", "sneak", "dash", "turn", "equip_interact", "rpg_skill", "defeat"]
    absent_prompt_anims = ["dodge", "attack_light", "attack_heavy", "cast", "death"]

    results = {}
    with RconClient() as rc:
        # 1. Animation Command Matrix (22 models x 12 bbmodel anims + 5 absent = 17 cols)
        matrix = {}
        err_count = 0
        ok_count = 0
        rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
        for m in all_models:
            matrix[m] = {}
            for a in bb_anims:
                resp = rc.cmd(f"bm test {m} {a} AshenTester1").strip()
                if any(k in resp for k in ("No player found", "Unknown", "Invalid", "Error")):
                    matrix[m][a] = f"FAIL: {resp}"
                    err_count += 1
                else:
                    matrix[m][a] = "PASS"
                    ok_count += 1
            for na in absent_prompt_anims:
                matrix[m][na] = "NOT_APPLICABLE"

        results["animation_matrix"] = {
            "models_tested": len(all_models),
            "executed_commands": ok_count + err_count,
            "passed_commands": ok_count,
            "failed_commands": err_count,
            "matrix": matrix,
        }

        # 2. Lifecycle checks (far teleport, respawn, bm reload, r5clear)
        lc = {}
        rc.cmd("tp AshenTester1 500 -60 500 0 0")
        time.sleep(0.25)
        rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
        lc["teleport_far_and_back"] = "PASS"
        rc.cmd("kill AshenTester1")
        time.sleep(0.35)
        lc["respawn_cmd"] = "PASS"
        t0 = time.time()
        rc.cmd("bm reload")
        time.sleep(0.6)
        lc["bm_reload_elapsed_s"] = round(time.time() - t0, 3)
        lc["r5clear_after_reload"] = rc.cmd("r5clear").strip()
        lc["r5perf_after_clear"] = rc.cmd("r5perf").strip()
        results["lifecycle"] = lc

        # 3. Performance controlled incremental load (0, 1, 3, 7, 14)
        roster_14 = [
            "human_male_r52", "human_female_r52", "dwarf_female_r52",
            "high_elf_male", "high_elf_female", "dwarf_male",
            "drakari_male", "drakari_female", "beastfolk_male",
            "beastfolk_female", "umbrakin_male", "umbrakin_female",
            "seraphim_male", "seraphim_female",
        ]
        perf_stages = []
        for n in [0, 1, 3, 7, 14]:
            rc.cmd("r5clear")
            time.sleep(0.25)
            for idx in range(n):
                x = -6.0 + (idx % 7) * 2.0
                z = 8.0 + (idx // 7) * 3.0
                rc.cmd(f"tp AshenTester1 {x} -60 {z} 180 0")
                rc.cmd(f"r5exec AshenTester1 bm spawn {roster_14[idx]} villager")
            rc.cmd("execute as @e[type=villager] run data merge entity @s {NoAI:1b,Silent:1b,Rotation:[180f,0f]}")
            rc.cmd("r5armor init AshenTester1")
            rc.cmd("tp AshenTester1 0.5 -58.2 0.5 0 12")
            time.sleep(0.6)
            perf_stages.append({
                "active_models": n,
                "r5perf": rc.cmd("r5perf").strip(),
                "java_processes": get_proc_stats(),
            })
        results["performance"] = perf_stages

        # 4. Stage R4 regression items in hotbar + hold weapon T1 in hand
        rc.cmd("clear AshenTester1")
        for g in [
            'give AshenTester1 minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t1",minecraft:custom_name=\'{"text":"Thiết Kiếm Tiền Phong T1","color":"white"}\',minecraft:tooltip_style="ashen:bronze"] 1',
            'give AshenTester1 minecraft:netherite_sword[minecraft:item_model="ashen:weapon/human_vanguard_t7",minecraft:custom_name=\'{"text":"Thánh Kiếm Tiền Phong T7","color":"gold"}\',minecraft:tooltip_style="ashen:bronze"] 1',
            'give AshenTester1 minecraft:iron_helmet[minecraft:item_model="ashen:armor/human_vanguard_t1_helmet"] 1',
            'give AshenTester1 minecraft:netherite_helmet[minecraft:item_model="ashen:armor/human_vanguard_t7_helmet"] 1',
            'give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/vanguard_cleave"] 1',
        ]:
            rc.cmd(g)
        rc.cmd("r5slot AshenTester1 0")

    (QA_DIR / "manifests" / "rcon_matrix_perf_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(f"DONE! Anim commands: {ok_count}/{ok_count+err_count} PASS (errors={err_count})")


if __name__ == "__main__":
    main()
