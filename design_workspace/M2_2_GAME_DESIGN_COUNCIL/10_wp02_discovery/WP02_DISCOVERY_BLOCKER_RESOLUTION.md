# WP-02 DISCOVERY BLOCKER RESOLUTION REPORT (`WP02_DISCOVERY_BLOCKER_RESOLUTION.md`)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** 2.2 – Combat & Skill Foundation (Pre-Implementation Planning)  
**Target Work Package:** WP-02 – Pre-M2.2 Thread-Safety, Cache & Listener Hardening *(Confirmed by Owner via `/grill-me` on `2026-12-02`)*  
**Mode:** `DISCOVERY & PLANNING ONLY — NO IMPLEMENTATION — NO BUILD — NO DEPLOY`  
**Status:** **`UNBLOCKED FOR WP-02 PLANNING (ARCH-01..03, 05..08 remain external/non-blocking for WP-02 per Owner confirmation)`**  
**Date:** 2026-12-02  

---

## 1. Executive Summary *(Updated Post-`/grill-me`)*

- **Baseline Discovery (`2026-12-02 17:42`):** Quét 100% repository và lịch sử hội thoại cho thấy `Work Package Register` và `ARCH-01..03, 05..08` chưa được lưu trong workspace.
- **Resolution via Owner `/grill-me` (`2026-12-02 18:04`):** Project Owner đã trực tiếp chốt **Official Work Package Register (`WP-01` – `WP-06`)**, phạm vi chính thức của **`WP-02`** (`STAT-01..03`, `ADM-01..02`, `CM-01..03`/`C3`, `SYNC-01`), giải pháp Copy-on-Write (`CM-01`) & Option A (`STAT-02`), giữ nguyên `WP01-OPEN-04/05` ở trạng thái `OPEN`, và cho phép soạn thảo bộ 7 tài liệu quy hoạch **`WP02_01` → `WP02_07`** tại `11_wp02_pre_m22_hardening/`.
- **`ARCH-01..03, ARCH-05..08`:** Vẫn giữ nguyên ghi nhận `NOT FOUND IN REPOSITORY` (không tự suy diễn), và theo xác nhận của Owner, không chặn bước lập kế hoạch `WP-02`.

---

## 2. Evidence Sources Inspected (`VERIFIED` Read-Only)

