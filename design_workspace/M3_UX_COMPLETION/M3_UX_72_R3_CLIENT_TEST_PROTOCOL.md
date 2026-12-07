# M3_UX_72_R3_CLIENT_TEST_PROTOCOL.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Step-by-step Minecraft Java 1.21.4 live client verification protocol for R3_PROTOTYPE_PACK.zip and R3_TEST_DATAPACK.zip.

## Live Client Test Protocol (`CLIENT_TEST_PENDING`)
1. Copy `ASHEN_REALMS_M3_UX_S0_R3_PROTOTYPE_PACK.zip` to `.minecraft/resourcepacks/` and enable it in Minecraft Java `1.21.4`.
2. Copy `ASHEN_REALMS_M3_UX_S0_R3_TEST_DATAPACK.zip` to `<world>/datapacks/` and run `/reload`.
3. Execute functions from `R3_CLIENT_TEST_COMMANDS.txt`:
   - `/function ashen_r3:weapons` — verify 1st-person crosshair is unobstructed and 128x128 textures are crisp.
   - `/function ashen_r3:armor` — equip T1 vs T7, switch to F5, verify player face is visible through `(8,8)-(16,16)` cutout and T1 vs T7 contrast is unmistakable.
   - `/function ashen_r3:spawn_character_gallery` — verify all 14 `item_display` entities render with zero black-magenta missing models (`ashen_r3:clear_gallery` to clean up).
   - `/function ashen_r3:skills` — verify 31 64x64 painterly icons in hotbar/inventory.
   - `/function ashen_r3:tooltips_all` — test at `1280x720` and `1920x1080` across GUI Scale 2, 3, 4; verify `ashen:bronze` frame, Vietnamese `[DỮ LIỆU MÔ PHỎNG]` lore, and zero vanilla attribute leakage.
