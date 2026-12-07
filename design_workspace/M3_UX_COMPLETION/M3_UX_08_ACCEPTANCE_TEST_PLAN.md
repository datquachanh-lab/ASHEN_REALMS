# M3_UX_08_ACCEPTANCE_TEST_PLAN.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Chuẩn Nghiệm thu Độ trung thực Hình ảnh (`Visual Fidelity Acceptance`)

Mỗi giao diện (**Character & Equipment GUI**, **Combat HUD & Skill Hotbar**, **Blacksmith 6-Tab GUI**) bắt buộc phải có đủ **9 bằng chứng nghiệm thu** sau trước khi được xem xét phê duyệt:

1. **Original Reference:** Ảnh/file tham chiếu gốc đã LOCK (`VREF-UI-MAIN`, `VREF-HUD-BRONZE`, hoặc `VREF-BLACKSMITH-BRONZE`) kèm SHA-256.
2. **Prototype Screenshot:** Ảnh chụp màn hình thực tế từ client Minecraft Java `1.21.4` trong môi trường prototype cô lập `UX-S0B`.
3. **Side-by-side Comparison:** Bảng/ảnh đối chiếu song song giữa bản gốc và bản render thực tế.
4. **Asset Identity Verification:** Xác minh từng tệp/model/icon đúng `asset_id` gốc (đủ 14 biến thể Male/Female, 12 dòng vũ khí, 4 mảnh giáp, UI ornaments), không có AI-generated replacement.
5. **Layout Verification:** Kiểm tra vị trí chính xác của các ô trang bị, bảng chỉ số, thanh HUD, tab và nút hành động so với bản gốc.
6. **Model Geometry Verification:** Kiểm tra hình khối, tỷ lệ, silhouette khi có model 3D gốc (không đơn giản hóa hoặc biến dạng).
7. **Texture Verification:** Kiểm tra đúng màu sắc, UV, độ sắc nét pixel art, không lẫn palette nâu đồng lên Character GUI (`VREF-UI-MAIN`).
8. **GUI Scale Compatibility:** Kiểm tra đầy đủ ở **GUI Scale `2`, `3`, `4`** (`1280×720` và `1920×1080`).
9. **Owner Visual Acceptance:** Chữ ký/xác nhận trực tiếp từ Project Owner. **Mọi sai khác so với reference phải được ghi nhận rõ ràng; tuyệt đối không tự phê duyệt sai khác.**

---

## 2. Ma trận Nghiệm thu Tổng thể (`UX-QA-01..UX-QA-12`)

> [!IMPORTANT]
> Tuyệt đối **không** đánh dấu bất kỳ hạng mục Visual Acceptance nào (`UX-QA-06`, `UX-QA-07`, `UX-QA-10`, `UX-QA-11`) là `PASS` khi mới chỉ chạy automated tests.

| ID | Hạng mục | Tiêu chí đạt | Phương pháp |
|---|---|---|---|
| `UX-QA-01` | **RPG HUD (`VREF-HUD-BRONZE`)** | HP/Shield, MP, STA, Poise, Dash readiness/CD đồng bộ realtime `ResourceManager` | Adapter test + Client playtest |
| `UX-QA-02` | **Skill Hotbar & Independent Cooldowns** | Slot `1..7` cho `31` skill IDs thực tế; 7 states theo priority; `UseCooldownComponent` độc lập; `stack.getAmount() == 1` | `PaperHotbar` test + Client playtest |
| `UX-QA-03` | **Equipment Transaction Safety (`M3_UX_14`)** | Atomic Equip/Replace/Unequip, Ownership, Class gate, Revision, Inventory Full, Pending Delivery, Repeated Clicks, Session Invalidation, Non-mutating Compare | SQLite V3 + Adapter test + Client |
| `UX-QA-04` | **Blacksmith All Socket Capacities (`1/2/3`)** | `RUNE_INFUSION` tách 3 nút độc lập; kiểm tra `maxSockets=1/2/3`; 0 lỗi lặp `Maximum sockets` | `BlacksmithGui` test + Client |
| `UX-QA-05` | **Enhancement Success/Failure & Localization** | Phân biệt `succeeded=true`, `pityTriggered=true`, `succeeded=false`, `brokenSockets>0`; 0 tiếng Anh kỹ thuật, 0 internal IDs, 0 Vanilla Attack Damage/Speed | `ItemMeta` test + Client |
| `UX-QA-06` | **Resource Pack & Failure Fallback** | Chạy đúng khi có Resource Pack và fallback sạch về Vanilla Placeholders nếu Resource Pack lỗi/từ chối | Client playtest (pack on/off/fail) |
| `UX-QA-07` | **GUI Scale `2 / 3 / 4`** | Không tràn/cắt ActionBar, Tooltip, hoặc lệch font glyph ở GUI Scale `2 / 3 / 4` (`1280×720`, `1920×1080`) | Client visual evidence |
| `UX-QA-08` | **Relog & Restart Persistence** | Equip/Unequip/Craft/Upgrade/Rune/Repair giữ nguyên 100% qua relog & server restart | SQLite V3 + Sandbox restart |
| `UX-QA-09` | **Full M2.2 Combat & M3 Transaction Regression** | `705` baseline + `N` tests mới PASS 100%; 0 thay đổi công thức M2.2 | `mvn clean package` |
| `UX-QA-10` | **Visual Fidelity (`VREF-UI-MAIN`, `VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`)** | Đủ 9 bằng chứng Visual Fidelity cho từng giao diện; mọi sai khác được báo cáo & lập `OPEN_DECISION` nếu không tái hiện được | Owner Visual Review |
| `UX-QA-11` | **14 Original Character Models & Asset Preservation** | Bảo toàn đủ `7` races × `Male/Female` = `14` biến thể + original weapon/armor models + read-only SHA-256 gốc (`M3_UX_19`) | Owner Visual Review |
| `UX-QA-12` | **No Vanilla + RPG Double-Count** | Kiểm tra thực tế hit damage & mitigation sau khi gỡ Vanilla `ATTRIBUTE_MODIFIERS` | Combat test + Client dummy |

