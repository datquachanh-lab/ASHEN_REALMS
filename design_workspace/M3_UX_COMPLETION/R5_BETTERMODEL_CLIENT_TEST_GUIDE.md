# R5_BETTERMODEL_CLIENT_TEST_GUIDE.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#204`, `R5_BETTERMODEL_CLIENT_TEST_COMMANDS.txt`, `R5_BETTERMODEL_SANDBOX_START.ps1`, `R5_BETTERMODEL_SANDBOX_STOP.ps1`  
**QA Status (`REAL_CLIENT_QA`):** `PENDING` (Manual Owner Test Required)

---

## 1. Sandbox Startup & Client Pack Setup

1. **Start Isolated Sandbox Server (`127.0.0.1:25575`, offline-mode, flat world `world_r5_bm`):**
   ```powershell
   powershell -ExecutionPolicy Bypass -File .\R5_BETTERMODEL_SANDBOX_START.ps1
   ```
2. **Install Merged Resource Pack (Minecraft Java `1.21.4`, `pack_format: 46`):**
   - Copy `ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip` into `.minecraft/resourcepacks/` and enable it in **Options -> Resource Packs**.
   - **SHA-256:** `fe43f6b91c62c541c177462446a7971317780f1c96979090af03bc3201799a7b`
   - **SHA-1:** `8d2f7c7d372fab8980f79d2b2feb24f698ebf415`
3. **Connect & OP:** Join `127.0.0.1:25575` in Minecraft `1.21.4` and run `/op <your_username>` in the server console.

---

## 2. In-Game Verification Commands (`R5_BETTERMODEL_CLIENT_TEST_COMMANDS.txt`)

- **Plugin & Reload:** `/bm version`, `/bm reload`
- **Spawn Pilot 3 Characters:**
  - `/bm spawn human_male`
  - `/bm spawn umbrakin_female`
  - `/bm spawn seraphim_male`
- **Spawn Custom Worn 3D Armor (Standalone & Equipped Classic/Slim):**
  - `/bm spawn human_vanguard_t1_armor`, `/bm spawn human_vanguard_t7_armor`
  - `/bm spawn human_male_vanguard_t1`, `/bm spawn human_male_vanguard_t7`
  - `/bm spawn umbrakin_female_vanguard_t1`
- **Test Animations (`idle`, `walk`, `run`, `jump`, `fall`, `landing`, `sneak`, `turn`, `equip_interact`, `rpg_skill`, `dash`, `defeat`):**
  - `/bm test <player> human_male rpg_skill`
  - `/bm test <player> human_male_vanguard_t7 rpg_skill`
  - `/bm test <player> umbrakin_female_vanguard_t1 walk`
- **Playable Disguise & Limb Animation:**
  - `/bm disguise human_male_vanguard_t7` -> `/bm disguise umbrakin_female_vanguard_t1` -> `/bm undisguise`
  - `/bm play steve idle`
- **R4 Item / Tooltip Verification:**
  - `/give @s minecraft:iron_sword[minecraft:item_model="ashen:weapons/human_vanguard_broadsword_t1"]`
  - `/give @s minecraft:iron_sword[minecraft:item_model="ashen:weapons/human_vanguard_broadsword_t7"]`
  - `/give @s minecraft:leather_helmet[minecraft:item_model="ashen:armor/human_vanguard_t1_helmet"]`
- **Cleanup & Stop:** `/kill @e[type=!player,distance=..64]` and `powershell -ExecutionPolicy Bypass -File .\R5_BETTERMODEL_SANDBOX_STOP.ps1`.
