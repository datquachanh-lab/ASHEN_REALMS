import sys
sys.path.insert(0, r"c:\Users\Admin\Desktop\ASHEN_REALMS\asset_workspace\m3_ux\r5_1\client_qa\manifests")
from rcon_client import RconClient

with RconClient() as rc:
    rc.cmd("clear AshenTester1")
    rc.cmd('give AshenTester1 minecraft:iron_sword[minecraft:item_model="ashen:weapon/human_vanguard_t1",minecraft:tooltip_style="ashen:bronze"] 1')
    rc.cmd('give AshenTester1 minecraft:netherite_sword[minecraft:item_model="ashen:weapon/human_vanguard_t7",minecraft:tooltip_style="ashen:bronze"] 1')
    rc.cmd('give AshenTester1 minecraft:iron_helmet[minecraft:item_model="ashen:armor/human_vanguard_t1_helmet"] 1')
    rc.cmd('give AshenTester1 minecraft:netherite_helmet[minecraft:item_model="ashen:armor/human_vanguard_t7_helmet"] 1')
    rc.cmd('give AshenTester1 minecraft:paper[minecraft:item_model="ashen:skill/vanguard_cleave"] 1')
    rc.cmd("r5slot AshenTester1 1")
    rc.cmd("tp AshenTester1 0.5 -57.8 -1.5 0 12")
    print(rc.cmd("r5perf").strip())