---

## 3. Tiến độ Kiểm định `M3-UX-S0` R2 (`INTERNAL_QA_PASSED` vs `CLIENT_TEST_PENDING` vs `BLOCKED`)

> [!IMPORTANT]
> Toàn bộ kết quả dưới đây chỉ là **Internal QA (Visual QA R2 + Static Export QA R2)** trên `asset_workspace/m3_ux/`. Chưa có hạng mục nào chạy live client Paper `1.21.4` (`CLIENT_TEST_PENDING`) và chưa có chữ ký Project Owner (`AWAITING_OWNER_ACCEPTANCE`).

| Phạm vi | Expected Scope | Actual Completed (R2) | Visual QA (`AGENT-07`) | Tech QA (`AGENT-08`) | Gate Hiện tại |
|---|---|---|---|---|---|
| **Domain A (Weapons 3D + 2D Fallback)** | `588` cells (`7×12×7`) + `28` fallbacks | `40` `_r1` + `82` `_r2.blend` (`96` produced + `492` modular = `588/588`), `824` renders, `131` MC `1.21.4` JSONs | `INTERNAL_QA_PASSED` (`92/100` avg, `DEF-R2-WPN-01..03` closed `#113`) | `BLENDER_RENDER_VALIDATED` + `EXPORT_STATIC_VALIDATED` (`#112`) | `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING` |
| **Domain B (Characters 3D)** | `14` Race×Gender models | `14` `_r1` + `14` `_r2.blend`, `98` renders | `INTERNAL_QA_PASSED` (`93/100` avg, `DEF-R2-CHR-01..02` closed `#103`) | `BLENDER_RENDER_VALIDATED` (`#98`) | `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING` |
| **Domain C (Missing Profile)** | `1` (`umbrakin_female`) | `1` PNG `1448x1086` recomposited with `_r2` render (`#102`) | `INTERNAL_QA_PASSED` (`#102`) | `EXPORT_STATIC_VALIDATED` | `AWAITING_OWNER_ACCEPTANCE` |
| **Domain D (Armor 3D)** | `16` sets (`64` pieces, `16/16` M/F checks) | `16` `_r1` + `16` `_r2.blend`, `272` renders (`16` Male + `16` Female `_r2` equipped) | `INTERNAL_QA_PASSED` (`92/100` avg, `DEF-R2-ARM-01..03` closed `#118`) | `BLENDER_RENDER_VALIDATED` + `EXPORT_STATIC_VALIDATED` (`CLIENT_LIMITATION` 2D worn `#117`) | `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING` |
| **Domain E (UI Components & Layouts)** | Exact `6` Blacksmith tabs + unblocked sprites + `2` full layouts | `25` PNGs (`13` Blacksmith tab PNGs: `6` tabs + `action_socket_repair.png`, `10` VIS, sheets) | `INTERNAL_QA_PASSED` (partial `#97`) | `EXPORT_STATIC_VALIDATED` (`#112`) | **Full layouts `BLOCKED`** (`VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE` missing) |
| **Domain F (Skill Icons)** | `31` icons + `7` overlays | `39` PNGs (`31/31` `skills.yml` parity) | `INTERNAL_QA_PASSED` (`95/100` `#47`) | `EXPORT_STATIC_VALIDATED` (`#117`) | `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING` |
| **VIS-10 (Tooltips)** | Scale-safe PNGs + `1.21.4` sprites | `41` PNGs + `18` sprite/mcmeta files | `INTERNAL_QA_PASSED` (`DEF-R2-TTP-01..02` closed `#97`) | `EXPORT_STATIC_VALIDATED` (`tooltip_viewport_matrix.json` `41/41` `#112`) | `AWAITING_OWNER_ACCEPTANCE` · `CLIENT_TEST_PENDING` |
