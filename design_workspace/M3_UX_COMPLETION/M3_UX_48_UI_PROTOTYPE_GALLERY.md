# M3_UX_48_UI_PROTOTYPE_GALLERY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (**Revision 2 — R2**)  
> **Scope:** Domain E (Unblocked UI Components & Blacksmith 6 Tabs), Domain F (31 Skill Icons + 7 Overlays), and `BLOCKED` Bronze Layouts.

---

## 1. Domain E — Blacksmith 6-Tab Restoration (`#90`, `#97`, `#112`)

- **Directory:** `asset_workspace/m3_ux/textures/ui/blacksmith_tabs/` (`13` PNGs) & `asset_workspace/m3_ux/prototype_pack/assets/ashen/textures/gui/sprites/ui/blacksmith_tabs/` (`13` lowercase PNGs).
- **Exact 6 Primary Tabs (`Active` + `Inactive` = `12` PNGs):**
  1. `CRAFT_T1` (`tab_craft_t1_active.png`, `tab_craft_t1_inactive.png`)
  2. `TIER_UPGRADE` (`tab_tier_upgrade_active.png`, `tab_tier_upgrade_inactive.png`)
  3. `REPAIR` (`tab_repair_active.png`, `tab_repair_inactive.png`)
  4. `RUNE_INFUSION` (`tab_rune_infusion_active.png`, `tab_rune_infusion_inactive.png`)
  5. `STONE_FUSION` (`tab_stone_fusion_active.png`, `tab_stone_fusion_inactive.png`)
  6. `STAT_PREVIEW` (`tab_stat_preview_active.png`, `tab_stat_preview_inactive.png`)
- **Sub-Action Under `RUNE_INFUSION`:** `rune_infusion/action_socket_repair.png` (`1` PNG).
- **Removed Primary Tabs:** `FORGE_CRAFT` and `SOCKET_REPAIR` removed from primary tab bar.
- **Contact Sheet:** `asset_workspace/m3_ux/textures/ui/_domain_e_unblocked_sheet.png` (verified `PASS` in `#97`).

---

## 2. Domain E — `BLOCKED` Full Layouts (`DOMAIN_E_STATUS.json`)

| Item | Status | Reason |
|---|---|---|
| `VREF-HUD-BRONZE` | **`BLOCKED`** | Reference layout missing from Google Drive, `.user_uploaded/*.zip`, and local workspace (`OPEN-UX-S0-02-HUD`) |
| `VREF-BLACKSMITH-BRONZE` | **`BLOCKED`** | Reference layout missing from Google Drive, `.user_uploaded/*.zip`, and local workspace (`OPEN-UX-S0-02-BLACKSMITH`) |

---

## 3. Domain F — Skill Icons & State Overlays (`39` PNGs)

- **Skill Icons:** `31/31` icons matching `skills.yml` (`100%` parity), `INTERNAL_QA_PASSED` (`95/100`).
- **State Overlays:** `7` state overlays (`READY`, `ACTIVE`, `COOLDOWN`, `LOCKED`, `SILENCED`, `INSUFFICIENT_RESOURCE`, `PASSIVE`) + `_skills_and_overlays_sheet.png`.
- **Prototype Pack:** Lowercase `ResourceLocation`-compliant copies included in `ASHEN_REALMS_M3_UX_S0_PROTOTYPE_PACK.zip`.
