# ASHEN REALMS – XÁC MINH RESOURCE PACK 1.21.4 (`RESOURCEPACK_1_21_4_VALIDATION.md`)

**Ngày kiểm tra:** 2026-12-06  
**Namespace thử nghiệm:** `ashen_pipeline_test` (không ghi đè namespace chính của ASHEN REALMS)

---

## 1. Cấu trúc chuẩn Minecraft Java 1.21.4

- **`pack.mcmeta`**: `pack_format: 46` (chuẩn Minecraft Java 1.21.4).
- **Item Definition (`1.21.4`):** `assets/ashen_pipeline_test/items/asset_01_medieval_sword.json` sử dụng `{"model": {"type": "minecraft:model", "model": "ashen_pipeline_test:item/asset_01_medieval_sword"}}` (tương thích `minecraft:item_model` component của 1.21.4).
- **Model JSON:** `assets/ashen_pipeline_test/models/item/asset_01_medieval_sword.json` (gồm `elements`, `display` cho `firstperson_righthand`, `thirdperson_righthand`, `gui`).
- **Texture PNG:** `assets/ashen_pipeline_test/textures/item/asset_01_medieval_sword.png` (`16×16`).

---

## 2. Kết quả kiểm tra

| Hạng mục | Trạng thái | Bằng chứng |
|---|---|---|
| JSON syntax & `pack.mcmeta` (`pack_format: 46`) | **PASS** | Đã kiểm tra toàn bộ `10` file JSON/BBModel không lỗi (`c4_and_f_validation.json`) |
| Đóng gói ZIP & SHA-1 | **PASS** | `ashen_pipeline_test_rp.zip` (`2,243 bytes`), `SHA-1: ef325f11393d69083e9f5498173fae035080c6a8` |
| Tích hợp với BetterModel `build.zip` | **PASS** | BetterModel dùng namespace riêng `bettermodel` (`item-namespace: bm_models`, `leather_horse_armor`), không xung đột với `ashen_pipeline_test` |
| Hiển thị góc nhìn 1, 3, GUI, Reload trên Minecraft Client | **MANUAL OWNER TEST REQUIRED** | Chưa có Minecraft Client kết nối trong môi trường agent |
