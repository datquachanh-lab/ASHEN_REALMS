# WP06_S1 · Báo cáo hoàn tất chặng Pure-Java HUD Model, 20-Heart Math & Read-Only Views

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2c · WP06-S1 · 04/12/2026**

## 1. Tóm tắt kiến trúc & phạm vi đã thực hiện

Chặng **`WP06-S1`** hoàn thiện toàn bộ lõi pure-Java (không phụ thuộc Bukkit/Paper) theo gói chữ ký Owner `Q01..Q05`, `Q07`, `Q09`, `Q14`:

1. **Tách đối xứng observer trên `ResourceManager` (`Q14 A`):**
   - Giữ nguyên 100% chữ ký `registerListener(ResourceChangeListener)`.
   - Bổ sung `unregisterListener(ResourceChangeListener)` (trả `boolean`) và `registerListenerAutoCloseable(ResourceChangeListener)` (trả `AutoCloseable` idempotent via `AtomicBoolean`, gọi `close()` nhiều lần an toàn).
2. **Pure-read `peek*` views không side-effect (`Q14 A`, `WP06-R03`):**
   - `combat/*`: `RemainingTime.nanos(...)`, `SessionStates.peek(...)`, `ShieldManager.peekTotalShield(SessionKey, long)`, `PoiseManager.peekStatus(SessionKey, long)` (không gọi `advance` hay `pollStaggerEndedRefill`), `CcDrTracker.peekStatus(SessionKey, long)` (theo dõi `stun`/`root` độc lập trên `State`, xóa sạch khi `clearSession`/`recover`), `CombatLife.peekStatus(SessionKey, long)`.
   - `skills/*`: `CooldownManager.peek(...)`, `CastCooldowns.peek(...)` (không tạo `Windows` mới), `CastArbiter.peekCooldownView(...)`, `ActiveEffectRegistry.peekEffects(Life, long)` (không xóa entry hết hạn), `PassiveEngine.peekBuffView(...)`, `SkillExecutor.peekBuffView(...)`.
   - `hud/HudSnapshotCollector`: đọc đúng **1** `Optional<ResourceSnapshot>` từ `ResourceManager.getSnapshot(UUID)` mỗi lượt sau `CombatLife.tick()` / `CombatSkillBridge.advance()`.
3. **Lõi `com.ashenrealms.rpg.hud.*` thuần Java:**
   - `HudPlayerSnapshot`: bất biến, gắn `SkillPorts.Life` (`UUID`, `sessionEpoch`, `generation`, `worldId`), `sampleNanos`, `ready`, `Readings(ResourceSnapshot)`, `CombatLife.Status`, `activeSkillId`, `activeSlot`, `CooldownView`, `BuffView`.
   - `VanillaHealthMath` & `VanillaHealthView` (`Q07 A`, `Q09 A`): sàn dương `0.5`, trần `20.0`, mirror shield `20.0 * clamp(shield / maxHp, 0, 0.45)` (tối đa `9.0` điểm absorption), skip (`shouldApply = false`) khi `!ready`, `!lifeAlive`, `hp <= 0`, `maxHp <= 0`, `shield < 0`, `NaN`/`Infinity` hoặc thiếu snapshot.
   - `ActionBarFormatter` & `HudRenderedKey` (`Q01 B`, `Q02 B`, `Q03 A`, `Q04 A`): nhãn ASCII `HP/MP/STA/POISE`, chỉ hiện `(+<shd>)` khi `shield > 0`, thứ tự ưu tiên `STAGGER → STUN → ROOT → SLOW → COMBAT → GRACE → IFRAME`, hiển thị `CAST`/`CD`, `FOCUS`, `RES`, `GRC`, `VOW`, `WALL`, `UNBRK`, `VEIL`, `CNTR`.
   - `HudThrottlePolicy` & `ActionBarDecision` (`Q05 A`, `Q21 A`): nhịp poll `200_000_000L` ns (`4 ticks`), TTL nhắc lại `1_500_000_000L` ns (`1,5 s`), dirty-check trên `HudRenderedKey`, coalesce burst cùng tick, overlay `Alert(priority, text, expiryNanos)`, không phát bù hàng loạt khi clock nhảy trễ, đếm telemetry (`evaluations`, `sentChanged`, `sentTtlRefresh`, `sentAlert`, `skippedUnchanged`, `skippedThrottled`, `skippedUnavailable`).

