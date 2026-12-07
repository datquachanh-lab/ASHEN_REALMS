# M3_UX_88_R4_CLIENT_RETEST_GUIDE.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `R4_CLIENT_TEST_COMMANDS.txt`, `board:#186`  
**Status:** `CLIENT_TEST_PENDING` (Ready for isolated Minecraft Java 1.21.4 Creative singleplayer retest)

---

## 1. Setup Instructions

1. Create a fresh **Minecraft Java 1.21.4 Creative** singleplayer world (or isolated test world).
2. Install `ASHEN_REALMS_M3_UX_S0_R4_PROTOTYPE_PACK.zip` in `resourcepacks/` and enable it.
3. Install `ASHEN_REALMS_M3_UX_S0_R4_TEST_DATAPACK.zip` in the world's `datapacks/` folder and run `/reload`.
4. Verify datapack health with `/function ashen_r3:ping`.

## 2. Retest Sequence (`/function ashen_r3:*`)

- **Weapons (9):** `/clear` then `/function ashen_r3:weapons` — verify 1st-person POV framing (`scale` `0.36-0.40`), directional metallic shading, and zero waffle/barcode/checkerboard patterns.
- **Armor (8 items + Worn 64x32):** `/clear` then `/function ashen_r3:armor` — equip T1 & T7 sets; verify 3D helmet/item appearance and `64x32` worn `alpha=0` face cutout + zero sleeve/thigh checkerboards.
- **Characters (14 `STATIC_DISPLAY_ONLY`):**
  - Run `/function ashen_r3:spawn_character_gallery` in an open flat area.
  - Walk 360° around all 7 Race bays (`6.0m` spacing, `2.2m` Male/Female spacing); verify Seraphim Male ivory hood, pale-gold halos, Drakari obsidian-gold rib plates, capes, curved Umbrakin horns, and non-overlapping staggered labels.
  - Run `/function ashen_r3:clear_gallery` to remove only `tag=ashen_r4_gallery` / `tag=ashen_r3_gallery` entities.
- **Skills (31):** `/clear` then `/function ashen_r3:skills` — check hotbar readability across GUI Scale 2, 3, and 4.
- **Vietnamese Tooltips (31):** `/clear` then `/function ashen_r3:tooltips_all` — verify `ashen:bronze` frame, natural Vietnamese labels, `[DỮ LIỆU MÔ PHỎNG]`, and zero raw English enums.
