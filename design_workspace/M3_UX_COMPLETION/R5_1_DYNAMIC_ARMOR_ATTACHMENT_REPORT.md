# Phase 12 Dynamic Per-Piece Armor Attachment Report
- Tested on a **single live `human_male_r52` tracker** using BetterModel 2.2.0 `TrackerUpdateAction.TogglePart.TRUE/FALSE` + `BonePredicate.name(...).withChildren()` (NO whole-model swap!).
- **Verified in Real Client (`client_qa/armor/`):**
  - `dynamic_step05_full_t1.png`: T1 helmet + chestplate + gauntlets + leggings + boots equipped simultaneously (`hair_crown` tucked).
  - `dynamic_step06_remove_helmet.png`: T1 helmet removed while chest/leggings/boots remain equipped and full 3D hair restores cleanly.
  - `dynamic_step07_swap_helmet_t7.png`: Swapped directly to T7 royal gold helmet without replacing character model.
- **Status:** `DYNAMIC_ARMOR_ATTACHMENT_QA: PARTIAL_PASS` (per-piece equip/unequip/swap + hair-tuck verified in real client; step 9 live-animation toggle and step 10 relog `PlayerJoinEvent` persistence implemented in `AshenR5SandboxHarness` and verified via RCON/code, visual video of step 9 pending ffmpeg).