## 2. Kết quả kiểm thử Maven (`mvn -q test`)

| Hạng mục | Số lượng | Kết quả |
|---|---|---|
| Baseline WP05-S5 (`218` pre-WP04 + `61` WP04 + `311` WP05) | `590` | **590 PASS** |
| Tests mới `WP06-S1` (`HudDomainViewTest` `6` + `HudPresentationTest` `11` + `VanillaHealthMathTest` `22`) | `39` | **39 PASS** |
| **Tổng Surefire XML (`mvn -q test`, exit code `0`)** | **`629`** | **629 PASS · 0 failures · 0 errors · 0 skipped** |

## 3. Kiểm tra tĩnh & bất biến

- **Pure-Java static scan** trên `hud/*`, `combat/*`, `skills/*`, `resources/*` và `src/test/java/com/ashenrealms/rpg/hud/*`: **0** `import org.bukkit.*`, **0** `import io.papermc.*`, **0** `Thread.sleep`, **0** `System.currentTimeMillis()`.
- **DB invariants:** `DatabaseManager.executeSync()` giữ `package-private` (`0` production callsites), `0` `setQueryTimeout()`, `0` `updateBatch()`.
- **Frozen manifest check** đối chiếu `.backups/post_wp05_s5_closed_20261203_221150/sha256.csv`: **58/58** (`57` tệp test baseline + `pom.xml`) khớp SHA-256 `0` sai lệch.
- **Protected artifacts (3/3 khớp SHA-256):**
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
  - `target/AshenRPG.jar`: `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`

## 4. Danh mục tệp sửa / thêm & SHA-256