| Nguồn kiểm chứng | Phạm vi quét | Kết quả truy xuất | Trạng thái |
|---|---|---|---|
| **Root & Core Docs** | [MASTER_BLUEPRINT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/MASTER_BLUEPRINT.md), [README.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/README.md), [pom.xml](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/pom.xml), `docs/*.md` (`23` files, gồm [DEVELOPMENT_ROADMAP.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/DEVELOPMENT_ROADMAP.md), [MILESTONE_2_1_BASELINE_FREEZE.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md), [MILESTONE_2_2_HANDOVER_NOTES.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_2_HANDOVER_NOTES.md)) | Có lộ trình cấp Milestone (`M1`, `M2.1`, `M2.2+`, `M3–M6`) và baseline đóng băng M2.1; **`0` đề cập `WP-01`, `WP-02` hoặc `ARCH-01..08`**. | `VERIFIED` |
| **M2.2 Game Design Council (`00..07`)** | `48` files trong `design_workspace/M2_2_GAME_DESIGN_COUNCIL/00_project_baseline` → `07_owner_approval` (gồm [11_TECHNICAL_FEASIBILITY_REPORT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/11_TECHNICAL_FEASIBILITY_REPORT.md), [12_OWNER_DECISION_REPORT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/12_OWNER_DECISION_REPORT.md), [OWNER_DECISION_REPORT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/07_owner_approval/OWNER_DECISION_REPORT.md), [UNRESOLVED_ISSUES.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/UNRESOLVED_ISSUES.md)) | Đề xuất chia M2.2 theo `M2.2a -> M2.2b -> M2.2c` và liệt kê `12` câu hỏi Gameplay/Ops (`BASE-01..08`, `OWN-01..02`, `OPT-01..02`, `MIN-01`) ở trạng thái `PENDING_OWNER`; **`0` đề cập `WP-01/WP-02` hoặc `ARCH-01..08`**. | `VERIFIED` |
| **Source Audit Phase 1 (`08_source_audit_phase_1`)** | `8` báo cáo kiểm toán mã nguồn tĩnh: [SOURCE_AUDIT_PHASE_1_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/SOURCE_AUDIT_PHASE_1_SUMMARY.md), [CHARACTER_MANAGER_CACHE_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/CHARACTER_MANAGER_CACHE_AUDIT.md), [EXECUTE_SYNC_CALLSITE_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/EXECUTE_SYNC_CALLSITE_AUDIT.md), [STAT_MANAGER_LISTENER_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/STAT_MANAGER_LISTENER_AUDIT.md), [ASHEN_COMMAND_THREAD_SAFETY_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/ASHEN_COMMAND_THREAD_SAFETY_AUDIT.md), [CHARACTER_CACHE_SERIALIZATION_SUPPLEMENT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/CHARACTER_CACHE_SERIALIZATION_SUPPLEMENT.md), [DATABASE_TIMEOUT_SEMANTICS_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/DATABASE_TIMEOUT_SEMANTICS_AUDIT.md), [STAT_MANAGER_THREAD_CONTRACT_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/STAT_MANAGER_THREAD_CONTRACT_AUDIT.md) | Ghi nhận các finding tĩnh (`CM-01..05`, `STAT-01..03`, `ADM-01..02`, `SYNC-01..02`, `C1..C7`, `D1..D3`) và đề xuất kỹ thuật Pre-M2.2 Hardening; **chưa gán mã `ARCH-01..08` hay `WP-01/WP-02`**. | `VERIFIED` |
| **WP-01 Design Baseline (`09_wp01_database_shutdown`)** | 4 tài liệu Revision 12: [WP01_DATABASE_SHUTDOWN_SPECIFICATION.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_SPECIFICATION.md), [WP01_DATABASE_SHUTDOWN_AUDIT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_AUDIT.md), [WP01_DATABASE_SHUTDOWN_TEST_PLAN.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_TEST_PLAN.md), [WP01_OWNER_REVIEW_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md) | Ghi nhận `ARCH-04 Option B`, `6/6` Owner Decisions của WP-01 (`WP01-Q1..Q3`, `WP01-OPEN-01..03`), và `2` Open Owner Questions (`WP01-OPEN-04`, `WP01-OPEN-05`). Không chứa định nghĩa `WP-02`. | `VERIFIED` |
| **Conversation History & All Brain Logs** | `transcript_full.jsonl` (`STEP 0` → `STEP 2480` của hội thoại `8082e17d-6028-4fd8-9cbb-30475ad1fd88`) + toàn bộ hội thoại khác trong `<appDataDir>/brain/*` + thư mục `workspace/` (trống `[]`) | Giữa `STEP 1967` (Source Audit Phase 1 Supplement) và `STEP 1985` (giao `WP-01`), bảng `ARCH-01..08` và `Work Package Register` được lập bên ngoài phiên làm việc này. `0` kết quả ở mọi hội thoại khác. | `VERIFIED` |

---

## 3. Official WP-02 Scope Reconstruction

- **Kết luận truy xuất:** **`NO OFFICIAL EVIDENCE FOUND — STATUS: BLOCKED`**.
- **Bằng chứng trực tiếp:**
  - Trong toàn bộ lịch sử hội thoại, `WP-02` chỉ xuất hiện ở dạng mệnh đề giới hạn phạm vi (ví dụ: `STEP 1985` dòng `384`: *"Do not begin WP-02 automatically"*; `STEP 2045`: *"WP-02 has not started"*), và trong `STEP 2457` (*"Bắt đầu bằng việc xác định WP-02 thực sự là gì. Không tự đặt tên hoặc giả định phạm vi WP-02"*).
  - Trong `WP01_DATABASE_SHUTDOWN_SPECIFICATION.md:18`, quyết định `WP01-OPEN-03` chỉ ghi nhận: *"Defer `CharacterRepository.updateBatch` to a separate future work package"* mà **không** gán nó vào `WP-02`.
