# ASHEN REALMS · Báo cáo tiến độ & leo thang qua đêm (15/12/2026)

**Trạng thái:** `BLOCKED ON RULE / RELEASE HOLD` · Nhánh `codex/scale-04b-review` (nền `370eca10`)  
**Phạm vi thực hiện:** Kiểm toán tĩnh chỉ đọc (`Static Analysis`) + Đặc tả bản vá & JUnit test (`Pending Owner Unblock`), ghi hoàn toàn trong `design_workspace/M2_2_GAME_DESIGN_COUNCIL/`.

---

## 1. Vì sao tạm dừng chỉnh sửa Java & đẩy code tự động (`RULE-SCALE04B-01`)

Trong quá trình khởi chạy swarm sửa lỗi trên nhánh `codex/scale-04b-review` (`370eca10`), hệ thống phát hiện file quy tắc cũ từ M2.2:
- [`.agents/rules/game-design-council.md`](../../../.agents/rules/game-design-council.md) đang có frontmatter `trigger: always_on`.
- Vì `trigger: always_on`, rule này tự động được nạp vào `<user_rules>` với mức ưu tiên cao nhất cho cả coordinator lẫn mọi worker:
  - **Rule 1 (`Design-Only Mission`):** Chỉ cho phép thiết kế/kiểm toán, không cho phép implementation.
  - **Rule 2 & 10 (`Never Modify Java Source Files`):** Cấm chỉnh sửa `src/` và mọi file `.java`.
  - **Rule 5 (`Never Modify Server Files`):** Cấm ghi/thay đổi `target/` (bị tác động khi chạy `mvn test` / `mvn package`).
  - **Rule 9 & 11 (`Strict Directory Boundary`):** Không tạo file ngoài `design_workspace/M2_2_GAME_DESIGN_COUNCIL/` và `.agents/`.
- **Conflict Protocol** của chính rule này yêu cầu: **dừng ngay hành động sửa Java/Maven**, ghi nhận vào `UNRESOLVED_ISSUES.md` và `COUNCIL_MESSAGE_BOARD.md`, và leo thang lên **Project Owner** (không tự ý sửa `.agents/rules/game-design-council.md` để vượt quyền).

### Cách mở khóa để áp dụng toàn bộ bản vá (1 bước từ Project Owner)
- Đổi `trigger: always_on` trong `.agents/rules/game-design-council.md` thành `trigger: manual` (như đã từng làm ngày `2026-12-04` cho chặng `WP06-S1`, xem `COUNCIL_MESSAGE_BOARD.md` `[CONFLICT-WP06-S1]`) hoặc thu hẹp bằng glob chỉ áp dụng cho `design_workspace/M2_2_GAME_DESIGN_COUNCIL/**`.

---

## 2. Phân loại bằng chứng (Epistemic Honesty)

- **`Measured` (đo trước lệnh tạm dừng):**
  - Trước khi áp dụng lệnh `HOLD`, `@verifier` (board `#7`) đã chạy `mvn -o -B test` trên bản sạch `codex/scale-04b-review` (`370eca10`): **`Tests run: 1070, Failures: 0, Errors: 0, Skipped: 0`**.
  - Các kết quả Paper/offline lịch sử giữ nguyên theo [`SCALE_04B_REVIEW.md`](../../../SCALE_04B_REVIEW.md) và [`MATRIX.md`](../../../review/scale-04b/MATRIX.md) (`31 PASS / 7 PARTIAL`, **RELEASE HOLD**).
- **`Static Analysis` (phiên kiểm toán qua đêm):**
  - Toàn bộ mã nguồn `src/main/` và `src/test/` tại `370eca10` được rà soát đọc-only theo từng dòng bởi 3 agent (`@combat-fixer`, `@paper-listener-fixer`, `@verifier`) và đối chiếu chéo bởi `@verifier` (`#15`).
  - Không có file `.java`, `.yml`, `.db`, hay `target/` nào được sửa/chấp nhận sau `370eca10`.
- **`Pending Owner Unblock`:**
  - Tất cả bản vá Java (diff tối thiểu) và test JUnit mới đã được soạn sẵn, chờ Owner gỡ `trigger: always_on` để áp dụng, chạy `mvn -o -B test`, rồi mới kiểm thử tiếp trên Paper/client thật.

---

## 3. Hồ sơ đã bàn giao & kiểm duyệt chéo

