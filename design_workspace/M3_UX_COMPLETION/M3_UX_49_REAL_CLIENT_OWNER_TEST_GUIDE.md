# M3_UX_49_REAL_CLIENT_OWNER_TEST_GUIDE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Target Client:** Vanilla or Paper-connected **Minecraft Java Edition `1.21.4`** (`pack_format: 46`)  
> **Current Client Gate:** `CLIENT_TEST_PENDING` (not yet executed on a live client)

---

## 1. Resource Pack Installation (`ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip`)

1. Locate `asset_workspace/m3_ux/exports/ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` (`1,187,835` bytes, `727` files, `pack_format: 46`).
2. Launch **Minecraft Java Edition `1.21.4`** (Creative or Operator-enabled local/test world).
3. Open **Options → Resource Packs → Open Pack Folder**.
4. Copy `ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` into the `resourcepacks/` folder.
5. In the Resource Packs menu, move `ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` to **Selected** (above `Default`), click **Done**, and verify clean reload without missing-texture purple/black checkerboards.

---

## 2. Executing `/give` Commands (`CLIENT_GIVE_COMMANDS.txt`)

1. Open `asset_workspace/m3_ux/exports/CLIENT_GIVE_COMMANDS.txt` (`71` lines, `58` commands).
2. Run representative commands in-game (or via command block / server console replacing `@p` with player name):
   - **13 Weapons:** e.g. `human_vanguard_t1`, `human_vanguard_t7`, `seraphim_vanguard_broadsword_t1`/`t7`, `dwarf_vanguard_t1`, `beastfolk_vanguard_t1`, `drakari_arcanist_t1`, `umbrakin_warden_t1`, `high_elf_ranger_t1`, plus `warhammer`, `grimoire`, `crossbow`, `halberd`.
   - **10 Armor Sets × 4 Pieces (40 commands):** Verify 3D voxel geometry in inventory/hand (`minecraft:item_model`), and note `CLIENT_LIMITATION` when worn on player entity (Vanilla `1.21.4` renders `64x32` 2D `equippable` fallback layers; BetterModel remains `UNAPPROVED`).
   - **4 Skill Icons & `ashen:bronze` Tooltip Style:** Hover over any given item to inspect the `minecraft:tooltip_style="ashen:bronze"` Antique Bronze nine-slice frame.

---

## 3. GUI Scale `2 / 3 / 4` Verification Matrix

Test at both **`1280x720`** and **`1920x1080`** across **Options → Video Settings → GUI Scale `2`, `3`, `4`**:

| Resolution | GUI Scale | Logical Viewport | Expected Tooltip / UI Behavior |
|---|---|---:|---|
| `1280x720` | `2` | `640x360` | All single-item & paginated tooltips fit cleanly |
| `1280x720` | `3` | `426x240` | `item_comparison_paginated_420x230` (`416x224`) & compact cards fit; `370x410` stacked overflows |
| `1280x720` | `4` | `320x180` | Only `<=300x168` compact tooltips (`compact_scale4_300px.png`, `item_comparison_compact_320x180.png`) fit without clipping |
| `1920x1080` | `2` / `3` / `4` | `960x540` / `640x360` / `480x270` | All `<=420x230` tooltips fit across Scales `2/3/4` |

---

## 4. Pack Rejection & Fallback Verification

1. **Pack Declined / Unloaded:** Remove `ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip` from Selected packs (or decline server pack prompt).
2. **Expected Fallback:** Base Vanilla items (`iron_sword`, `netherite_sword`, `iron_helmet`, etc.) must remain functional and legible with Vanilla textures and readable `custom_name`/`lore` without client crashes or invisible items.
