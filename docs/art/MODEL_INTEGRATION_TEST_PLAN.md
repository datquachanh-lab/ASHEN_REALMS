# ASHEN REALMS – KẾ HOẠCH KIỂM THỬ TÍCH HỢP MODEL (`MODEL_INTEGRATION_TEST_PLAN.md`)

**Ngày lập:** 2026-12-06  
**Sandbox Server:** `sandbox/model-integration/server/` (`127.0.0.1:25575`, `Paper 1.21.4 #232`, `Java 21`, `BetterModel 2.2.0`, `online-mode=true`)

---

## 1. Phạm vi & Ngưỡng an toàn (Safety Stop Thresholds)

- **JVM Sandbox:** `-Xms512M -Xmx1024M` (điều chỉnh phù hợp theo `FreeRAM_GB=1.01–1.65 GB` thực tế tại thời điểm test).
- **Điều kiện dừng khẩn cấp:** Dừng ngay nếu `OutOfMemoryError`, server watchdog, TPS `< 18.0`, hoặc RAM trống hệ thống `< 500 MB`.
- **Phân tách môi trường:** Tuyệt đối không chạy trên `server/` chính hoặc đụng vào database / `AshenRPG`.

---

## 2. Danh mục 25 Test Cases (`G01–G25`)

- **Nhóm Server-side (Agent thực thi được):** `G01` Startup, `G02` Import `.bbmodel`, `G03` Texture Loading, `G21` Resource Pack Reload, `G23` Server Restart.
- **Nhóm Yêu cầu Minecraft Client / Người chơi thật (`MANUAL OWNER TEST REQUIRED`):** `G04` Static Entity Display, `G05` Idle Animation, `G06` Walk Animation, `G07` Animation Switching, `G08` Model Spawn & Despawn (qua player/location), `G09–G12` Player Ear/Horn/Tail/Wing Attachment, `G13–G19` Movement/Rotation/Sneak/Sprint/Teleport/World Change/Death/Logout Sync, `G20` Late-join Multiplayer Visibility, `G22` Plugin Disable Cleanup, `G24` First-person Camera Obstruction, `G25` Display Entity Leak Detection.
