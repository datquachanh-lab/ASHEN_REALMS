# M3_UX_00_CURRENT_INTERFACE_AUDIT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06
> **Baseline:** `705/705 PASS` (`69` suites), Paper `1.21.4`, Java `21`, SQLite V3

---

## 1. Truy vết 9 Phản hồi Real-Client về Source Code

| # | Phản hồi Owner | Nguyên nhân kỹ thuật xác minh từ Source | Bằng chứng |
|---|---|---|---|
| 1 | Skill Hotbar chưa thiết kế | `PaperHotbar` chỉ đặt 7 item đơn giản, chưa có frame/font/custom model theo trạng thái | `PaperHotbar.java:62-68` |
| 2 | Skill dùng Vanilla Placeholder giống nhau | Mọi skill slot 2–7 (`!b.weapon()`) dùng chung `Material.AMETHYST_SHARD` và không gọi `setItemModel`; bắt buộc `stack.getAmount() == 1` (`PaperHotbar.matches`) | `PaperHotbar.java:63, 81, 112-118` |
| 3 | HUD HP/MP/STA/Poise chưa đạt chuẩn MMORPG | `ActionBarFormatter.format` chỉ xuất chuỗi ASCII `HP \| MP \| STA \| POISE`, thiếu bar trực quan & Dash indicator | `ActionBarFormatter.java:9-52` |
| 4 | Giao diện cường hóa & quản lý trang bị khó hiểu | Chỉ có `/ashen profile` chat text; chưa có Character & Equipment GUI; `BlacksmithGui` dùng 1 `ACTION_SLOT` đơn lẻ | `AshenCommand.java`, `BlacksmithGui.java:59` |
| 5 | Rune Infusion không thể hiện rõ thao tác | 1 nút `ACTION_SLOT` gộp chung `repairBrokenSocket`, `unlockSocket`, `infuseRune` | `BlacksmithGui.java:300-319, 670-685` |
| 6 | Lặp thông báo `Maximum sockets (3) already reached` | `SocketState.freeSockets()` = `unlockedSockets - socketedRunes.size()`. Khi đã mở đủ `maxSockets` và khảm đầy rune (`freeSockets() == 0`), nhánh `else if (freeSockets() <= 0)` gọi nhầm `unlockSocket` | `SocketState.java:37-39`, `BlacksmithGui.java:308-310`, `RuneInfusionService.java:55-58` |
| 7 | Thông báo `Committed and delivered` | `TransactionCoordinator` trả chuỗi kỹ thuật tiếng Anh; trong khi `TierUpgradeEngine` & `RuneInfusionService` đã có sẵn `succeeded`, `pityTriggered`, `brokenSockets` trong `payloadJson` | `TransactionCoordinator.java:299`, `TierUpgradeEngine.java:107-113`, `RuneInfusionService.java:138-142` |
| 8 | Tooltip vẫn hiện Vanilla `Attack Damage` / `Attack Speed` | Trên Paper `1.21.4`, `ItemFlag.HIDE_ATTRIBUTES` không ẩn default item attributes của vũ khí/giáp Vanilla khi `AttributeModifiers` chưa được set explicit/removed | `ItemBuilder.java:50`, `BlacksmithGui.java:587` |
| 9 | Craft T1 & nhận vũ khí đã chạy | `M3-RUNTIME-002..004` đã xử lý (`705/705 PASS`), sẵn sàng cho lớp UX | `BlacksmithGui.java`, `PlayerConnectionListener.java` |

## 2. Asset Drive Audit Status

- Đã quét workspace cục bộ: `0` tệp `.png`/`.bbmodel`/resource-pack `.json`; kho Google Drive (`1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e`, `14u1-TdO...`, `1yuLx29y...`, `1cpDA2PW...`) ở trạng thái **`BLOCKED`** cho đến khi Owner cung cấp bản export cho `UX-S0`.
