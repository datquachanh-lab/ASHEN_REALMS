# ASHEN REALMS – BÁO CÁO KẾT QUẢ KIỂM THỬ TÍCH HỢP (`MODEL_INTEGRATION_TEST_REPORT.md`)

**Ngày thực hiện:** 2026-12-06  
**Logs lưu trữ:** `sandbox/model-integration/logs/boot_test_2_latest.log`, `boot_test_3_debug.log`, `boot_test_4_clean.log`, `benchmark_run.log`

---

## Ma trận kết quả `G01–G25`

| ID | Tên bài test | Trạng thái | Bằng chứng / Ghi chú |
|---|---|---|---|
| **G01** | BetterModel Startup | **PASS** | `BetterModel v2.2.0` enabled trên Paper 1.21.4 (`V1_21_R3`) trong `952–1,102 ms`, không `ClassNotFoundException` / `UnsupportedClassVersionError` |
| **G02** | Import `.bbmodel` | **PASS** | `boot_test_3_debug.log`: nạp thành công `asset_02_test_humanoid.bbmodel`, `asset_03_race_attachment_test.bbmodel`, `asset_04_animated_entity.bbmodel` |
| **G03** | Texture Loading | **PASS** | `build.zip` chứa đầy đủ 3 file PNG (`735`, `673`, `735 bytes`) và model JSON từng bone |
| **G04** | Static Entity Display | **MANUAL OWNER TEST REQUIRED** | Cần Minecraft Client quan sát thực tế |
| **G05** | Idle Animation | **MANUAL OWNER TEST REQUIRED** | Cần Minecraft Client quan sát thực tế |
| **G06** | Walk Animation | **MANUAL OWNER TEST REQUIRED** | Cần Minecraft Client quan sát thực tế |
| **G07** | Animation Switching | **MANUAL OWNER TEST REQUIRED** | Cần Minecraft Client thực hiện `/bettermodel play` |
| **G08** | Model Spawn & Despawn | **PARTIAL PASS** | Console `bettermodel spawn` báo thiếu tham số vị trí/người chơi; cần test đầy đủ trong game |
| **G09–G12** | Player Ear / Horn / Tail / Wing Attachment | **MANUAL OWNER TEST REQUIRED** | Cần kiểm tra bằng tài khoản thật qua `/bettermodel disguise` hoặc API trên Client |
| **G13–G19** | Sync Movement, Rotation, Sneak, Sprint, Teleport, World, Death, Relog | **MANUAL OWNER TEST REQUIRED** | Yêu cầu Minecraft Client thật |
| **G20** | Late-join Multiplayer Visibility | **MANUAL OWNER TEST REQUIRED** | Yêu cầu 2 Minecraft Client thật kết nối vào sandbox |
| **G21** | Resource Pack Reload | **PASS** | Đã test `bettermodel reload` và tái tạo `build.zip` (`2,676,794 -> 2,703,939 bytes`) không lỗi |
| **G22** | Plugin Disable & Cleanup | **NOT TESTED** | Chưa kiểm tra unload động khi đang có entity đang spawn |
| **G23** | Server Restart | **PASS** | Đã khởi động và tắt sạch 4 lần liên tiếp, không hỏng world/config |
| **G24** | First-person Camera Obstruction | **MANUAL OWNER TEST REQUIRED** | Kiểm tra tầm nhìn thứ nhất khi đeo sừng/cánh/tai |
| **G25** | Display Entity Leak Detection | **NOT TESTED** | Cần đo trước/sau khi spawn & despawn trên phiên có người chơi |
