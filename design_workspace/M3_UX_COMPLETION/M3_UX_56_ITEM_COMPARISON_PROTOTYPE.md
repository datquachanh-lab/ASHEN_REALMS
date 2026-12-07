# M3_UX_56_ITEM_COMPARISON_PROTOTYPE.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (`VIS-10`, **Revision 2 — R2**)  
> **Verified Variants:** `item_comparison_compact_320x180.png` (`300x164`), `item_comparison_paginated_420x230.png` (`416x224`), `item_comparison_stacked.png` (`370x410`, `OVERFLOW_DEMO_ONLY`)

---

## 1. Scale-Safe Comparison Strategy

Because side-by-side comparison (`item_comparison_preview.png`, `720x200`) and tall stacked comparison (`item_comparison_stacked.png`, `370x410`) exceed the `320x180` (`1280x720 @ Scale 4`) and `426x240` (`1280x720 @ Scale 3`) logical viewports, R2 introduces two scale-safe comparison layouts:

1. **`item_comparison_compact_320x180.png` (`300 × 164 px`):**
   - **Target:** `1280x720 @ GUI Scale 4` (`320x180` logical budget).
   - **Content:** Single-column delta summary (`Stat Comparison Preview` / `Preview Only`), concise `+DMG` / `+Crit%` / `+DEF` deltas, zero internal code identifiers.
2. **`item_comparison_paginated_420x230.png` (`416 × 224 px`):**
   - **Target:** `1280x720 @ GUI Scale 3` (`426x240`) & `1920x1080 @ GUI Scale 4` (`480x270`).
   - **Content:** Tabbed/paginated `[Page 1/2: Combat Stats]` vs `[Page 2/2: Runes & Set]` layout with `Stat Comparison Preview` header.
3. **`item_comparison_stacked.png` (`370 × 410 px`):**
   - Explicitly marked `OVERFLOW_DEMO_ONLY: 370x410 > 1280x720 Scale 3/4` in `tooltip_viewport_matrix.json`.

---

## 2. Non-Mutating Preview Contract

- Item comparison is strictly read-only (`Preview Only`) and must never mutate equipped items, SQLite persistence, or player stat caches during hover.
