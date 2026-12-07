# M3_UX_01_DESIGN_SYSTEM.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`5/5` UX Decisions Approved — `2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Design System Lock — Phân tách Đúng Theo Từng Reference Đã Duyệt

Mỗi giao diện bắt buộc tuân thủ **đúng** Visual Reference được Owner phê duyệt tại [M3_UX_16_OWNER_VISUAL_DIRECTION_REGISTER.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_16_OWNER_VISUAL_DIRECTION_REGISTER.md) và [M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md):

1. **Character & Equipment GUI -> `VREF-UI-MAIN` (`AUTHORITATIVE — OWNER APPROVED — LOCKED`):**
   - Nguồn: `https://drive.google.com/drive/folders/1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e?usp=drive_link`.
   - Bảo toàn nguyên bản: bố cục gốc, vị trí các ô trang bị, bố cục bảng chỉ số, hoa văn/khung viền, và toàn bộ **14 biến thể nhân vật (`7` Races × `Male/Female`)**.
   - **Cấm trộn palette:** Không áp bảng màu nâu đồng của `VREF-HUD-BRONZE` hoặc `VREF-BLACKSMITH-BRONZE` lên Character & Equipment GUI nếu điều đó làm thay đổi thiết kế gốc đã LOCK.
2. **Combat HUD & Skill Hotbar -> `VREF-HUD-BRONZE` (`OWNER APPROVED — LOCKED`):**
   - Tuân thủ phong cách nâu đồng (`#49352D` / Antique Gold `#D4AF37`) theo concept HUD đã được Owner phê duyệt.
3. **Blacksmith 6-Tab GUI -> `VREF-BLACKSMITH-BRONZE` (`OWNER APPROVED — LOCKED`):**
   - Tuân thủ phong cách nâu đồng (`#49352D` / Antique Gold `#D4AF37`) theo concept Blacksmith đã được Owner phê duyệt.
4. **Weapons, Armor & Shared Models (`OWNER LOCKED`):**
   - `VREF-WPN-3D` (`1yuLx29y...`), `VREF-ARM-3D` (`1cpDA2PW...`), `VREF-UI-MODELS` (`14u1-TdO...`) — không thay đổi geometry, proportions, textures, colors, hay asset identity.

> [!IMPORTANT]
> Không tự phê duyệt mã màu bổ sung ngoài màu trích xuất trực tiếp từ các reference gốc ở bước `UX-S0A`. Nếu thiếu asset hoặc Vanilla Client `1.21.4` không thể tái hiện chính xác, lập **`OPEN_DECISION`** trình Owner — không tự tạo phương án thay thế.

## 2. Quy tắc An toàn & Bản địa hóa

1. **Mỗi nút 1 hành động:** Tách độc lập `Unlock Socket`, `Infuse Rune`, `Repair Broken Socket`.
2. **100% Tiếng Việt MMORPG tự nhiên:** Tách `TxStatus` khỏi `Gameplay Outcome` qua structured `payloadJson`; 0 internal IDs.
3. **Vanilla Client `1.21.4` First:** Không dùng client mod, không dùng paid plugin khi chưa có Owner approval.
