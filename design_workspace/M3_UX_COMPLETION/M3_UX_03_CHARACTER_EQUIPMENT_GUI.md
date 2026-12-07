# M3_UX_03_CHARACTER_EQUIPMENT_GUI.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **UX-D02 Status:** **`APPROVED — LOCKED TO VREF-UI-MAIN`** (`2026-12-06`)
> **Mode:** `PLAN & DESIGN ONLY`

---

## 1. Khóa Thiết kế Tuyệt đối theo `VREF-UI-MAIN`

- **Authoritative Source:** `https://drive.google.com/drive/folders/1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e?usp=drive_link` (`VREF-UI-MAIN`).
- **Ràng buộc bất biến (`M3_UX_19_ORIGINAL_ASSET_PRESERVATION_CONTRACT.md`):**
  - `VREF-UI-MAIN` là nguồn tham chiếu bắt buộc duy nhất cho Character & Equipment GUI — **không** coi là nguồn cảm hứng để tự thiết kế lại và **không** áp bảng màu nâu đồng của `VREF-HUD-BRONZE` / `VREF-BLACKSMITH-BRONZE` đè lên Character GUI.
  - Bảo toàn nguyên trạng toàn bộ **14 biến thể nhân vật** (`Human`, `High Elf`, `Dwarf`, `Drakari`, `Beastfolk`, `Umbrakin`, `Seraphim` — mỗi chủng tộc đủ cả `Male` và `Female`), không sửa geometry, tỷ lệ, silhouette, màu sắc, kiểu tóc hay khuôn mặt.
  - Bảo toàn nguyên trạng bố cục gốc: vị trí các ô trang bị (`WEAPON`, `HELMET`, `CHESTPLATE`, `LEGGINGS`, `BOOTS`, `RING`, `AMULET`), bố cục bảng chỉ số (`Race`, `Class`, `Level`, `Gold`, Primary & Secondary Stats), hoa văn và thành phần trang trí gốc.
  - **Nếu Vanilla Client `1.21.4` gặp giới hạn tái hiện bất kỳ chi tiết nào của `VREF-UI-MAIN`:** Bắt buộc mở **`OPEN_DECISION`** trình Owner — không tự đơn giản hóa hay thay thế bằng AI-generated asset.

## 2. Khả năng Tương thích Lệnh & An toàn Giao dịch Trang bị

- **Command Compatibility:** `/ashen profile` mở Character & Equipment GUI (`AshenGuiHolder.GuiType.CHARACTER_PROFILE`); giữ nguyên `/ashen profile text` và `/ashen admin info <player>` cho chẩn đoán nhanh.
- **Equipment Transaction Safety:** Toàn bộ luồng atomic Equip / Replace / Unequip (`TransactionCoordinator` + `EquipmentManager`), kiểm tra ownership, `CLASS_BOUND`, revision, inventory full, pending delivery, repeated clicks, session invalidation, disconnect/restart, và **Compare hoàn toàn non-mutating** tuân thủ [M3_UX_14_EQUIPMENT_TRANSACTION_SAFETY.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_14_EQUIPMENT_TRANSACTION_SAFETY.md).
- **Trạng thái hiện tại:** `UX-S0A` đang **`BLOCKED — ASSET EXPORT REQUIRED`** (chưa có export cục bộ từ `VREF-UI-MAIN` để lập bản đối chiếu tọa độ slot chính xác và chạy prototype cô lập `UX-S0B`).