- **Các ứng viên kỹ thuật chưa được gán mã Work Package trong kho tài liệu *(CHỈ LIỆT KÊ ĐỂ ĐỐI CHIẾU — TUYỆT ĐỐI KHÔNG SUY DIỄN LÀ WP-02)*:**
  1. Nhóm **Pre-M2.2 Thread-Safety & Cache Hardening** từ [SOURCE_AUDIT_PHASE_1_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/SOURCE_AUDIT_PHASE_1_SUMMARY.md#L66-L70) (`StatManager` listener isolation/thread contract `STAT-01..03` / `G1`; `AshenCommand.handleAdminInfo` `calculateSnapshotOnly` `ADM-01..02`; `CharacterManager` `setTutorialCompleted` copy-on-write `CM-01` & `SESSION_INVALIDATED` `CM-03` & `C3`; `DatabaseManager.executeSync` visibility `SYNC-01`).
  2. Nhóm **M2.2a – Combat Foundation** từ [11_TECHNICAL_FEASIBILITY_REPORT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/06_final_specification/11_TECHNICAL_FEASIBILITY_REPORT.md#L36) (`StatConfig` CRIT split, `DamageCalculator`, `CombatClock`, `DodgeListener`, `PoiseManager`, `CharacterManager` XP API, `DeathPenaltyListener`).
  3. Nhóm **`CharacterRepository.updateBatch`** được hoãn theo `WP01-OPEN-03`.

---

## 4. `ARCH-01` .. `ARCH-08` & Owner Decision Classification Matrix

### 4.1. Khôi phục `ARCH-01` đến `ARCH-08`

Tại `STEP 1985` (`2026-12-02T08:37:19+07:00`), prompt giao việc `WP-01` ghi nhận:
> *"The Owner has officially approved all eight architecture decisions (ARCH-01 through ARCH-08). ARCH-04 – Database Shutdown Policy: Owner Decision: Option B – Harden Shutdown Policy."*

Kết quả đối chiếu từng mã `ARCH`:

| Mã Quyết định | Chủ đề Kiến trúc | Nội dung Quyết định của Owner | Phân loại Bằng chứng | Nguồn truy vết |
|---|---|---|---|---|
| **`ARCH-01`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** *(Owner đã duyệt ở phiên ngoài theo `STEP 1985`, nhưng nội dung chưa được cung cấp vào workspace)* | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` (chỉ nhắc dải `ARCH-01 through ARCH-08`) |
| **`ARCH-02`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |
| **`ARCH-03`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |
| **`ARCH-04`** | **Database Shutdown Policy** | **`Option B – Harden Shutdown Policy`** *(Triển khai thiết kế trong `WP-01`: ngân sách shutdown danh nghĩa, chặn overlap với worker sống, định nghĩa bảo đảm lưu trữ & recovery, đánh giá giới hạn timeout JDBC/SQLite/IO, không tuyên bố cận trên cứng khi chưa chứng minh)* | **`CONFIRMED OWNER DECISION (`VERIFIED`)`** | `STEP 1985` (`L45–56`); [WP01_DATABASE_SHUTDOWN_SPECIFICATION.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_SPECIFICATION.md#L5) |
| **`ARCH-05`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |
| **`ARCH-06`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |
| **`ARCH-07`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |
| **`ARCH-08`** | *Chưa rõ tên chính thức* | **Chưa tìm thấy bằng chứng** | **`DECISION NOT FOUND IN EVIDENCE`** | `STEP 1985` |

### 4.2. Bảng Phân loại Đầy đủ 4 Nhóm Quyết định & Đề xuất Hiện có trong Dự án

| Phân nhóm chuẩn (Instruction 2) | Mã / Hạng mục | Nội dung & Nguồn bằng chứng | Trạng thái |
|---|---|---|---|
| **1. Confirmed Owner Decisions** *(Đã xác nhận)* | **M2.1 Baseline Freeze** | Đóng băng M2.1 (`Java 21`, `Paper 1.21.4`, `SQLite Schema v2`, `Option A` async dirty resource flush `30s`, `CLAMP_CURRENT`, Candidate JAR `A824B8CD...34DB3E`) — [MILESTONE_2_1_BASELINE_FREEZE.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md#L10-L89) | `VERIFIED` |
| **1. Confirmed Owner Decisions** *(Đã xác nhận)* | **`ARCH-04`** | `Option B – Harden Shutdown Policy` (`WP-01`) — `STEP 1985` | `VERIFIED` |
| **1. Confirmed Owner Decisions** *(Đã xác nhận)* | **`WP01-Q1`, `WP01-Q2`, `WP01-Q3`** | `Q1 = Option 1` (Durable `CharacterData` Recovery File, giữ nguyên Schema v2); `Q2 = Option A` (`~11–12s` nominal budget, không phải cận trên cứng); `Q3 = Option B` (Điều tra & test cô lập `Statement.setQueryTimeout()` ở `WP01-S1` trước) — `STEP 2007`, `STEP 2045`, [WP01_OWNER_REVIEW_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md#L15-L17) | `VERIFIED` |
| **1. Confirmed Owner Decisions** *(Đã xác nhận)* | **`WP01-OPEN-01`, `WP01-OPEN-02`, `WP01-OPEN-03`** | `OPEN-01 = Candidate A` (Append-only framed Recovery Log `v2`); `OPEN-02 = MINIMAL FAIL-CLOSED` (Không làm cross-manager snapshot barrier); `OPEN-03 = DEFER` (Hoãn `CharacterRepository.updateBatch`) — `STEP 2047`, [WP01_OWNER_REVIEW_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md#L18-L20) | `VERIFIED` |
| **1. Confirmed Owner Decisions** *(Đã xác nhận)* | **WP-01 Rev 12 Design Baseline** | Chấp thuận Revision 12 làm Design Baseline; không mở Revision 13; cho phép chuyển sang lập kế hoạch `WP-02`; chưa cấp Implementation Authorization — `STEP 2457` (Mục 2) | `VERIFIED` |
| **2. Technical Recommendations** *(Khuyến nghị kỹ thuật – chưa có phê duyệt Owner trong workspace)* | **Source Audit Phase 1 Hardening (`STAT-01..03`, `ADM-01..02`, `CM-01..03`, `C3`, `SYNC-01`)** | Cô lập `try/catch` + `unregisterListener` + hợp đồng luồng `StatChangeListener`; thêm `StatManager.calculateSnapshotOnly()`; copy-on-write cho `setTutorialCompleted()`; invalidate `StatManager` ở `SESSION_INVALIDATED`; thu hẹp `DatabaseManager.executeSync()` — [SOURCE_AUDIT_PHASE_1_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/SOURCE_AUDIT_PHASE_1_SUMMARY.md#L66-L70) | `PROPOSED` |
| **2. Technical Recommendations** *(Khuyến nghị kỹ thuật – chưa có phê duyệt Owner trong workspace)* | **M2.2 Gameplay & Rollout Proposal (`M2.2a/b/c`)** | Bộ đặc tả 12 tài liệu Hội đồng Thiết kế Game M2.2 (`DamageCalculator`, Dodge `0.40s`, 27 Skills, `balance_model.py` V2) & lộ trình `M2.2a -> M2.2b -> M2.2c` — `06_final_specification/01..12` | `PROPOSED` |
| **3. Open Questions** *(Câu hỏi mở đang chờ Owner hoặc chưa đồng bộ lựa chọn vào workspace)* | **`WP01-OPEN-04` & `WP01-OPEN-05`** | `OPEN-04`: giữ `60B` `ARCS`/`ARLS` state frame (CRC32 gián tiếp khi mất `MAIN` ở `gen >= 2`) hay mở rộng `76B` thêm `source_origin_operation_id`; `OPEN-05`: giữ nguyên `sequence_no` qua compaction (Option A) vs đánh số lại (Option B) vs theo generation (Option C) — [WP01_OWNER_REVIEW_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md#L24-L29) | `OPEN` *(xem Mục 6.2)* |
| **3. Open Questions** *(Câu hỏi mở trong workspace)* | **M2.2 Sign-Off Checklist (`BASE-01..08`, `OWN-01..02`, `OPT-01..02`, `MIN-01`) & Audit Questions (`D1`, `D3`)** | Cấu hình `stats.yml`/`classes.yml`/`races.yml`, `Umbrakin` Option B vs A, `base-resources.hp` `150` vs `100`, `pvp-enabled`, XP curve `100*L^1.65`, M3/M5 hooks, `WAL + synchronous=NORMAL` vs `FULL` — [OWNER_DECISION_REPORT.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/07_owner_approval/OWNER_DECISION_REPORT.md#L64-L74), [SOURCE_AUDIT_PHASE_1_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/08_source_audit_phase_1/SOURCE_AUDIT_PHASE_1_SUMMARY.md#L64-L71) *(Lưu ý: Một phần các câu hỏi kiến trúc này có thể đã được Owner giải quyết bên ngoài dưới mã `ARCH-01..03, ARCH-05..08`, nhưng không được phép tự ánh xạ khi chưa có văn bản gốc)* | `PENDING_OWNER` |
| **4. Decisions With No Evidence Found** *(Quyết định thiếu bằng chứng)* | **`Work Package Register` (`WP-02..WP-0N`) & `ARCH-01..03, ARCH-05..08`** | Tên, phạm vi, thứ tự phụ thuộc của `WP-02+` và nội dung cụ thể của 7 quyết định kiến trúc `ARCH-01, ARCH-02, ARCH-03, ARCH-05, ARCH-06, ARCH-07, ARCH-08`. | **`MISSING`** |

---

## 5. Missing Evidence Inventory

1. **`MISSING-01` (`P0` Blocker):** **Official `Work Package Register` / Đặc tả nhiệm vụ `WP-02`** (tên chính thức của `WP-02`, mục tiêu kỹ thuật, danh sách class/module thuộc phạm vi `WP-02`, các hạng mục `Out of Scope` thuộc `WP-03+`, và quan hệ phụ thuộc với `WP-01`).
2. **`MISSING-02` (`P0` Blocker):** **Bảng `Owner Architecture Decision Register` đầy đủ cho `ARCH-01`, `ARCH-02`, `ARCH-03`, `ARCH-05`, `ARCH-06`, `ARCH-07`, `ARCH-08`** (tên từng quyết định, phương án Owner đã chọn, và các ràng buộc đi kèm).
3. **`MISSING-03` (`P1` Conditional):** Lựa chọn cụ thể của Owner (nếu đã chốt ở sổ ngoài) đối với **`WP01-OPEN-04`**, **`WP01-OPEN-05`**, và — chỉ trong trường hợp `WP-02` chạm tới Gameplay/Stats/XP/Combat — bảng lựa chọn cho **`BASE-01..08`, `OWN-01..02`, `OPT-01..02`**.

---

## 6. Contradictions & Cross-Document Discrepancies

1. **Mâu thuẫn đồng bộ giữa Phiên duyệt ngoài và Kho tài liệu Workspace (`ARCH-01..08`):**
   - `STEP 1985` khẳng định Owner đã phê duyệt chính thức toàn bộ `ARCH-01` đến `ARCH-08`, nhưng trong workspace hiện tại các câu hỏi kiến trúc gốc ở `08_source_audit_phase_1/` (`CM-01`, `STAT-01..03`, `ADM-01`, `SYNC-01`, `D1`, `D3`) vẫn đang mang nhãn `PROPOSED` / `PENDING` vì văn bản `ARCH-01..08` chưa được đưa vào repository.
2. **Điểm cần làm rõ cách diễn đạt về `WP01-OPEN-04` & `WP01-OPEN-05`:**
   - Lệnh bàn giao `STEP 2457` (Mục 2) nêu: *"WP01-OPEN-04 và WP01-OPEN-05 giữ nguyên trạng thái theo quyết định Owner đã ghi nhận."* Trong khi đó tại [WP01_OWNER_REVIEW_SUMMARY.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/design_workspace/M2_2_GAME_DESIGN_COUNCIL/09_wp01_database_shutdown/WP01_OWNER_REVIEW_SUMMARY.md#L24-L29), hai mục này được ghi nhận ở trạng thái `OPEN` (chưa chọn Option). Nếu Owner đã ghi nhận lựa chọn Option cụ thể ở sổ quyết định bên ngoài thì cần đồng bộ vào hồ sơ; nếu ý của Owner là giữ nguyên trạng thái `OPEN` chưa đóng ở bước này thì không có mâu thuẫn nội tại.
3. **Độ lệch thời điểm giữa [DEVELOPMENT_ROADMAP.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/DEVELOPMENT_ROADMAP.md#L35-L40) và [MILESTONE_2_1_BASELINE_FREEZE.md](file:///C:/Users/Admin/Desktop/ASHEN_REALMS/docs/MILESTONE_2_1_BASELINE_FREEZE.md#L20-L21):**
   - `DEVELOPMENT_ROADMAP.md` (cập nhật `2026-12-01 21:47`) vẫn ghi M2.1 ở `schema v1` và `38/38 unit tests PASS`, trong khi `MILESTONE_2_1_BASELINE_FREEZE.md` (`2026-12-02 02:57`) là tài liệu chuẩn xác hơn (`SQLite Schema v2`, `110/110 PASS`, đã qua kiểm thử runtime Paper `1.21.4`). Do `docs/` thuộc vùng đóng băng chỉ đọc, sự khác biệt này được ghi nhận tại đây để luôn lấy `MILESTONE_2_1_BASELINE_FREEZE.md` làm chuẩn gốc.
4. **Độ lệch giữa Design Baseline (`WP-01 Rev 12`) và Code Baseline (`src/` M2.1):**
   - `WP-01 Rev 12` đã là Design Baseline được duyệt, nhưng mã nguồn trong `src/main/java` vẫn là bản đóng băng M2.1 (`DatabaseManager`, `ShutdownResult`, `CharacterManager` chưa có thay đổi của WP-01). Khi thiết kế `WP-02`, mọi điểm tích hợp với tầng DB/Shutdown phải tách bạch rõ phụ thuộc ở mức *Design Contract* (WP-01 Rev 12) và trạng thái *Current Code* (M2.1).

---

## 7. Remaining Blockers (`STOP GATE ACTIVE`)

| Blocker ID | Mức độ | Mô tả Blocker | Hệ quả nếu tự ý bỏ qua | Trạng thái |
|---|---|---|---|---|
| **`BLK-WP02-01`** | **`P0`** | Thiếu định nghĩa chính thức của **`WP-02`** và **`Work Package Register`** (`WP-01..WP-0N`). | Thiết kế sai hoàn toàn Work Package, chồng lấn hoặc bỏ sót ranh giới với `WP-01` / `WP-03+`. | **`BLOCKED`** |
| **`BLK-WP02-02`** | **`P0`** | Thiếu nội dung **`ARCH-01, ARCH-02, ARCH-03, ARCH-05, ARCH-06, ARCH-07, ARCH-08`** đã được Owner phê duyệt. | Vi phạm **Rule 2 – Preserve Owner Decisions** (nguy cơ đề xuất lại hoặc làm trái quyết định kiến trúc mà Owner đã khóa). | **`BLOCKED`** |
| **`BLK-WP02-03`** | **`P1`** | Cần xác nhận rõ `WP01-OPEN-04` & `WP01-OPEN-05` đang giữ nguyên trạng thái `OPEN` hay đã có Option được chọn ở sổ ngoài (và các mục `BASE-*`/`OWN-*` nếu `WP-02` liên quan Gameplay/XP). | Ảnh hưởng đến phần Dependency Verification giữa `WP-01` và `WP-02` (nếu `WP-02` chạm tới `CharacterManager` / recovery). | **`CLARIFICATION NEEDED`** |

---

## 8. Recommended Next Action (Yêu cầu Cụ thể Gửi Project Owner)

Để mở khóa ngay lập tức giai đoạn thiết kế bộ 7 tài liệu `WP02_01` → `WP02_07`, kính đề nghị Project Owner dán trực tiếp vào phản hồi tiếp theo:

1. **Bảng `Work Package Register` (hoặc đề bài/phạm vi chính thức của `WP-02`)**: nêu rõ tên gọi của `WP-02`, mục tiêu, các module/finding thuộc phạm vi `WP-02`, và danh mục tên các `WP` kế tiếp để khóa chặt mục *Out of Scope* & *Dependencies*.
2. **Toàn văn 8 quyết định kiến trúc `ARCH-01` → `ARCH-08`** đã được Owner phê duyệt (đặc biệt là 7 quyết định còn thiếu: `ARCH-01, ARCH-02, ARCH-03, ARCH-05, ARCH-06, ARCH-07, ARCH-08`).
3. **Xác nhận ngắn gọn (1 dòng)** cho `WP01-OPEN-04` & `WP01-OPEN-05`: giữ nguyên trạng thái `OPEN` như trong `WP01_OWNER_REVIEW_SUMMARY.md` Rev 12, hay ghi nhận theo Option cụ thể nào của Owner (kèm bảng quyết định `BASE-01..08` / `OWN-01..02` nếu `WP-02` có phạm vi Gameplay/Combat/XP).

---

## 9. Compliance Attestation

- **Existing Documents Modified:** `NONE` (`0` files edited).
- **Source Code / YAML / SQLite / `pom.xml` / JAR Modified:** `NONE`.
- **Build / Test Execution / Deployment:** `NOT EXECUTED`.
- **WP-02 Design & Implementation Plan:** `NOT STARTED` (`STOP CONDITION` enforced).
- **Implementation Authorization:** `NOT GRANTED`.
