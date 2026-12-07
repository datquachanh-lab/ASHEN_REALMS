# M3_FINAL_CLOSURE_REVIEW.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Verdict:** `M3 TECHNICALLY COMPLETE — CANDIDATE FREEZE — M3 FINAL OWNER ACCEPTANCE GATE`

---

## 1. Consolidated Acceptance Correction Summary (Tasks 1–7)

- **Task 1 (Owner Decision Traceability & `P05..P08` Alignment):**
  - Khôi phục chính xác **9** quyết định Owner (`GIT-01 B`, `M3-Q01 A`, `M3-Q02 A`, `M3-Q03 B`, `M3-Q04 B`, `M3-Q05 A`, `M3-Q06 B`, `M3-Q07 B`, `M3-Q08 A`) và loại bỏ hoàn toàn `M3-Q09` khỏi danh sách Owner Decision.
  - Chuẩn hóa lại mã `P05..P08` khớp 100% với `M3_06_OWNER_DECISION_REGISTER.md` (Rev 1.3) tại [M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md).
- **Task 2 (Seven-World Material Contract):**
  - Sửa `MaterialDefinition.MAX_FLOOR = 7` và ánh xạ 14 nguyên liệu trong `config/items.yml` thành **7 thế giới × 2 nguyên liệu/thế giới** (`Valthera`, `Sylvaris`, `Khaz Drumm`, `Drak'Thar`, `Fenrir`, `Noctharis`, `Aurelion`) khớp `MASTER_BLUEPRINT.md`.
  - Cập nhật `config/recipes.yml` để 4 vũ khí khởi đầu và 4 mảnh giáp `armor_ashen_*` chỉ dùng nguyên liệu World 1 (`Valthera`: `mat_floor_01` + `mat_floor_02`), được kiểm chứng tự động trong `M3BalanceRevalidationTest.sevenWorldMaterialContractAndClassIdentityLoadouts`.
- **Task 3 (Equipment Balance & Class Identity):**
  - Giải đáp đầy đủ 4 điểm bất thường (`Vanguard/Arcanist` ST parity, `Ranger` `67.3%` do `rune_ruby` + `STR`-biased set, `Warden` slot 2–5 là Healing/Shield `44.12` HPS / `20.82` shield/s, `EHP` tĩnh bằng nhau do cùng giáp/base stats).
  - Thử nghiệm loadout đúng bản sắc class (`rune_topaz` cho Ranger -> `314.78` ST Rotation DPS) mà **không** sửa Weapon Power hay công thức Combat đã LOCK. Chi tiết tại [M3_FINAL_BALANCE_REVALIDATION.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_FINAL_BALANCE_REVALIDATION.md).
- **Task 4 (Enhancement Economy Reconciliation):**
  - Tính toán đầy đủ `E[Attempts]`, `E[Stones]`, `E[Gold]`, `Max under Pity`, chi phí 7-slot loadout (`341,094g` ở `85..15` vs `212,779g` ở `90..30`), tác động `5:1` Fusion, Repair, Rune Infusion, và giải thích/đề xuất dùng `stone_t7` không thêm tier sau `T7`.
- **Task 5 (`CR-01` & `CR-02` Crash Evidence Gaps Closed):**
  - **`CR-01`:** Bổ sung `ItemTransactionLedger.findDeliveredByOwner` + `TransactionCoordinator.reconcilePendingDeliveries(UUID, Predicate, Callback)` nối với `BlacksmithGui`, tự động reconcile item thiếu khi crash sau `DELIVERED` ack trước lúc save player inventory (`crash05` PASS).
  - **`CR-02`:** Bổ sung `DurabilityDeathLedger.maxLastDeathId` + `CombatLife.ensureDeathSequenceAtLeast` gọi tại `AshenRPG.onEnable()`, chống trùng `deathId` sau full JVM/server restart (`crash06` PASS).
  - Chi tiết tại [M3_CRASH_BOUNDARY_VERIFICATION.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_CRASH_BOUNDARY_VERIFICATION.md).
- **Task 6 (Real-Client Sandbox & Checklist):**
  - Đồng bộ candidate JAR mới nhất vào `.runtime_sandbox/m3_s4_sandbox/plugins/AshenRPG.jar`, xác minh headless Paper `1.21.4` (`SANDBOX_BOOT_DONE=True`, `SANDBOX_EXIT_CODE=0`, `SCHEMA=[1, 2, 3]`, `INTEGRITY=ok`).
  - Cập nhật [M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md) (`RC-01..RC-23` + tách `RC-19A` Vanilla Placeholder vs `RC-19B` Custom 3D Rendering).
- **Task 7 (Full Regression & Packaging Gate):**
  - `mvn clean package`: `BUILD_EXIT_CODE=0`, **`700/700 PASS`** across **`67` suites** (`0` fail, `0` error, `0` skip, `DIFF=0`).
  - `target/AshenRPG.jar`: `15,154,046` bytes, `550` entries, `CRC_ERRORS=0`, `TEST_OVERLAP=0`, SHA-256 `BB00E9AE2ACFDEF3BC9627CD197870A79464B452650A7AB0125D311B351F9982`.
  - Governance `GIT-01=B` & `BASE-08 B` nguyên vẹn (`server/plugins/AshenRPG.jar` = `00762C3F...`, `test_runtime_server/.../ashen_realms.db` = `B83CB63A...`).
