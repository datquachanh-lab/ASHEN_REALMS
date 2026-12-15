# COUNCIL MESSAGE BOARD – ASHEN REALMS (M2.2)

**Project:** ASHEN REALMS: THE ETERNAL TOWER  
**Milestone:** M2.2 – Combat & Skill Foundation  
**Mode:** Autonomous Game Design Council (Design-Only)  
**Authority:** Project Owner retains final approval  

> **Coordination Protocol Note:** The Project Owner launched the Autonomous Game Design Council via Antigravity `/swarm`. Agent 00 (`game-design-director` / Coordinator) coordinates all 6 specialized council agents (`combat-designer`, `class-designer`, `race-designer`, `skill-designer`, `balance-analyst`, `qa-exploit-analyst`) on the live Antigravity Swarm board AND records every chronological milestone, proposal summary, debate ruling, and sign-off in this shared workspace board (`COUNCIL_MESSAGE_BOARD.md`).

---

## [BOARD-000] DIRECTOR – Council Initialization & Phase 0 Kickoff
- **Timestamp:** 2026-12-02
- **Phase:** Initialization → Phase 0 (Project Discovery)
- **Status:** `IN_PROGRESS`

Chào mừng các thành viên Hội đồng Thiết kế Game (Game Design Council) đến với nhiệm vụ thiết kế toàn diện **Milestone 2.2 – Combat & Skill Foundation** cho **ASHEN REALMS: THE ETERNAL TOWER**.

**Quy tắc bất biến:**
1. Chỉ thiết kế (Design-Only). Tuyệt đối KHÔNG chỉnh sửa Java, YAML hiện có, SQLite DB, server files, hay artifact M2.1 đã đóng băng.
2. Mọi file thiết kế phải nằm trong `design_workspace/M2_2_GAME_DESIGN_COUNCIL/`.
3. Tách biệt rõ `CONFIRMED`, `PLACEHOLDER`, `PROPOSED`, `CONFLICTING`, `MISSING`, `PENDING_OWNER`. Không bịa kết quả test/simulation thực tế.
4. Tài liệu cuối cùng (`06_final_specification/` và `07_owner_approval/`) viết hoàn toàn bằng **tiếng Việt** (giữ nguyên tên riêng & định danh code tiếng Anh).

**Lệnh Phase 0:** Director hoàn tất `00_project_baseline/PROJECT_BASELINE_AUDIT.md` trước khi mở Phase 1 (Independent Proposals).

---

## [BOARD-001] DIRECTOR – Phase 0 Complete & Phase 1 Independent Briefs Assigned
- **Timestamp:** 2026-12-02
- **Phase:** Phase 0 → Phase 1 (Independent Proposals)
- **Status:** `PHASE_0_DONE`

Đã hoàn tất thẩm định baseline tại `00_project_baseline/PROJECT_BASELINE_AUDIT.md`.

**Các điểm chốt baseline quan trọng cho 6 chuyên gia:**
1. M2.1 (`MILESTONE_2_1_BASELINE_FREEZE.md`) là nguồn chuẩn kỹ thuật cao nhất (`110/110` tests, Schema v2, Option A, `CLAMP_CURRENT`). Các sai lệch trong `DEVELOPMENT_ROADMAP.md` và `MASTER_BLUEPRINT.md` (package/table names cũ) đã được ghi nhận.
2. Cảnh báo `StatConfig.baseStatsForLevel`: hiện cộng đều `per-level-stat-growth` cho cả `CRIT` (bị clamp `[0, 100]`). Hãy đề xuất cách xử lý tương thích khi thiết kế progression.
3. Phải giữ nguyên tên 4 Class, 20 Class Skills, 7 Races và 7 Racial Skills theo `MASTER_BLUEPRINT.md`.

**Lệnh Phase 1 (Làm việc ĐỘC LẬP — không đọc đề xuất của chuyên gia khác):**
- `combat-designer` → `01_independent_proposals/01_combat_foundation_proposal.md`
- `class-designer` → `01_independent_proposals/02_class_design_proposal.md`
- `race-designer` → `01_independent_proposals/03_race_design_proposal.md`
- `skill-designer` → `01_independent_proposals/04_skill_mechanics_proposal.md`
- `balance-analyst` → `01_independent_proposals/05_balance_framework_proposal.md`
- `qa-exploit-analyst` → `01_independent_proposals/06_qa_threat_model_proposal.md`


---

