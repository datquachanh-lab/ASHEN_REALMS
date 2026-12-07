# M3_UX_55_TOOLTIP_COMPATIBILITY_AND_QA.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-S0` (`VIS-10`, **Revision 2 — R2**)  
> **Source:** `asset_workspace/m3_ux/manifests/tooltip_viewport_matrix.json` (`41/41` PNGs verified `#97`, `#112`)

---

## 1. Logical Viewport Math (`1280x720` & `1920x1080` @ GUI Scale `2 / 3 / 4`)

Minecraft Java Edition divides physical resolution by **GUI Scale** (`N`) to compute the logical pixel budget:

| Physical Resolution | GUI Scale | Logical Width × Height | Safe Tooltip Budget |
|---|---:|---:|---|
| `1280x720` | `2` | **`640 × 360`** | Fits all single-item (`360px`), paginated (`416x224`), and compact (`<=300px`) cards |
| `1280x720` | `3` | **`426 × 240`** | Fits `item_comparison_paginated_420x230.png` (`416x224`) & compact (`<=300px`); **`item_comparison_stacked.png` (`370x410`) OVERFLOWS height (`410 > 240`)** |
| `1280x720` | `4` | **`320 × 180`** | **Strictest Budget:** Only `compact_scale4_300px.png` (`296x144`) & `item_comparison_compact_320x180.png` (`300x164`) fit; `360px` standard mockups overflow width |
| `1920x1080` | `2` | **`960 × 540`** | Fits all `41` tooltip PNGs |
| `1920x1080` | `3` | **`640 × 360`** | Fits all single-item & paginated cards; `370x410` stacked overflows height (`410 > 360`) |
| `1920x1080` | `4` | **`480 × 270`** | Fits `item_comparison_paginated_420x230.png` (`416x224`) & compact cards; **`item_comparison_stacked.png` (`370x410`) OVERFLOWS height (`410 > 270`)** |

---

## 2. R2 Defect Closure (`DEF-R2-TTP-01` & `DEF-R2-TTP-02`)

1. **`DEF-R2-TTP-01` Fixed (`#95`, `#97`):** Removed false `"1280x720 GUI Scale 3/4 Safe"` claim from `item_comparison_stacked.png` (`370x410`), relabeling it `OVERFLOW_DEMO_ONLY: 370x410 > 1280x720 Scale 3/4`. Generated `compact_scale4_300px.png` (`296x144`) and `item_comparison_compact_320x180.png` (`300x164`) for `1280x720 @ Scale 4`, and `item_comparison_paginated_420x230.png` (`416x224`) for `1280x720 @ Scale 3` & `1920x1080 @ Scale 4`.
2. **`DEF-R2-TTP-02` Fixed (`#95`, `#97`):** Purged all internal Java identifiers (`EquipmentManager.previewEquip`, `previewEquip() Delta`, `0 DB/Cache Mutation`, `Non-mutating ThreadLocal`) from all tooltip PNGs.
3. **Client Test Pending:** Live client verification of `ashen:bronze` dynamic lore wrapping at Scales `2/3/4` remains `CLIENT_TEST_PENDING`.