| Tài liệu | Nội dung chính | Trạng thái kiểm duyệt |
|---|---|---|
| [`01_COMBAT_SKILLS_AUDIT_AND_PATCH_SPEC.md`](./01_COMBAT_SKILLS_AUDIT_AND_PATCH_SPEC.md) | Phân tích gốc + diff Java + test spec cho 4 lỗi tầng `skills/*` và leo thang `combat/*` | Đã qua `@verifier` phản biện (`#12`) và xác nhận lại (`#15`) |
| [`02_LISTENER_AND_7_PARTIALS_AUDIT.md`](./02_LISTENER_AND_7_PARTIALS_AUDIT.md) | Phân tích gốc + diff Java cho `SummonWindow`, kiểm toán toàn bộ 7 ca `PARTIAL` (`DMG-05`, `CC-01`, `CC-03`, `CC-04`, `ADM-01`, `ADM-03`, `ADM-04`) và runbook QA Paper/client | Đã qua `@verifier` đối chiếu line-by-line (`#15`) |
| [`03_M3_CORE_STATIC_AUDIT.md`](./03_M3_CORE_STATIC_AUDIT.md) | Kiểm toán tĩnh M3 Vanilla-first (`BlacksmithGui`/`PaperWeapons`, `PaperHudBridge`/`DeathPenaltyListener`, `VanillaHealthBridge`, persistence/recovery) | Tổng hợp từ kiểm toán của `@verifier` (`#15`), đã đối chiếu dòng code |
| [`../UNRESOLVED_ISSUES.md`](../UNRESOLVED_ISSUES.md) & [`../COUNCIL_MESSAGE_BOARD.md`](../COUNCIL_MESSAGE_BOARD.md) | Ghi nhận chính thức xung đột `RULE-SCALE04B-01` / `CONFLICT-SCALE04B-01` | Tuân thủ Conflict Protocol |

---

## 4. Tóm tắt các lỗi đã phát hiện & sẵn sàng vá ngay khi mở khóa

### A. Tầng Combat & Skills (`01_COMBAT_SKILLS_AUDIT_AND_PATCH_SPEC.md`)
1. **Lỗi Cao — `PassiveEngine.Context.nativeBash` bị ghi đè khi AoE (`aoe-targets: 2`):**
   - `shield_bash` trúng Evoker + mob khác (hoặc 2 Evoker) trong 1 cast làm `context.nativeBash = report` ghi đè report đầu, mất Resolve khi Evoker hủy `SUMMON_VEX`.
   - **Bản vá sẵn:** Đổi sang `Set<HitReport>` dựa trên `IdentityHashMap` (`NativeBashTest`: thêm 2 ca Evoker + mob thường và 2 Evoker).
2. **Lỗi Cao — `CombatSkillBridge.trackedControl` rò bậc DR khi `cleanse-immunity` đang bật:**
   - Gọi `life.acceptSkillStun(...)` trước khi `ActiveEffectRegistry.putBuff` kiểm tra `cleanse-immunity`, làm tiêu oan bậc DR trong `CcDrTracker` và vẫn bắn `scene.effect(...)`.
   - **Bản vá sẵn:** Chặn sớm `effects.strongest(target.id(), "cleanse-immunity") > 0` ở đầu `trackedControl`.
3. **Lỗi Trung bình — `SupportKits.wave` / `CombatSkillBridge.cleanse` lệch đồng bộ khi `recipient == null`:**
   - `effects.cleanse(...)` xóa `"control-STUN"` trước khi `recipient(c, target)` trả `null` và bỏ qua `life.syncSkillStun(...)`.
   - **Bản vá sẵn:** Kiểm tra `canDeliver` trước khi cleanse trong `SupportKits.wave` và đồng bộ phòng thủ `life.syncSkillStun` trong `CombatSkillBridge.cleanse`.
4. **Bất đối xứng `control-ROOT` / `control-STAGGER` khi caster thoát (`ActiveEffectRegistry`):**
   - **Phần vá an toàn trong `skills/*`:** Mở `recipientOwned = true` cho `"control-ROOT"` và `"control-STAGGER"`, đồng thời lọc `"control-STUN".equals(item.getKey().name())` trong `remainingStun(Life)` để `ROOT`/`STAGGER` không rò vào `CcDrTracker.state.skillStun` *(lỗi tiềm ẩn được `@verifier` bắt tại `#12` và đã sửa trong spec)*.
   - **Phần chờ Owner quyết định thiết kế (`DESIGN-01`..`03`):** Đồng bộ cleanse cho `ROOT`/`STAGGER` qua `CcDrTracker` (`skillRoot`) & `CombatLife`, tránh drift `double seconds` ở `Sink.super.trackedControl`, và xác nhận `Effect.STAGGER` có tiếp tục ánh xạ vào `HARD_CC` hay tách sang `PoiseManager`.

