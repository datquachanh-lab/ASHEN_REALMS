# M3_UX_15_FINAL_DESIGN_REVIEW.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · `M3-UX-01` **Revision 2.1**
> **Authority:** PROJECT OWNER (`2026-12-06`)
> **Governance Verdict:** **`M3 UX — ALL OWNER DESIGN DECISIONS APPROVED — ORIGINAL ASSETS LOCKED — LIMITED PROTOTYPE AUTHORIZED`**
> **Active Stop Gate:** **`M3 UX-S0 — ASSET EXPORT REQUIRED`**

---

## 1. Xác nhận Hoàn thiện Hồ sơ Revision 2.1

1. **Official Owner Design Approval (`5/5 APPROVED`):** Đã ghi nhận đầy đủ `UX-D01..UX-D05 = APPROVED` tại `M3_UX_09`, `M3_UX_16`, `M3_UX_18`.
2. **Authoritative Visual Reference Lock (`M3_UX_10`, `M3_UX_16`, `M3_UX_19`):**
   - `VREF-UI-MAIN` (`1aP-aaizVDyT2Jv3hHJuXZLiJdrb65z7e`): khóa tuyệt đối cho Character & Equipment GUI cùng đủ **14 biến thể nhân vật (`7` Races × `Male/Female`)**.
   - `VREF-HUD-BRONZE` & `VREF-BLACKSMITH-BRONZE`: khóa riêng cho Combat HUD/Skill Hotbar và Blacksmith GUI, **cấm** áp palette nâu đồng đè lên Character GUI đã LOCK.
3. **Original Asset Preservation Contract (`M3_UX_19`):** Khóa đầy đủ 14 tiêu chí cấm sửa đổi, quy trình nhập 8 bước (SHA-256 gốc, read-only `originals/`, `staging/`), và cơ chế leo thang `OPEN_DECISION`.
4. **Visual Fidelity Acceptance (`M3_UX_08`):** Bổ sung đủ 9 tiêu chí đối chiếu song song cho từng giao diện; cấm tự phê duyệt sai khác.
5. **Authorization Boundary (`M3_UX_07`, `M3_UX_16`, `M3_UX_18`):**
   - `UX-S0A` (Asset Import & Visual Spec): **AUTHORIZED** -> hiện **`BLOCKED — ASSET EXPORT REQUIRED`** (workspace có `0` file asset gốc export).
   - `UX-S0B` (Isolated Rendering Prototype): **AUTHORIZED (LIMITED)** -> chờ `UX-S0A`.
   - `UX-S1..UX-S4` (Full Implementation): **`NOT GRANTED`**.
6. **Hard Guardrails Verified:** Không sửa production source, không thay candidate JAR (`974171BC...`), không Git mutation, không deploy live, không tự duyệt `P05–P07`, không mở M4, bảo toàn `705` baseline tests & `9` M3 Owner Decisions.

**STOP AT: M3 UX-S0 — ASSET EXPORT REQUIRED.**
