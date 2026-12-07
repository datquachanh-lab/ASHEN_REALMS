# M3_UX_05_TOOLTIP_LOCALIZATION.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06

---

## 1. Tách biệt Transaction Commit Status vs Gameplay Outcome (Không suy diễn từ chuỗi)

`BlacksmithGui` phải đọc **cặp `(TxOutcome.status(), TxOutcome.payloadJson())`** từ engine hiện có (`TierUpgradeEngine`, `RuneInfusionService`, `DualMaterialCraftingEngine`, `EquipmentRepairService`, `StoneFusionEngine`) — **tuyệt đối không** coi `"Committed and delivered"` là cường hóa thành công hay suy diễn từ chuỗi tiếng Anh:

| `TxStatus` | Structured `payloadJson` Field | Semantic State | Thông báo tiếng Việt |
|---|---|---|---|
| `COMMITTED_DELIVERED` | `CRAFT_T1` | Transaction committed + item delivered | `Chế tạo thành công: {Tên} [T1]!` |
| `COMMITTED_PENDING_DELIVERY` | `CRAFT_T1` | Transaction committed + delivery pending | `Túi đồ đang đầy! Đã giữ trang bị — hãy dọn 1 ô trống và mở lại Lò Rèn.` |
| `COMMITTED_DELIVERED` | `TIER_UPGRADE` (`succeeded=true`, `pityTriggered=false`) | Transaction committed + **Enhancement Success** | `Cường hóa thành công! {Tên} đã đạt [{tierAfter}].` |
| `COMMITTED_DELIVERED` | `TIER_UPGRADE` (`succeeded=true`, `pityTriggered=true`) | Transaction committed + **Enhancement Success (Pity)** | `Bảo hiểm Pity kích hoạt! {Tên} đã đạt [{tierAfter}].` |
| `COMMITTED_DELIVERED` | `TIER_UPGRADE` (`succeeded=false`) | Transaction committed + **Enhancement Failure** | `Cường hóa thất bại! {Tên} giữ nguyên [{tierBefore}] (Pity: {pityCount}/{max}).` |
| `COMMITTED_DELIVERED` | `INFUSE_RUNE` (`succeeded=true`) | Transaction committed + **Rune Success** | `Khảm thành công {Tên Rune} vào {Tên}!` |
| `COMMITTED_DELIVERED` | `INFUSE_RUNE` (`succeeded=false`, `brokenSockets>0`) | Transaction committed + **Rune Failure (Broken Socket)** | `Khảm Rune thất bại! Ô Rune bị nứt vỡ — hãy sửa lại.` |
| `COMMITTED_DELIVERED` | `UNLOCK_SOCKET` / `REPAIR_BROKEN_SOCKET` | Transaction committed | `Đã mở khóa ô Rune ({unlocked}/{max})` / `Đã phục hồi ô Rune bị vỡ!` |
| `COMMITTED_DELIVERED` | `REPAIR` / `STONE_FUSION` | Transaction committed | `Sửa chữa hoàn tất ({max}/{max})` / `Dung hợp thành công: 5x {src} -> 1x {dst}!` |
| `REJECTED_VALIDATION` / `REJECTED_INSUFFICIENT_RESOURCES` | — | Rejected before commit | Thông báo lỗi cụ thể tiếng Việt (vd `Trang bị đã mở khóa toàn bộ ô Rune ({unlocked}/{max}).`, `Không đủ Gold...`) |

---

## 2. Phân biệt Ẩn Tooltip vs Loại bỏ Vanilla Attribute Modifiers

- **Ẩn Tooltip (`HIDE_ATTRIBUTES`):** Chỉ là cờ hiển thị, **không** xóa attribute mặc định của item Vanilla trên Paper `1.21.4` và không ngăn Vanilla attribute tác động nếu có va chạm ngoài ý muốn.
- **Loại bỏ / Ghi đè Attribute Modifiers (`1.21.4`):** Cần ghi đè `DataComponentTypes.ATTRIBUTE_MODIFIERS` (rỗng, `show_in_tooltip: false`) trên mọi trang bị & skill icon M3, đồng thời giữ nguyên contract `PaperCombat` / `PaperSkills` cancel 100% sát thương & giáp Vanilla trong managed worlds để không bao giờ cộng trùng với `DamageCalculator` và `StatManager`.
- **Zero Internal IDs:** Không hiển thị `mat_floor_*`, `stone_t*`, `rune_*`, `wpn_*` trên tooltip/lore người chơi.

---

## 3. Trạng thái Prototype `VIS-10` Tooltip Suite (`M3-UX-S0` R2 — `INTERNAL_QA_PASSED`)

| Artifact / Metric | Verified Value | Status |
|---|---|---|
| **Mockup PNG Suite** | `41` PNGs trong `asset_workspace/m3_ux/textures/tooltips/` (`compact_scale4_300px.png` `296x144`, `item_comparison_compact_320x180.png` `300x164`, `item_comparison_paginated_420x230.png` `416x224`, `item_comparison_stacked.png` `370x410` gắn nhãn `OVERFLOW_DEMO_ONLY`, không còn mã nội bộ Java) | `ACTUAL_COMPLETED` / `INTERNAL_QA_PASSED` (`#97`, `#112`) |
| **`1.21.4` `tooltip_style` Sprites** | `18` files trong `asset_workspace/m3_ux/prototype_pack/assets/ashen/textures/gui/sprites/tooltip/` (gồm `bronze_background.png/.mcmeta`, `bronze_frame.png/.mcmeta` nine-slice `48x48`, `6` `rarity_bar_*.png`, `4` `socket_*.png`) | `EXPORT_STATIC_VALIDATED` (`#48`, `#54`, `#117`) |
| **GUI Scale `2/3/4` Check** | `tooltip_viewport_matrix.json` xác nhận `41/41` PNGs: `compact_scale4_300px.png` & `item_comparison_compact_320x180.png` an toàn ở `1280x720 @ Scale 4`; `item_comparison_paginated_420x230.png` an toàn ở `1280x720 @ Scale 3` & `1920x1080 @ Scale 4` | `EXPORT_STATIC_VALIDATED` / `CLIENT_TEST_PENDING` |
| **Owner & Client Gate** | Chờ nghiệm thu hình ảnh từ Project Owner và test client Paper `1.21.4` | `AWAITING_OWNER_ACCEPTANCE` / `CLIENT_TEST_PENDING` |
