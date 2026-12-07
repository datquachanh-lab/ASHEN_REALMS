# ASHEN REALMS – BÁO CÁO TƯƠNG THÍCH BETTERMODEL (`BETTERMODEL_COMPATIBILITY_REPORT.md`)

**Ngày xác minh:** 2026-12-06  
**Nguồn chính thức:** `https://github.com/toxicity188/BetterModel` | `https://modrinth.com/plugin/bettermodel`  
**License:** `MIT License`

---

## 1. Lựa chọn phiên bản (Phát hiện tương thích Java 21)

- **Từ chối các bản `3.0.0` – `3.8.0`:** Kiểm tra bytecode thực tế (`kr/toxicity/model/paper/BetterModelLoader.class`) trên `bettermodel-3.8.0-paper.jar`, `3.6.0`, `3.0.2` cho thấy tất cả đều biên dịch ở **`MajorVersion=69` (Java 25)**. Do môi trường dự án khóa ở **Java JDK 21 (`21.0.13.1`)**, nhóm phiên bản `3.x` **không tương thích** (`UnsupportedClassVersionError`).
- **Phiên bản được chọn và xác minh:** **`BetterModel 2.2.0`** (`BetterModel-2.2.0-paper.jar`, phát hành `2026-03-04`):
  - **Bytecode:** `MajorVersion=65` (**Java 21** — **PASS**).
  - **SHA-256:** `625b96e1e710c530656eba4973070b4433b349f4636c1fe92f4249d238ff83af`.
  - **NMS hỗ trợ trong JAR:** `v1_21_R1`, **`v1_21_R3` (1.21.4)**, `v1_21_R4`, `v1_21_R5`, `v1_21_R6`, `v1_21_R7`.
  - **Dependencies:** Không bắt buộc plugin ngoài (`Citizens`, `MythicMobs`, `Nexo`, `SkinsRestorer` đều `required: false`). Không yêu cầu Client Mod.

---

## 2. Xác minh tính năng & Giới hạn

| Chức năng | Trạng thái | Ghi chú thực tế |
|---|---|---|
| Startup trên Paper `1.21.4-232` + Java 21 | **PASS** | `Plugin is loaded. (952–1,240 ms)`, `NMS version: V1_21_R3` |
| Import `.bbmodel` (`format 4.10`, `bedrock`) | **PASS** | Nạp thành công `asset_02`, `asset_03`, `asset_04` và `bench_geo_8..128` |
| Sinh Resource Pack (`build.zip`) | **PASS** | Sinh `build.zip` (`5,932` entries) có texture PNG và model JSON từng bone |
| Custom Entity Model / Animation / Bone Hierarchy | **MANUAL OWNER TEST REQUIRED** | Đã xác minh parse dữ liệu trên server; hiển thị in-game cần Minecraft Client |
| Player Attachment (tai/sừng/đuôi/cánh) & Limb Tracking | **MANUAL OWNER TEST REQUIRED** | BetterModel 2.2.0 có `DynamicUV` & lệnh `/bettermodel disguise`; cần test thực tế trên Client và kiểm tra góc nhìn thứ nhất (`G24`) |
| Thay thế hoàn toàn mesh nhân vật người chơi | **UNSUPPORTED / NEEDS REVIEW** | Vanilla client vẫn render tay góc nhìn thứ nhất theo skin Mojang; BetterModel hoạt động qua Display Entity packet ở góc nhìn thứ ba |