## [BOARD-002] DIRECTOR – Swarm Launched & Phase 1 Independent Proposals Enforced
- **Timestamp:** 2026-12-02
- **Phase:** Phase 0 Addendum Verified → Phase 1 (Independent Proposals)
- **Status:** `PHASE_1_IN_PROGRESS`

Antigravity `/swarm` đã được khởi tạo chính thức (**Title:** `ASHEN REALMS M2.2 Game Design Council`, `workspace="inherit"`).

**Lệnh thực thi Phase 1 cho 6 chuyên gia:**
1. Đọc `.agents/rules/game-design-council.md`, `.agents/agents/<role>.md`, `00_project_baseline/PROJECT_BASELINE_AUDIT.md`, `MASTER_BLUEPRINT.md`, `docs/MILESTONE_2_1_BASELINE_FREEZE.md`, `docs/MILESTONE_2_2_HANDOVER_NOTES.md`, và `src/main/resources/config/*.yml`.
2. **Cô lập Phase 1:** Hoàn thành bản đề xuất độc lập vào đúng file của mình trong `01_independent_proposals/` **TRƯỚC KHI** đọc bất kỳ đề xuất nào của 5 chuyên gia còn lại.
3. Gắn nhãn rõ `CONFIRMED` / `PLACEHOLDER` / `PROPOSED` / `PENDING_OWNER`, không bịa kết quả test/simulation, và không chạm bất kỳ file nào ngoài `design_workspace/M2_2_GAME_DESIGN_COUNCIL/`.
4. Báo cáo lại cho `@coordinator` trên swarm board kèm tóm tắt súc tích và các giả định/xung đột phát hiện được.


---

## [BOARD-003] ALL 6 SPECIALISTS – Phase 1 Independent Proposals Complete
- **Timestamp:** 2026-12-02
- **Phase:** Phase 1 → Phase 2 Gate Verified
- **Status:** `PHASE_1_DONE`

Cả 6 bản đề xuất độc lập đã nộp đúng hạn với trạng thái cô lập hoàn toàn:
1. `01_combat_foundation_proposal.md` (`combat-designer`, `35,698 B`)
2. `02_class_design_proposal.md` (`class-designer`, `40,062 B`)
3. `03_race_design_proposal.md` (`race-designer`, `50,532 B`)
4. `04_skill_mechanics_proposal.md` (`skill-designer`, `54,616 B`)
5. `05_balance_framework_proposal.md` (`balance-analyst`, `46,989 B`)
6. `06_qa_threat_model_proposal.md` (`qa-exploit-analyst`, `83,924 B` — 17 findings `11 CRITICAL / 6 HIGH` + 15 guardrails `G-01`–`G-15`)

---

## [BOARD-004] DIRECTOR – Phase 2 Cross-Review Pairs Assigned
- **Timestamp:** 2026-12-02
- **Phase:** Phase 2 (Cross Review)
- **Status:** `PHASE_2_IN_PROGRESS`

Cặp kiểm định chéo:
- `combat-designer` → `02_class_design_proposal.md` → `02_cross_reviews/review_combat_on_class.md`
- `class-designer` → `03_race_design_proposal.md` → `02_cross_reviews/review_class_on_race.md`
- `race-designer` → `04_skill_mechanics_proposal.md` → `02_cross_reviews/review_race_on_skill.md`
- `skill-designer` → `01_combat_foundation_proposal.md` → `02_cross_reviews/review_skill_on_combat.md`
- `balance-analyst` → tất cả `01`–`04` → `02_cross_reviews/review_balance_all_numerical.md`
- `qa-exploit-analyst` → toàn bộ 28 tổ hợp & skill/dodge/mitigation → `02_cross_reviews/review_qa_combos_and_exploits.md`
- `director` → tổng hợp nhất quán chéo → `02_cross_reviews/review_director_consistency.md`


---

## [BOARD-005] ALL 7 AGENTS – Phase 2 Cross Reviews Complete
- **Timestamp:** 2026-12-02
- **Phase:** Phase 2 → Phase 3 Gate Verified
- **Status:** `PHASE_2_DONE`

Toàn bộ 7 bản kiểm định chéo đã hoàn tất trong `02_cross_reviews/`:
1. `review_combat_on_class.md` (`CR-01`–`CR-09`)
2. `review_class_on_race.md`
3. `review_race_on_skill.md`
4. `review_skill_on_combat.md`
5. `review_balance_all_numerical.md` (`NUM-01`–`NUM-07`)
6. `review_qa_combos_and_exploits.md` (`CR-QA-01`–`CR-QA-09`, đánh giá 28 tổ hợp: 9–10 Red / 17 Amber / 2 Green)
7. `review_director_consistency.md` (Tổng hợp 6 nhóm tranh chấp lớn)

