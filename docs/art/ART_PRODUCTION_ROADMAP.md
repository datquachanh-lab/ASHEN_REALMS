# ASHEN REALMS – LỘ TRÌNH SẢN XUẤT ART & PIPELINE (`ART_PRODUCTION_ROADMAP.md`)

**Cập nhật:** 2026-12-06 (Sau Phase 1.1 – Export & Integration Validation)  
**Trạng thái hiện tại:** **`PHASE 1.1 – CONDITIONAL PASS`** (Chưa tự động chuyển sang Phase 2).

---

## 1. Pipeline sản xuất Model đã xác minh

```text
[1. Dựng hình, Rig, Pixel Art Closest & QA đa góc trong Blender 5.3.0]
   └─ Custom Skills: ashen-realms-art-direction, minecraft-*, medieval-rpg-modeling
        │
        ▼
[2. Chuyển đổi & Kiểm tra trực quan trong Blockbench 5.2.4]
   ├─ Pipeline A (Items/Weapons): -> MC Java 1.21.4 JSON + PNG (pack_format 46)
   └─ Pipeline B/C (Boss/NPC/Race Attachments): -> .bbmodel (4.10, bedrock)
        │
        ▼
[3. Tích hợp Paper 1.21.4 (Java 21)]
   ├─ BetterModel 2.2.0 (V1_21_R3) -> build.zip Resource Pack + Display Entities
   └─ Vanilla Resource Pack 1.21.4 (item_model)
```

---

## 2. Điều kiện mở khóa Phase 2 (Human Character Production)

1. Owner hoàn tất các bài test Client thủ công (`G04–G20`, `G24`) trên sandbox `127.0.0.1:25575` và xác nhận hiển thị đạt chuẩn.
2. Owner phê duyệt bảng ngân sách trong `DYNAMIC_MODEL_BUDGET_PROPOSAL.md`.
3. Owner ra lệnh chính thức chuyển sang **Phase 2**.
