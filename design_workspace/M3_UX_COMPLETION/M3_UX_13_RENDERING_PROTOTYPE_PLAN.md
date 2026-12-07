# M3_UX_13_RENDERING_PROTOTYPE_PLAN.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** **`UX-S0B` ISOLATED RENDERING PROTOTYPE AUTHORIZED (LIMITED)** — Gated on `UX-S0A` actual asset export
> **Current Status:** **`BLOCKED — ASSET EXPORT REQUIRED`** (Không chạy prototype khi chưa có asset gốc; cấm sửa production source/JAR)
> **Date:** 2026-12-06

---

## 1. Phạm vi Prototype Cô lập Được Phép (`UX-S0B`)

Chỉ triển khai trong môi trường thử nghiệm cô lập (resource pack staging + sandbox test, **không** sửa production source và **không** thay thế candidate JAR) sau khi `UX-S0A` hoàn tất nhập asset gốc:

1. **Proto-A — Character & Equipment GUI (`VREF-UI-MAIN`):**
   - Kiểm chứng căn chỉnh giao diện gốc, vị trí 7 ô trang bị, bảng chỉ số và hiển thị thử đại diện trong 14 biến thể nhân vật Male/Female trên Vanilla Client `1.21.4` ở GUI Scale `2 / 3 / 4`.
2. **Proto-B — Combat HUD & Skill Hotbar (`VREF-HUD-BRONZE`):**
   - Kiểm chứng thanh `HP/MP/STA/Poise/Dash`, glyph width trên ActionBar/BossBar, và Skill Hotbar `Slot 1..7` (`UseCooldownComponent`, `amount == 1`, `7` visual states) ở GUI Scale `2 / 3 / 4` (`1280×720`, `1920×1080`).
3. **Proto-C — Blacksmith 6-Tab GUI (`VREF-BLACKSMITH-BRONZE`):**
   - Kiểm chứng texture nền nâu đồng negative-space glyph trên Chest GUI 54 ô, căn lề pixel các tab, 3 nút `RUNE_INFUSION`, và hiển thị `1..maxSockets` socket states.
4. **Proto-D — Resource Pack Rendering (`item_model`, Armor Layers & Fallback):**
   - Kiểm chứng `item_model` (weapons, icons, avatars), `EquippableComponent` 2D armor layer vs 3D geometry limits, và fallback khi Resource Pack bị từ chối/lỗi.

---

## 2. Phân loại Khả thi & Quy tắc `OPEN_DECISION`

| Hạng mục | Phân loại | Quy tắc xử lý |
|---|---|---|
| `item_model`, `UseCooldownComponent`, click-region protection, Vanilla fallback | `VERIFIED_BY_SOURCE` | Giữ nguyên kiến trúc hiện có |
| GUI font glyph alignment, HUD placement, Male/Female GUI model scale, Armor geometry | `PROTOTYPE_REQUIRED` | Kiểm chứng trong `UX-S0B` sau khi có asset export |
| Arbitrary screen-positioned pixel widgets ngoài ActionBar/BossBar/Hotbar | `CLIENT_LIMITATION` | Không dùng mod; mở `OPEN_DECISION` nếu phát sinh yêu cầu vượt Vanilla `1.21.4` |
| Remote Drive asset files (`VREF-UI-MAIN`, `VREF-HUD-BRONZE`, `VREF-BLACKSMITH-BRONZE`, 3D folders) | `BLOCKED` | Chờ Owner export cục bộ cho `UX-S0A` |

> [!IMPORTANT]
> Mọi prototype `Proto-A..Proto-D` bắt buộc xuất đủ **9 bằng chứng Visual Fidelity Acceptance** (`M3_UX_08`) và ghi nhận mọi sai khác. Tuyệt đối không tự phê duyệt sai khác hoặc tự chuyển sang `UX-S1..UX-S4`.
