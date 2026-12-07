# M3_UX_04_BLACKSMITH_GUI_DESIGN.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2**
> **Mode:** `PLAN & DESIGN ONLY`
> **Date:** 2026-12-06

---

## 1. Cập nhật An toàn cho 6 Tab (`BlacksmithGui`)

1. **`CRAFT_T1`:** Chọn 1 trong 18 công thức (với pagination nếu vượt `21` slots), hiển thị nguyên liệu đang có / yêu cầu, Gold cost, Item Preview (RPG stats, **không** lấy Vanilla Attack Damage làm Weapon Power), nút **Chế Tạo T1** riêng, và kết quả tiếng Việt.
2. **`TIER_UPGRADE`:** Chọn trang bị, hiển thị `Current -> Next Tier`, **Before/After RPG Stats** (`previewEquip`), **Stone** đang có / yêu cầu, **Gold**, **Tỷ lệ thành công**, **Failure Policy** (không mất đồ, tăng Pity), **Tiến độ Pity (`fail_count / pity-threshold`)**, nút xác nhận, trạng thái `T7 MAX TIER`, và kết quả đọc từ structured `payloadJson` (`succeeded`, `pityTriggered`).
3. **`REPAIR`:** Độ bền hiện tại / tối đa, chi phí Gold, preview 100%, nút **Sửa Trang Bị**.
4. **`RUNE_INFUSION` (Sửa lỗi `Maximum sockets` & Tách 3 nút độc lập):**
   - **Semantics xác minh từ `SocketState.java`:**
     - `unlockedSockets`: số ô đã mở khóa hợp lệ (`socketedRunes.size() <= unlockedSockets`).
     - `brokenSockets`: số ô bị nứt vỡ do khảm thất bại.
     - `freeSockets() = unlockedSockets - socketedRunes.size()`: số ô `EMPTY` sẵn sàng khảm.
     - **`maxSockets` đọc động từ `ItemTemplate.maxSockets()`** (`3` cho Vũ khí/Áo, `2` cho Mũ/Quần/Giày, `1` cho Nhẫn/Dây chuyền — **không hardcode `3`**).
   - **Hiển thị từng Socket (`1..template.maxSockets()`):** `LOCKED`, `EMPTY`, `INFUSED`, `BROKEN`.
   - **3 nút độc lập (không fallback sang action khác khi action hiện tại không hợp lệ):**
     - **Mở Khóa Ô Rune** (slot 38): chỉ gọi `unlockSocket` khi `unlockedSockets + brokenSockets < template.maxSockets()`.
     - **Khảm Rune** (slot 40): chỉ gọi `infuseRune` khi `freeSockets() > 0` và đã chọn Rune.
     - **Sửa Ô Rune Hỏng** (slot 42): chỉ gọi `repairBrokenSocket` khi `brokenSockets > 0`.
5. **`STONE_FUSION`:** Source -> Target Tier (`5:1`), số đá đang có / cần `5`, Gold cost, `T7` cap, kết quả.
6. **`STAT_PREVIEW`:** Before/After RPG Stats, chênh lệch `(+/-)`, `Weapon Power` (từ `WeaponPowerBridge`, không phải Vanilla), Tier multiplier, Rarity, Rune bonus, Set bonus, Độ bền — **0** DB mutation.
