# ASHEN REALMS – BÁO CÁO PIPELINE BLENDER → BLOCKBENCH (`BLENDER_BLOCKBENCH_PIPELINE.md`)

**Ngày kiểm thử:** 2026-12-06  
**Công cụ chuyển đổi thử nghiệm:** `art/pipeline_tests/tools/build_and_export_test_assets.py`

---

## 1. Bộ 4 Asset kỹ thuật thử nghiệm

| Asset ID | Mô tả kỹ thuật | Pipeline | Kết quả Blender & Export |
|---|---|---|---|
| `asset_01_medieval_sword` | Kiếm Medieval RPG (`5` cuboids, `16×16` pixel PNG) | **Pipeline A – Item** | **PASS** (`.blend`, `.png`, MC 1.21.4 `models/item/*.json`, `items/*.json`) |
| `asset_02_test_humanoid` | Humanoid khối 6 phần (`6` cuboids, `7` bones, `32×32` PNG) | **Pipeline B – Entity** | **PASS** (`.blend`, `.bbmodel` nạp thành công vào BetterModel 2.2.0) |
| `asset_03_race_attachment_test` | Tai, Sừng, Đuôi, Cánh (`7` cuboids, `9` bones, `1` anim) | **Pipeline C – Attachment** | **PASS** (`.blend`, `.bbmodel` nạp thành công vào BetterModel 2.2.0) |
| `asset_04_animated_entity` | Entity có `idle`, `walk`, `wing_tail_test` (`9` cuboids, `10` bones, `3` anims) | **Pipeline B – Animated** | **PASS** (`.blend`, `.bbmodel` nạp thành công vào BetterModel 2.2.0) |

---

## 2. Kiểm tra bảo toàn dữ liệu (Checkpoint C.4)

- **Hệ trục tọa độ:** Đã xác minh ánh xạ Blender Z-up `(X, Y_depth, Z_up)` sang Minecraft/Blockbench Y-up `(X, Y_up, Z_depth)` với tỷ lệ `1 px = 0.0625 m`.
- **Cuboid, Pivot, Bone Hierarchy:** Bảo toàn `from`/`to`, `origin`, cây `outliner` cha-con giữa `root`, `body`, `head`, tay, chân, tai, sừng, đuôi, cánh.
- **UV & Texture:** Bảo toàn kích thước (`16×16`, `32×32`), kênh Alpha RGBA, `interpolation='Closest'` trong Blender; BetterModel 2.2.0 đã giải mã base64 PNG và sinh đúng các file `.png` + `.json` từng bone trong `build.zip`.
- **Animation:** Bảo toàn keyframe (`idle`, `walk`, `wing_tail_test`, `length: 1.0`, `loop: "loop"`). Lưu ý: hiển thị chuyển động thực tế trong game cần kiểm tra trên Minecraft Client (**MANUAL OWNER TEST REQUIRED**).
- **Kiểm tra đa góc Blender (`look`):** Đã chụp và kiểm tra trực quan Front, Right, Back, Three-quarter cho `asset_01_medieval_sword` và `asset_04_animated_entity` (`art/pipeline_tests/renders/`).
- **Giới hạn GLB/FBX:** Đã xác nhận `GLB` và `FBX` chỉ là định dạng trung gian/external engine, **không** dùng trực tiếp để chuyển sang `.bbmodel` có animation/pivot chuẩn mà không qua exporter JSON chuyên biệt.