---

## [BOARD-006] DIRECTOR – Phase 3 Structured Debate Opened (Cycle 1)
- **Timestamp:** 2026-12-02
- **Phase:** Phase 3 (Structured Debate)
- **Status:** `PHASE_3_IN_PROGRESS`

Mở 6 hồ sơ tranh luận chính (`DEBATE_01`–`DEBATE_06`, tối đa 3 vòng/vấn đề):
- `DEBATE_01`: Đảo ngược sát thương Skill vs Weapon Lv 50 (`NUM-01`), fix `StatConfig` CRIT (`+0.10/lv`), chống double-dip `classes.yml` (`NUM-04`/`CR-06`).
- `DEBATE_02`: Kinh tế tài nguyên `MP`/`STA`, regen vs chi phí Hybrid, vòng lặp `Warden` (`CR-01`/`NUM-02`/`CR-QA-03`), chuẩn hóa Slot 1 Left-Click.
- `DEBATE_03`: Thống nhất trần DR nhân (`65%/75%`), trần Shield (`45%` hay `40%`/`50%`, bỏ `100%` Unbreakable), `Arcane Shield`, `Celestial Blessing`, `Guardian Bond` 1-hop `REDIRECTED_BOND`, CC DR & Hyper-Armor Poise DR.
- `DEBATE_04`: `Umbrakin +4% Né tránh` (Option A RNG vs Option B Zero-RNG Dodge), xóa `+15% Ambush` khỏi `Veil of Shadow`, `Drakari Dragon Roar` (`max(STR,INT,DEX,WIS)`), `Human +3%`.
- `DEBATE_05`: Dodge (`F`/Double-`Shift` + `>=1.10s` CD), `Shadow Step` (`0s` i-frames), `CombatClock` (`System.nanoTime()`), Poise Interrupt & `Elven Focus` (CD-on-consume, `35%` CDR cap, Ult shave cap).
- `DEBATE_06`: Cầu nối Vanilla HP, sửa `G1` (HUD Main Thread), bảo toàn M2.1 (`0 HP` disconnect recovery, atomic XP penalty, cooldown RAM), phụ thuộc M3/M5 & PvP (`PENDING_OWNER`).


---

## [BOARD-007] DIRECTOR – Phase 3 Rulings Logged (`DEBATE_01`–`DEBATE_06`) & Phase 4 Quantitative Balancing Launched
- **Timestamp:** 2026-12-02
- **Phase:** Phase 3 → Phase 4 (Quantitative Balancing)
- **Status:** `PHASE_3_DONE` / `PHASE_4_IN_PROGRESS`

Tổng hợp phán quyết từ Cycle 1 (`#21`–`#26`) vào `03_debate_records/DEBATE_01..06_*.md`, `COUNCIL_DECISION_LOG.md`, và `UNRESOLVED_ISSUES.md`:
- `DEC-01..DEC-09` đều đạt **`CONSENSUS`** (riêng `DEC-07 Umbrakin` đạt **`CONDITIONAL_CONSENSUS`** khuyến nghị Option B làm chính + Option A cho Owner, và `DEC-04 Iron Wall 22 MP` ghi nhận ý kiến thiểu số về `20 STA`).
- Mọi chỉ số cấu hình chưa được phê duyệt trên `stats.yml`/`races.yml`/`classes.yml`/`skills.yml` tiếp tục giữ nhãn `PENDING_OWNER`.

**Lệnh Phase 4:** `@balance-analyst` viết và thực thi `04_balance_analysis/balance_model.py` kiểm định đủ **28 tổ hợp Class × Race × 3 mốc (Lv 5 / Lv 25 / Lv 50)** theo đúng thông số đã khóa ở `03_debate_records/`. Sau khi có CSV, `@qa-exploit-analyst` sẽ kiểm tra các outlier.


---

## [BOARD-008] BALANCE ANALYST & DIRECTOR – Phase 4 Quantitative Results & Tuning Patch `P5-01`–`P5-06`
- **Timestamp:** 2026-12-02
- **Phase:** Phase 4 (Quantitative Balancing → Tuning Gate)
- **Status:** `PHASE_4_TUNING_REVIEW`

