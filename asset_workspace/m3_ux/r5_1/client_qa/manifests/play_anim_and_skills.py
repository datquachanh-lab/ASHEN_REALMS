import sys
import time
sys.path.insert(0, r"c:\Users\Admin\Desktop\ASHEN_REALMS\asset_workspace\m3_ux\r5_1\client_qa\manifests")
from rcon_client import RconClient

with RconClient() as rc:
    rc.cmd("r5clear")
    rc.cmd("tp AshenTester1 0.5 -59.9 5.6 0 4")
    for anim in ["turn", "equip_interact", "rpg_skill"]:
        rc.cmd(f"bm test human_male_r52 {anim} AshenTester1 0.5 -60 8.5")
        time.sleep(1.5)
    rc.cmd("clear AshenTester1")
    rc.cmd('give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/basic_vanguard"] 1')
    rc.cmd('give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/arcane_bolt"] 1')
    rc.cmd('give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/arcane_shield"] 1')
    rc.cmd('give AshenTester1 minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t1"] 1')
    rc.cmd('give AshenTester1 minecraft:netherite_sword[minecraft:item_model="ashen:weapon/human_vanguard_t7"] 1')
    rc.cmd("r5slot AshenTester1 0")
print("Recorded R5-ANIM-001 sequence and staged R4 skill icons.")
