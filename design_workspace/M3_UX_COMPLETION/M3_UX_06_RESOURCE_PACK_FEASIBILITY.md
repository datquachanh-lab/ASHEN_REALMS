# M3_UX_06_RESOURCE_PACK_FEASIBILITY.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06

---

## 1. Tóm tắt Khả thi (Revision 2 — Đã loại bỏ tuyên bố chưa qua Prototype)

Chi tiết phân loại đầy đủ (`VERIFIED_BY_SOURCE`, `VERIFIED_BY_EXISTING_ASSET`, `PROTOTYPE_REQUIRED`, `CLIENT_LIMITATION`, `BLOCKED`) và kế hoạch kiểm chứng nằm tại:
- [M3_UX_11_ASSET_INVENTORY_AND_MAPPING.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_11_ASSET_INVENTORY_AND_MAPPING.md)
- [M3_UX_13_RENDERING_PROTOTYPE_PLAN.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_UX_COMPLETION/M3_UX_13_RENDERING_PROTOTYPE_PLAN.md)

- **Đã xác minh từ Source (`VERIFIED_BY_SOURCE`):** `item_model` (`setItemModel`), `UseCooldownComponent` (`setCooldownGroup`), click-region protection, Vanilla placeholder fallback (`PaperAssetResolver`).
- **Bắt buộc Prototype ở `UX-S0` (`PROTOTYPE_REQUIRED`):** Font glyph alignment GUI 54 ô, ActionBar/BossBar width ở GUI Scale `2/3/4`, Male/Female model scale, và `EquippableComponent` 2D armor layer vs 3D geometry.
- **Giới hạn Vanilla Client (`CLIENT_LIMITATION`):** Không vẽ được arbitrary screen-positioned pixel widget ngoài ActionBar/BossBar/Hotbar nếu không dùng Client Mod (giữ ưu tiên Vanilla Client, không thêm paid plugin).
- **Tài nguyên Drive (`BLOCKED`):** Chưa có export cục bộ từ 4 thư mục Google Drive.