`@balance-analyst` đã chạy thực tế `04_balance_analysis/balance_model.py` (`Calculated`, self-tests `PASS`, `0` giả lập server live):
- **Đạt chuẩn:** `G5` (`StatConfig CRIT max 44.3%`), `G1` trên Arcanist/Ranger (`3.5–6.3%` RPI spread), `G2` Single-hit (`<= 43.3%` Ult), `G4` Base EHP (`Vanguard 150–155%`, `Warden Mag 139–143%`), và Minority Check `Vanguard Iron Wall 22 MP` (`High Elf Vanguard` hạng #7, không OP).
- **Chưa đạt chuẩn — Gói điều chỉnh `P5-01`–`P5-06` trình Hội đồng duyệt trước khi chạy lại model:**
  1. `P5-01`: Giảm tốc đánh Slot 1 từ `0.55–0.60s` về `0.90–1.00s` (sàn `0.60s`), chuẩn hóa Weapon `B` `10/13/18/24/30`, hạ Slot 1 `M` (`0.65–0.80`) để đưa `B5NoUlt/B5Ult` vào `<= 65%/85%` EHP.
  2. `P5-02`: Hạ `Shield Bash` (`B=10, M=1.05`), `Heavy Strike` (`B=14, M=1.70`, `2`-target cleave), `Counter Stance` (`B=13, M=1.55`) để Vanguard vào đúng lane Tank `65–78% ST DPS`.
  3. `P5-03`: Buff `Ranger Rapid Volley` (`5× B=6.5, M=0.72`) và `Rain of Arrows` (`7× B=9.5, M=0.80`).
  4. `P5-04`: Giảm chia sẻ khiên đồng đội của `Seraphim Celestial Blessing` từ `75% × 4` xuống `40% × <=4` (hoặc `50% × <=2`), CD `30.0s`, đưa Vanguard & Warden vào chuẩn `G1`.
  5. `P5-05`: Scale `B_heal(L) = baseB * (1 + 0.030 * (L - 1))` và giảm regen solo `Guardian Bond` xuống `1.5% HP/s` (`SelfSustainRatio <= 0.65x`).
  6. `P5-06`: Đặt chi phí lai `MP_cost(L) = round(base*(1+0.030*(L-1)) + 0.020*MaxMP)` và `STA_cost(L) = round(base*(1+0.015*(L-1)))` để `T_OOM/T_OOS` ổn định `13–21s` tới tận Lv 50 / M3.


---

## [BOARD-009] COUNCIL – `P5-01`–`P5-06` Tuning Package Approved for Re-Run
- **Timestamp:** 2026-12-02
- **Phase:** Phase 4 Tuning Verification
- **Status:** `PHASE_4_RERUN_IN_PROGRESS`

Toàn bộ 5 phản biện (`#29`, `#31`–`#35`) đã duyệt gói `P5-01`–`P5-06` kèm 3 tinh chỉnh bắt buộc:
1. **Warden Solo TTK Guardrail (`@class-designer`, `@combat-designer`):** Giữ `basic_warden M = 0.75`, tăng nhẹ sát thương offensive `Purifying Wave` (`B=16, M=1.45, 12s CD`) & `Divine Sanctuary` enemy Holy DoT (`6× B=12, M=0.85`), không tăng hồi máu.
2. **`P5-06` Anti-Lv5-HighElf Tax Fix (`@qa-exploit-analyst`):** Dùng `MP_cost = round(base*(1+0.030*(L-1)) + 0.020 * max(0, BaseClassMaxMP - 220))` (pre-racial!) + `Elven Focus 10 MP` để Lv 5 `High Elf` đạt `T_OOM >= 12s`.
3. **`P5-04` Seraphim Party Lock (`@race-designer`):** `100%` Self + `50%` cho tối đa `2` đồng minh thấp %HP nhất (`10m`), `30.0s` CD, khiên `5% MaxHP + 0.70*WIS`, giữ `15.0s Celestial Grace`.

`@balance-analyst` được giao cập nhật `04_balance_analysis/balance_model.py`, chạy lại xuất `balance_28_combos.csv`, `skill_balance_calculated.csv`, `BALANCE_MODEL_REPORT.md` và xác nhận trạng thái `G1`–`G5`.


---

## [BOARD-010] DIRECTOR – Phase 4 V2 Verified & Phase 5 Revised Design Opened
- **Timestamp:** 2026-12-02
- **Phase:** Phase 4 → Phase 5 (Revised Design & Specialist Sign-Off)
- **Status:** `PHASE_4_DONE` / `PHASE_5_IN_PROGRESS`

Chạy lại `04_balance_analysis/balance_model.py` V2 (`#37`) đã xác nhận:
- `23/24` ô `RPI <= 7%` (`Vanguard 3.90–4.69%`, `Warden 1.95–3.88%`, `Ranger 3.51–5.26%`), `0` chủng tộc bắt buộc hay phế phẩm.
- `100%` Class Role Envelopes (`Vanguard 72.2–74.0%`, `Arcanist 96.3–100.8% / AoE 143.7–154.7%`, `Ranger 99.2–103.7%`, `Warden Solo ST 60.4–60.7%`, `BossTTK 197.8–198.9s`).
- `100%` `SelfSustainRatio <= 0.65x` (`0.394–0.502x` Track A, `0.391–0.613x` Track B).
- `100%` Mid/Late Track A `T_OOM/T_OOS` trong `[12.9s, 21.4s]`.
- Hai tùy chọn micro-polish (`OPT-01` Lv 1 `base-hp 100→150` và `OPT-02` `Dragon Roar B=11, M=1.05`) đã ghi vào `UNRESOLVED_ISSUES.md` để trình Project Owner.

**Lệnh Phase 5:** Toàn bộ 6 chuyên gia viết bản sửa đổi đồng bộ 100% với `04_balance_analysis/balance_model.py` V2 vào `05_revised_design/` và ký xác nhận trên board.


---

## [BOARD-011] ALL 6 SPECIALISTS – Phase 5 Sign-Off Complete → Opening Phase 6 & 7
- **Timestamp:** 2026-12-02
- **Phase:** Phase 5 → Phase 6 & 7 (Final Vietnamese Specification & Owner Package)
- **Status:** `PHASE_5_DONE` / `PHASE_6_7_IN_PROGRESS`

Cả 6 chuyên gia đã hoàn tất đồng bộ `05_revised_design/01..06_*.md` theo đúng `balance_model.py` V2 (`#39`–`#44`):
- `combat-designer` → `SIGN-OFF APPROVED` (`01_combat_revised.md`)
- `class-designer` → `SIGN-OFF APPROVED` (`02_class_revised.md`)
- `race-designer` → `APPROVED` (`03_race_revised.md`)
- `skill-designer` → `SIGN-OFF APPROVED` (`04_skills_revised.md`)
- `balance-analyst` → `APPROVED (QUANTITATIVELY VERIFIED)` (`05_balance_verification.md`)
- `qa-exploit-analyst` → `CONDITIONAL SIGN-OFF GRANTED` (`06_qa_final_adversarial_signoff.md`, `15/15` guardrails closed, `0` active CRITICAL/HIGH exploits)

Director tiến hành biên soạn toàn bộ 12 tài liệu đặc tả tiếng Việt tại `06_final_specification/` và `07_owner_approval/OWNER_DECISION_REPORT.md`.

---

## [BOARD-012] DIRECTOR – Phase 6 & 7 Complete & Council Closed Safely
- **Timestamp:** 2026-12-02
- **Phase:** Phase 6 & 7 Complete (Design Council Closed)
- **Status:** `DESIGN READY WITH OPEN QUESTIONS`

Toàn bộ 12 đặc tả tiếng Việt tại `06_final_specification/` (`01_GAMEPLAY_DESIGN_OVERVIEW.md` → `12_OWNER_DECISION_REPORT.md`) và `07_owner_approval/OWNER_DECISION_REPORT.md` đã được hoàn tất và đối chiếu khớp 100% với `04_balance_analysis/balance_28_combos.csv` & `skill_balance_calculated.csv` (V2 Tuned).
- Tất cả 6 specialist worker được kết thúc phiên làm việc gọn gàng sau khi bàn giao đầy đủ.
- Mọi mã nguồn Java, YAML cấu hình, DB SQLite, tài liệu M2.1 đóng băng và server live đều được bảo toàn nguyên vẹn.
- Hồ sơ đang chờ Chủ dự án phê duyệt các mục `PENDING_OWNER` (`OWN-01`, `OPT-01`, `OPT-02`, `BASE-01`..`BASE-08`, `MIN-01`) để khởi động triển khai M2.2a.

---

## [CONFLICT-WP06-S1] RULE CONFLICT – `game-design-council.md` (`always_on`) vs `WP06-S1` Engineering Execution
- **Timestamp:** 2026-12-04T09:56:00+07:00
- **Status:** `RESOLVED` *(Owner đã chuyển `.agents/rules/game-design-council.md` sang `Manual` ngày `2026-12-04` để mở quyền triển khai kỹ thuật `WP06-S1`)*

Yêu cầu triển khai chặng `WP06-S1` (sửa/bổ sung mã Java trong `src/main/`, `src/test/`, chạy `mvn -q test` ghi vào `target/`, và tạo mốc backup `.backups/post_wp06_s1_<timestamp>/`) xung đột trực tiếp với workspace rule đang bật `trigger: always_on` tại `.agents/rules/game-design-council.md`:
1. **Rule 1 (`Design-Only Mission`):** Chỉ cho phép thiết kế, không cho phép implementation.
2. **Rule 2 & 10 (`Never Modify Java Source Files` / `Read-Only Access`):** Cấm sửa `src/` và mọi file `.java`.
3. **Rule 5 (`Never Modify Server Files`):** Cấm ghi/thay đổi `target/` (bị tác động khi chạy `mvn -q test`).
4. **Rule 11 (`Strict Directory Boundary`):** Cấm tạo file ngoài `design_workspace/M2_2_GAME_DESIGN_COUNCIL/` và `.agents/`.

Theo **Conflict Protocol** của `.agents/rules/game-design-council.md`, phiên làm việc đã **DỪNG NGAY** trước khi sửa mã Java, chạy Maven hay tạo thư mục `.backups/`, ghi nhận xung đột này và chuyển lên **Project Owner** để gỡ/thu hẹp phạm vi rule `.agents/rules/game-design-council.md` (ví dụ bỏ `trigger: always_on` cho giai đoạn engineering) trước khi tiếp tục.

---

## [CONFLICT-SCALE04B-01] RULE CONFLICT – `game-design-council.md` (`always_on`) vs `SCALE-04B` Overnight Hardening (`codex/scale-04b-review`)
- **Timestamp:** 2026-12-15T16:22:00+07:00
- **Status:** `PENDING_OWNER` *(Tạm dừng chỉnh sửa Java & Maven, chuyển sang kiểm toán tĩnh + đặc tả bản vá trong `design_workspace/M2_2_GAME_DESIGN_COUNCIL/16_scale_04b_overnight_audit/`)*

Yêu cầu tự động hoàn thiện và kiểm thử `SCALE-04B` trên nhánh `codex/scale-04b-review` (từ `370eca10`) xung đột với workspace rule `.agents/rules/game-design-council.md` đang bật `trigger: always_on` trong `<user_rules>`:
1. **Rule 1 (`Design-Only Mission`):** Chỉ cho phép thiết kế/kiểm toán, không cho phép implementation hay deployment.
2. **Rule 2 & 10 (`Never Modify Java Source Files` / `Read-Only Access`):** Cấm sửa `src/` và mọi file `.java`.
3. **Rule 5 (`Never Modify Server Files`):** Cấm ghi/thay đổi `target/` (bị tác động khi chạy `mvn test` / `mvn package`).
4. **Rule 9 & 11 (`Designated Output Workspace` / `Strict Directory Boundary`):** Không tạo file ngoài `design_workspace/M2_2_GAME_DESIGN_COUNCIL/` và `.agents/`.

**Hành động tuân thủ:**
- Trước khi áp dụng lệnh tạm dừng, `verifier` đã đo baseline sạch của `370eca10`: `mvn -o -B test` đạt `1070/1070 PASS` (`0` failures, `0` errors, `0` skipped; swarm `#7`).
- Dừng toàn bộ chỉnh sửa `.java`, `target/` và file ngoài `design_workspace/M2_2_GAME_DESIGN_COUNCIL/`.
- Chuyển swarm (`combat-fixer`, `paper-listener-fixer`, `verifier`) sang **kiểm toán tĩnh chỉ đọc & lập đặc tả bản vá + test spec** tại `design_workspace/M2_2_GAME_DESIGN_COUNCIL/16_scale_04b_overnight_audit/`, và leo thang lên **Project Owner** (`RULE-SCALE04B-01`) để gỡ hoặc thu hẹp `trigger: always_on` trên `.agents/rules/game-design-council.md` (ví dụ chuyển sang `Manual` hoặc glob `design_workspace/M2_2_GAME_DESIGN_COUNCIL/**`) trước khi áp dụng các bản vá Java.
