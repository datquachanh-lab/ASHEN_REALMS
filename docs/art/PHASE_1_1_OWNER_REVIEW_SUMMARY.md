# ASHEN REALMS – TÓM TẮT TRÌNH OWNER PHÊ DUYỆT PHASE 1.1 (`PHASE_1_1_OWNER_REVIEW_SUMMARY.md`)

**Ngày lập:** 2026-12-06  
**Kết luận đề xuất:** **`PHASE 1.1 – CONDITIONAL PASS`**  
*(Đã hoàn thành toàn bộ hạ tầng Blender -> Blockbench -> BetterModel -> Paper 1.21.4 trên server; còn các bài test hiển thị trực quan trên Minecraft Client cần Owner thực hiện trực tiếp).*

---

## 1. Tóm tắt 12 Acceptance Gates

| Gate | Nội dung | Trạng thái | Ghi chú |
|---|---|---|---|
| **GATE 01** | Blockbench chính thức hoạt động | **PASS** | `Blockbench 5.2.4` đã cài, xác minh SHA-256 & chữ ký số, khởi động OK |
| **GATE 02** | BetterModel tương thích Paper 1.21.4 & Java 21 | **PASS** | `BetterModel 2.2.0` (`MajorVersion=65`, `V1_21_R3`); phát hiện `3.x` đòi Java 25 |
| **GATE 03** | Pipeline tạo MC Java Item Model | **PASS** | Đã xuất `asset_01_medieval_sword` chuẩn 1.21.4 (`pack_format: 46`) |
| **GATE 04** | Pipeline tạo `.bbmodel` | **PASS** | Đã xuất `asset_02/03/04.bbmodel` & nạp thành công vào BetterModel |
| **GATE 05** | Bảo toàn UV, texture, pivot, hierarchy | **PASS** | Kiểm chứng cả trong Blender & trong `build.zip` của BetterModel |
| **GATE 06** | Animation hoạt động trong BetterModel | **MANUAL OWNER TEST REQUIRED** | Đã xác minh keyframe trong `.bbmodel`, cần Owner nhìn trong Client |
| **GATE 07** | Resource Pack hiển thị đúng trên MC Client | **MANUAL OWNER TEST REQUIRED** | Đã kiểm tra JSON & SHA-1; cần Client vào game |
| **GATE 08** | Race Attachment được kiểm chứng | **MANUAL OWNER TEST REQUIRED** | Đã tạo & nạp `asset_03_race_attachment_test.bbmodel`; cần test góc nhìn 1 & 3 |
| **GATE 09** | Multiplayer synchronization | **MANUAL OWNER TEST REQUIRED** | Cần 2 tài khoản thật kiểm tra late-join & movement sync |
| **GATE 10** | Benchmark có dữ liệu thô & phương pháp | **PASS** (Server/Asset) / **NOT TESTED** (Client FPS) | Đã lưu `benchmark_summary.csv` & `benchmark_assets_metrics.json` |
| **GATE 11** | Đề xuất Dynamic Model Budget | **PASS** | Đã lập bảng 11 nhóm trong `DYNAMIC_MODEL_BUDGET_PROPOSAL.md` |
| **GATE 12** | Bảo toàn source code, database, server chính | **PASS** | Không thay đổi `src/`, `MASTER_BLUEPRINT.md`, database hay `server/` |

---

## 2. Hướng dẫn Owner kiểm thử thủ công trên Minecraft Client (Sandbox `127.0.0.1:25575`)

1. **Khởi động sandbox server:** Chạy `java -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui` tại `sandbox/model-integration/server/`.
2. **Kết nối Client Minecraft Java `1.21.4`** tới `127.0.0.1:25575` (và nạp thử `art/pipeline_tests/resourcepack/ashen_pipeline_test_rp.zip` hoặc dùng `build.zip` của BetterModel).
3. **Kiểm tra Item (`G07` / Gate 07):** Cấp item có `minecraft:item_model="ashen_pipeline_test:asset_01_medieval_sword"` -> kiểm tra góc nhìn 1, góc nhìn 3, GUI slot.
4. **Kiểm tra Entity & Animation (`G04–G08`):** Dùng `/bettermodel spawn` / `/bettermodel play` với `asset_04_animated_entity` -> kiểm tra `idle`, `walk`, `wing_tail_test`.
5. **Kiểm tra Race Attachment & Góc nhìn 1 (`G09–G12`, `G24`):** Dùng `/bettermodel disguise` hoặc gắn `asset_03_race_attachment_test` -> kiểm tra F5 (góc nhìn 3) và góc nhìn 1 (không che tầm nhìn), thử sneak/sprint/teleport.
6. **Kiểm tra Multiplayer (`G20`):** Kết nối thêm Client thứ 2 sau khi đã spawn/gắn model để kiểm tra late-join sync.
