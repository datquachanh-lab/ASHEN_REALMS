# M3_FINAL_OWNER_REVIEW.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Gate:** **M3 FINAL OWNER ACCEPTANCE GATE** (`CANDIDATE FREEZE` — chờ Owner phê duyệt `P05..P07` và thực hiện Real-Client Acceptance)
> **Detailed Parameter Package:** [M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md)
> **Real-Client Checklist:** [M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md)

---

## 1. Verified Technical Readiness

- **Regression:** `700/700 PASS` across `67` suites (`655` M2.2 + WP-03 baseline + `45` M3 tests; `0` fail, `0` error, `0` skip, `DIFF=0`).
- **Crash & Balance Verification:** `M3CrashBoundaryAndRecoveryTest` (`7/7 PASS`, gồm `CR-01` & `CR-02`) và `M3BalanceRevalidationTest` (`2/2 PASS`, gồm Seven-World Material Contract & Class Identity Loadouts).
- **Packaging & Sandbox:** Candidate `target/AshenRPG.jar` (`BB00E9AE2ACFDEF3BC9627CD197870A79464B452650A7AB0125D311B351F9982`, `15,154,046` bytes, `550` entries, `CRC_ERRORS=0`, `TEST_OVERLAP=0`); headless Paper `1.21.4` sandbox (`port 25569`) `SANDBOX_BOOT_DONE=True`, `SANDBOX_EXIT_CODE=0`, `SCHEMA=[1, 2, 3]`, `INTEGRITY=ok`.
- **Local-Only Governance:** `GIT-01=B` (`f150f01` / `m2.2-wp03-complete`) & `BASE-08 B` preserved (`server/plugins/AshenRPG.jar` & `test_runtime_server/plugins/AshenRPG/ashen_realms.db` untouched).

---

## 2. Pending Owner Approvals (`P05..P08`)

| Parameter | Scope (`M3_06` Alignment) | Current Status | Owner Decision Needed |
|---|---|---|---|
| `P05` | `config/items.yml`, `config/runes.yml` | `PENDING_OWNER` | Phê duyệt hoặc điều chỉnh 12 tên/chỉ số vũ khí (đối chiếu asset Drive `1yuLx29y...`), 4 armor, 2 accessories (`STR`-bias / đề xuất thêm nhánh `DEX`/`INT`), `ashen_sentinel_set` (`2/4/6`), 6 runes. |
| `P06` | `config/enhancement.yml` | `PENDING_OWNER` | Phê duyệt `85/70/55/40/25/15` (`48,728g`/item) hoặc `90/80/70/60/45/30` (`30,397g`/item), stone/gold costs, Pity `3..10`, và đề xuất sử dụng `stone_t7` (không mở tier sau `T7`). |
| `P07` | `config/items.yml`, `config/recipes.yml`, `config/enhancement.yml` | `PENDING_OWNER` | Phê duyệt 14 nguyên liệu (7 worlds × 2), 18 công thức T1 `A+B`, Repair, Rune Infusion (`0.75`, Broken Socket), và `5:1` Stone Fusion unlock. |
| `P08` | Milestone 4 Scope | `DEFERRED_M4` | Xác nhận tách bảng drop rate quái theo 7 thế giới sang Milestone 4 (chưa tuyên bố cân bằng kinh tế toàn cục trước khi có dữ liệu drop M4). |

---

## 3. Manual Real-Client Acceptance Gate

- **Trạng thái hiện tại:** `NOT EXECUTED — AWAITING OWNER REAL-CLIENT EVIDENCE`
- Thực hiện `RC-01..RC-23` và `RC-19A` (Vanilla Placeholder) / `RC-19B` (Custom 3D Rendering) trên `.runtime_sandbox/m3_s4_sandbox/` (`localhost:25569`, `AshenTester1`) tại [M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md](file:///c:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md).