### B. Tầng Listeners & 7 ca `PARTIAL` (`02_LISTENER_AND_7_PARTIALS_AUDIT.md`)
1. **`CC-01` / `CC-03` — `SummonWindow` (`SummonWindow.java` + `PaperSkillScene.watchBash` + seam `CombatSkillBridge.Scene.watchBash`):**
   - Caster A thoát/chết trước khi Evoker phát phép làm giữ chỗ `putIfAbsent`, chặn Resolve của caster B.
   - **Bản vá sẵn:** Hàng đợi claim có kiểm tra `BooleanSupplier active` để fallback đúng sang caster B còn sống/online, giữ nguyên giới hạn 20 tick và chỉ thưởng 1 lần/phép.
2. **`CC-04` — `PaperSkills.immobilized(UUID)` (`PaperSkills.java:197-204`):**
   - Với người chơi, chỉ kiểm tra `effects` và `combat.life.staggered(...)`, bỏ qua `stunRemainingNanos()` / `rootRemainingNanos()` từ `CombatLife.peekStatus(...)`. *(Cần ghép chung với fix cleanse root ở `CombatSkillBridge`/`CcDrTracker` để không khóa cứng di chuyển sau `purifying_wave`.)*
3. **`ADM-01` — `PaperSkills.tick()` (`L229-231`) & `PlayerConnectionListener` (`L117-205`):**
   - `PaperSkills.tick()` khi giải phóng `awaitingWorldLoad` quên gọi `combat.hud.onLifeReady(l)`.
   - `PlayerConnectionListener.completeJoinAsync` kiểm tra `combat.skillLifeCurrent(skillLife)` gắn theo world — nếu người chơi đổi world khi đang `LOADING`/`CUSTODY_PENDING`, luồng join tự hủy im lặng; đồng thời `skillLoaded` chạy trước `completeAliveJoin`, và `L205` thiếu null-guard `plugin.getBlacksmithGui()`.
4. **`DMG-05`, `ADM-03`, `ADM-04`:** Kiểm toán tĩnh cho thấy logic bảo vệ sweep, hoàn STA khi quit giữa windup, và cô lập cross-generation (hotbar PDC + custody + `WeaponPowerBridge`) đều sạch trên `370eca10`; phần còn lại là bổ sung unit test và kiểm thử trực tiếp trên Paper/client.

### C. Tầng M3 Vanilla-First Core (`03_M3_CORE_STATIC_AUDIT.md`)
1. **`P1` — Blacksmith cho giáp/phụ kiện (`BlacksmithGui` + `TransactionCoordinator` + `PaperWeapons`):**
   - `BlacksmithGui.renderEquippedItems` cho phép chọn cả 7 slot trang bị, nhưng `TransactionCoordinator` gắn `WeaponMutation` (`PaperWeapons.begin`) cho toàn bộ `WeaponCustody.MUTATIONS` và bỏ qua `syncUpdatedItemInLoadout`, khiến mọi nâng cấp/sửa đồ không phải vũ khí chính (hoặc khi tay không) bị `PaperWeapons.begin` từ chối.
2. **`P1`/`P2` — HUD & Respawn sau reconnect khi chết (`PaperSkills` + `PlayerConnectionListener` + `DeathPenaltyListener`):**
   - Xác nhận chéo lỗi thiếu `hud.onLifeReady(l)` trong `PaperSkills.tick()`, và phát hiện thêm trường hợp không vũ khí (`!CUSTODY_PENDING`) reconnect lúc `player.isDead()` với `HP > 0` khiến `DeathPenaltyListener.respawn` thoát sớm mà không thêm vào `respawning`, làm bỏ qua `PaperSkills.respawn(e)`.
3. **`Minor` — `VanillaHealthBridge`:** Ngoại lệ khi `foreignDelta > +19.0` và thứ tự clamp máu khi `restoreOwnership`.
4. **Persistence & Recovery:** Không phát hiện lỗi P0/P1 qua kiểm toán tĩnh trên `DatabaseManager`, `GenerationFence`, `V4CharacterIdentityMigration`, `ResourceManager`, `CharacterRecoveryLog`, `ResourceRecoveryLog`, và `CharacterManager.open`.

---

## 5. Bước tiếp theo đề xuất cho Project Owner
1. **Mở khóa quyền code/test:** Đổi `trigger: always_on` → `trigger: manual` (hoặc scoped) trong `.agents/rules/game-design-council.md`.
2. **Xác nhận nhanh các quyết định thiết kế (`DESIGN-01`..`03` và phạm vi `BlacksmithGui` slot ngoài vũ khí).**
3. **Chạy đợt áp dụng bản vá + `mvn -o -B test`:** Áp dụng tuần tự các patch trong `01_...` và `02_...`, bổ sung các test JUnit đã đặc tả, và mở vòng kiểm thử Paper/client thực tế cho 7 ca `PARTIAL` trước khi xem xét bỏ `RELEASE HOLD`.
