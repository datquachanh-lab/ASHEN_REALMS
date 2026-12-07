# M3_UX_59_RENDERING_ARCHITECTURE_RESEARCH.md

> **Work Package:** M3-UX-S0 (Revision 3)  
> **Purpose:** Evaluation of 4 rendering architecture options (A..D) across 17 criteria for Minecraft Java 1.21.4 + Paper 1.21.4.

## Architecture Options Evaluated (17 Criteria)
- **Option A — Native Vanilla 1.21.4 (`item_model`, `equippable`, `tooltip_style`, `pack_format: 46`)**: $0, 100% vanilla client support, zero entity overhead, 100% hitbox preservation. **Limitation:** `equipment/*.json` supports only 2D 64x32 worn layers on chest/legs/boots (only head slot supports 3D item models); no custom race body geometry.
- **Option B — Raw `item_display` / PacketEvents**: Hits `/ride` player-passenger restrictions, 1-tick interpolation/camera-clipping friction, and GPL-3.0 licensing constraints.
- **Option C — BetterModel (MIT, $0) vs ModelEngine 4 (~$18.99 proprietary)**: Enables Paper/Folia 1.21.4 `.bbmodel` player rigs, DynamicUV skins, and bone-mapped armor/locators on vanilla clients (ModelEngine 4 has known `hidearmor=true` Elytra/GUI bugs). Currently `UNAPPROVED`.
- **Option D — GeckoLib / Figura / CPM**: Excludes vanilla clients; Figura's PolyForm Noncommercial 1.0.0 blocks commercial use.

## Recommendation
**Hybrid Option A** (items, weapons, 3D helmets, tooltips, 2D 64x32 armor fallback) **+ Option C BetterModel** (only if Owner approves full 3D race/armor rigs on vanilla clients).