| Tệp | Loại | SHA-256 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/combat/CcDrTracker.java` | Sửa (peek + stun/root obs) | `96858C3EDA3C9A20545AF97C6803B24B77D7053067880C3D57D3749961B2E42C` |
| `src/main/java/com/ashenrealms/rpg/combat/CombatLife.java` | Sửa (`peekStatus`) | `5711A31F980F27C8AD5F689C6C634E5DB64585C662BB9442744C21E78A5C6F07` |
| `src/main/java/com/ashenrealms/rpg/combat/PoiseManager.java` | Sửa (`peekStatus`) | `B981DCD16E3F696A90D7A1D45611FBF1B454322D4706E905CF180A2E9E67E2BF` |
| `src/main/java/com/ashenrealms/rpg/combat/RemainingTime.java` | Mới | `31027CC0C625C1B72C38EB26CACACEEA7E4ECA07E6B00168B4B7366DC09BE6E2` |
| `src/main/java/com/ashenrealms/rpg/combat/SessionStates.java` | Sửa (`peek`) | `85963A4CB68CC37D1EE5B5BA335E5587F528982C1AA92F3E84132877483BC2A7` |
| `src/main/java/com/ashenrealms/rpg/combat/ShieldManager.java` | Sửa (`peekTotalShield`) | `8A6D0E5BDE181B3CA5F06A156DC59775618A04163427BA06AAA26DD0B1D3974D` |
| `src/main/java/com/ashenrealms/rpg/resources/ResourceManager.java` | Sửa (`unregisterListener`, `registerListenerAutoCloseable`) | `11AE2020BBA3F302A4D861A6CD521CE30BA872B4F875E14FA19CE20C31E3028D` |
| `src/main/java/com/ashenrealms/rpg/skills/ActiveEffectRegistry.java` | Sửa (`peekEffects`) | `E0DE6BE26AE4F0E546723435EF6A39C62BFF4F317487D4A7DB1E65855D028643` |
| `src/main/java/com/ashenrealms/rpg/skills/CastArbiter.java` | Sửa (`peekCooldownView`) | `DB9CB74181C99B1D2BD1627292DFD671B0E9D1CD95FACFE17A0AB84E5F3B5793` |
| `src/main/java/com/ashenrealms/rpg/skills/CastCooldowns.java` | Sửa (`peek`) | `137044FDCF1459BAD6CE2E6411EAFEE15C15BA9179DEFFF0BB1FD2D314C9D14B` |
| `src/main/java/com/ashenrealms/rpg/skills/CooldownManager.java` | Sửa (`peek`) | `441313A82B41C0F65B168641FB3A89238EA7A11DD5F7B91040BAAA28DFDE1156` |
| `src/main/java/com/ashenrealms/rpg/skills/PassiveEngine.java` | Sửa (`peekBuffView`) | `333944BEE14FA66AAA70CE086A05CA11CFD8A6B9644B4F75A6CDB0759954071B` |
| `src/main/java/com/ashenrealms/rpg/skills/SkillExecutor.java` | Sửa (`peekBuffView`) | `21B8550F3C40FE99B34A815EDFF1524B928A3EA9879BBDA04ADA39C293856F8E` |
| `src/main/java/com/ashenrealms/rpg/hud/ActionBarDecision.java` | Mới | `6337DB4239138870F7E49CE9EAFB5ACC305F8E9A454630781058566290DCFB15` |
| `src/main/java/com/ashenrealms/rpg/hud/ActionBarFormatter.java` | Mới | `9239E001D2B462050D0117EF16AEC5D356B85A6E339286AD7E0B5FDFE9B293FC` |
| `src/main/java/com/ashenrealms/rpg/hud/HudPlayerSnapshot.java` | Mới | `7AE7908F62641B814C32F9C71B4CF3E6631A89AACCDC8FD2140E09E6042B96E5` |
| `src/main/java/com/ashenrealms/rpg/hud/HudRenderedKey.java` | Mới | `D187E8AC42F3D177ACE5B0B1FDB0FBD3E1A5C92B88A3BB5AE4CC4A2986889145` |
| `src/main/java/com/ashenrealms/rpg/hud/HudSnapshotCollector.java` | Mới | `2DC977286F1F0A8C3ADFC12B1CF98AD8CBB3B0F58DB06F9F028FEFE53EC91C97` |
| `src/main/java/com/ashenrealms/rpg/hud/HudThrottlePolicy.java` | Mới | `F9F4A6FCC77A9CA934A4C2B075492609E3C3095A7311A9E3E942E8F2D35E23A6` |
| `src/main/java/com/ashenrealms/rpg/hud/VanillaHealthMath.java` | Mới | `52BD4A754EBD993FAE257B51E5484F90D4E9C5F0F42B6D50000584C851D0A908` |
| `src/main/java/com/ashenrealms/rpg/hud/VanillaHealthView.java` | Mới | `60512CA4A3D639F755988B700AE5F690F0F42584991D34926869440820C609E9` |
| `src/test/java/com/ashenrealms/rpg/hud/HudDomainViewTest.java` | Mới (`6` tests) | `A379776973E33B675E34C9D3E15B65F9543D3CB639A1A8BBB4EC1103057F7BFF` |
| `src/test/java/com/ashenrealms/rpg/hud/HudPresentationTest.java` | Mới (`11` tests) | `012E98F3098F3B4E4D1A8E67E40DD3527306132466B016473F76C84D4CD437CB` |
| `src/test/java/com/ashenrealms/rpg/hud/VanillaHealthMathTest.java` | Mới (`22` tests) | `6F16CA6A293218263F00ECE6C35E75B062378F2C063883795CDD4446DF0E225A` |
