# M3_UX_12_UI_COMPONENT_LIBRARY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Per-Interface Palette & Style Isolation (LOCKED)

- **Character & Equipment GUI (`VREF-UI-MAIN`):** Bám sát 100% khung, hoa văn, vị trí ô trang bị, bảng chỉ số và màu gốc từ `1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e`. **Không** áp bảng màu nâu đồng của HUD/Blacksmith lên màn hình này.
- **Combat HUD & Skill Hotbar (`VREF-HUD-BRONZE`):** Tuân thủ palette nâu đồng (`#49352D` / Antique Gold `#D4AF37`) theo bản HUD đã duyệt.
- **Blacksmith 6-Tab GUI (`VREF-BLACKSMITH-BRONZE`):** Tuân thủ palette nâu đồng (`#49352D` / Antique Gold `#D4AF37`) theo bản Blacksmith đã duyệt.
- **Rule:** Không tự phê duyệt mã màu bổ sung ngoài bảng màu trích xuất từ reference gốc ở bước `UX-S0A`.

---

## 2. Reusable Component Specifications

| Component | Target Reference | Grid / Alignment | Texture / Fallback Contract |
|---|---|---|---|
| **Character & Equipment Frame + 14 Avatars** | `VREF-UI-MAIN` | Khớp vị trí ô gốc từ export `UX-S0A` (`OPEN_DECISION` nếu khác grid 54 ô) | Original UI texture & 14 original Male/Female models (không AI replacement) |
| **Blacksmith Chest Frame & Parchment Panel** | `VREF-BLACKSMITH-BRONZE` | `54` slots (`9×6`, `176×222px`), `18×18px`/slot | Negative-space font glyph (`UX-S0B` prototype); `BROWN_STAINED_GLASS_PANE` fallback |
| **Navigation Tab / Selected Tab** | `VREF-BLACKSMITH-BRONZE` | Hàng `0` (`slots 0..5`), `16×16px` | Glint + `#D4AF37` khi chọn |
| **Enabled / Disabled Action Button** | `VREF-BLACKSMITH-BRONZE` | Hàng `4–5`, tách độc lập từng hành động | Enabled: icon hành động; Disabled: `GRAY_DYE` + lý do khóa rõ ràng |
| **Item Slot / Selected Item Slot** | `VREF-UI-MAIN` / `VREF-BLACKSMITH-BRONZE` | `18×18px` | `item_model` / `PaperAssetResolver`; Selected có glint + `>> Đang chọn <<` |
| **Tier Badge (`T1..T7`) & Rarity Badge** | Shared | Inline prefix/lore tiếng Việt | Adventure `Component` (`ITALIC=false`) |
| **Resource Bar (`HP/MP/STA/Poise/Dash`)** | `VREF-HUD-BRONZE` | ActionBar/BossBar (`Proto-2`) | Bronze HUD glyphs (`UX-S0B`); Unicode bars fallback |
| **Skill Icon & Cooldown Overlay** | `VREF-HUD-BRONZE` | Hotbar `0..6` (`amount == 1`), `UseCooldownComponent` | `setItemModel` + `setCooldownGroup` (không dùng stack count) |
| **Socket State (`LOCKED/EMPTY/INFUSED/BROKEN`)** | `VREF-BLACKSMITH-BRONZE` | `1..template.maxSockets()` (`1/2/3`, không hardcode `3`) | 4 trạng thái trực quan riêng biệt |
| **Success / Failure Notification** | Shared | Chat + Result Slot (`M3_UX_05`) | Structured `(TxStatus, payloadJson)` tiếng Việt |
| **Pagination Controls** | `VREF-BLACKSMITH-BRONZE` | `slots 45` (Prev) / `53` (Next) khi vượt `21` items | `ARROW` / `BARRIER` |
