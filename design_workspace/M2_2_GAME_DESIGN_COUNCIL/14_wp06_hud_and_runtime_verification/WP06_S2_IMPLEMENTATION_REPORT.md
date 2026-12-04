# WP06_S2 · Báo cáo hoàn tất chặng Paper ActionBar Publisher, 20-Heart Bridge, Visual Cooldown & Lifecycle

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2c · WP06-S2 · 04/12/2026**

## 1. Tóm tắt kiến trúc & phạm vi đã thực hiện

Chặng **`WP06-S2`** hoàn thiện toàn bộ tầng adapter Paper (`com.ashenrealms.rpg.listeners.*`) và nối vòng đời vào `AshenRPG`:

1. **`ActionBarPublisher` & `PaperHudBridge` (`Q05 A`, `Q06 A`, `Q14 A`, `Q21 A`):**
   - `PaperHudBridge.pump(tick)` chạy tường minh trên Main Thread **sau** `CombatMailbox.drain() → CombatLife.tick() → CombatSkillBridge.advance()` trong `PaperSkills.tick()` (hoặc `PaperCombat` timer khi `skills == null`).
   - `ActionBarPublisher` kiểm tra `HudThrottlePolicy` trước khi tạo `Component.text(...)` (`0` cấp phát Adventure `Component` khi `SKIPPED_UNCHANGED` / `SKIPPED_THROTTLED`), quản lý priority/TTL giữa HUD nền và Alert, ghi telemetry (`evaluations`, `componentAllocations`, `actionBarSends`, `skippedUnchanged`, `skippedThrottled`, `ttlResends`, `alerts`).
   - Đăng ký observer qua `ResourceManager.registerListenerAutoCloseable(...)` và `StatManager.registerListener(...)`; callback chỉ đánh dấu `dirty` (`ConcurrentHashMap.newKeySet()`), **0** đọc/ghi Bukkit từ worker.
2. **`VanillaHealthBridge` & Vanilla Isolation (`Q07 A`, `Q08 A`, `Q09 A`, `Q10 A`, `Q11 A`, `Q12 A`, `Q13 A`):**
   - Kích hoạt chỉ khi `bridgeReady && alive && !deathPending && managedWorld(world)`. Chụp snapshot thuộc tính (`baseMaxHealth`, `healthScale`, `healthScaled`, `absorptionAmount`), đặt effective `MAX_HEALTH = 20.0` (giữ nguyên modifier của plugin ngoài), `healthScale = 20.0`, chỉ gọi `setHealth` / `setAbsorptionAmount` khi chênh lệch `> 1e-6`, và hoàn trả idempotent khi rời world RPG hoặc `close()`.
   - Chặn `EntityRegainHealthEvent`, `EntityResurrectEvent` (Totem) và Golden Apple (`PlayerItemConsumeEvent` / `shouldCancelGoldenApple`) trong miền RPG.
   - Đồng bộ `syncMaxResources` (`CLAMP_CURRENT`) qua `flushHealthAfterMaxChange`, giữ `bridgeReady = false` trong `aliveJoin` HP=0 cho tới khi teleport Sanctuary + restore hoàn tất, ngưng ghi dương ngay khi `claim`/`DEATH_PENDING` (`DeathPenaltyListener`), và mở lại sau `PlayerPostRespawnEvent`.
3. **Visual Cooldown (`UseCooldownComponent`) trên `PaperHotbar` (`Q15 A`, `Q16 B`, `Q17 B`):**
   - Gắn `UseCooldownComponent` với `cooldownGroup = NamespacedKey("ashenrpg", "skill_" + skillId)` lên từng icon skill trong `PaperHotbar.create(...)` (tách biệt các skill dùng chung `AMETHYST_SHARD`).
   - Đồng bộ `syncCooldowns` trong `PaperSkills.refresh(...)` cho commit, Dodge-cancel `1,5 s` (`30 ticks`), Stagger-fizzle `2,0 s` (`40 ticks`), respawn và relog từ deadline thực của `CastArbiter`/`CastCooldowns`/`tutorialCd`. Giữ nguyên `TRAIL` và `MobEntityHealth` (`Q16 B`, `Q17 B`).
4. **Thứ tự `onEnable` / `onDisable` (`AshenRPG`):**
   - `onEnable`: mở `PaperCombat` → `PaperSkills` → `PaperHudBridge` (rollback từng phần nếu lỗi).
   - `onDisable`: đóng `hud.close()` **trước** `skills.close()` → `combat.close()` → `PluginShutdown.stop(...)`.

## 2. Kết quả kiểm thử Maven (`mvn -q test`)

| Hạng mục | Số lượng | Kết quả |
|---|---|---|
| Tests trước S2 (`590` baseline + `39` WP06-S1) | `629` | **629 PASS** |
| Tests mới `WP06-S2` (`PaperHudBridgeTest` `5` + `VanillaIsolationAndCooldownTest` `3`) | `8` | **8 PASS** |
| **Tổng Surefire XML (`mvn -q test`, exit code `0`)** | **`637`** | **637 PASS · 0 failures · 0 errors · 0 skipped** |

- **10/14 kịch bản (`WP06-QA-01..10`)** đạt **`PASS`**; `WP06-QA-11..14` giữ `NOT EXECUTED` (chờ S3/S4).

## 3. Kiểm tra tĩnh & bất biến

- **Pure-Java static scan** trên `hud.*`, `skills.*`, `combat.*`, `resources.*`, `database.*`, `character/recovery/*`: **0** `import org.bukkit.*`, **0** `import io.papermc.*`, **0** `Thread.sleep`, **0** `System.currentTimeMillis()`.
- **DB invariants:** `DatabaseManager.executeSync()` giữ `package-private` (`0` prod callsites), `0` `setQueryTimeout()`, `0` `updateBatch()`.
- **Frozen manifest check** đối chiếu `.backups/post_wp06_s1_20261204_100350/sha256.csv`: `0` thay đổi trên `60/60` tệp test cũ, `0` thay đổi ngoài danh sách adapter S2.
- **Protected artifacts (3/3 khớp SHA-256):**
  - `server/plugins/AshenRPG.jar`: `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2`
  - `target/AshenRPG.jar`: `567E3CEA231613D5E99B0D3E68A4D7DAFBDF60342A7782AE5B641FADDB1A6E2D`
  - `test_runtime_server/plugins/AshenRPG/ashen_realms.db`: `B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C`

## 4. Danh mục tệp sửa / thêm & SHA-256

| Tệp | Loại | SHA-256 |
|---|---|---|
| `src/main/java/com/ashenrealms/rpg/AshenRPG.java` | Sửa (vòng đời `hud`) | `20EF675D6738F2B780C0AED6E70246F42E69A433C8AC18FC504C68A50A2293DD` |
| `src/main/java/com/ashenrealms/rpg/listeners/ActionBarPublisher.java` | Mới | `E47C57EF6BAAE7D166EE7EA482E456BBFFDC3BFF653BFD70A1F4CA3C7D508AD7` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperHudBridge.java` | Mới | `4BD4DE40B5E538CEC6F51DD775C5394B5E4C0CF5CB1195F638511DA0A282C09B` |
| `src/main/java/com/ashenrealms/rpg/listeners/VanillaHealthBridge.java` | Mới | `8391597815F11F995F7185925AF2D42C80A340688439D09D569766A47AEFBE48` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java` | Sửa (`hud`, `completeAliveJoin`, `quit`) | `77CF39149176F086CCBFAF83DC1F0D0CFD0B7E1A312932828A1C93C1A0644B04` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperHotbar.java` | Sửa (`UseCooldownComponent`, `syncCooldowns`) | `66419B8A7FCA94DCDF97B72E9AF4383BF25D07D497553A9C94B984DEE096B5F4` |
| `src/main/java/com/ashenrealms/rpg/listeners/PaperSkills.java` | Sửa (post-advance `pump`, `syncSlotCooldowns`, lifecycle) | `CC1FC66D2D23CB48259CCC2DE94901472C1B4C2AFCECA0D1D34AD64A34CC65CE` |
| `src/main/java/com/ashenrealms/rpg/listeners/DeathPenaltyListener.java` | Sửa (`onLifePendingDeath`) | `F24A0E150CB6CC564047FBC7D9DADAE90A48F90F782E789776B9EB97BB60D4B6` |
| `src/main/java/com/ashenrealms/rpg/listeners/PlayerConnectionListener.java` | Sửa (`completeAliveJoin` gate) | `F7A72E906BF5BCB49DC22D8B8DBC339E1B762A39CE8C8FFFC8FB6874B464EBA9` |
| `src/test/java/com/ashenrealms/rpg/listeners/PaperHudBridgeTest.java` | Mới (`5` tests) | `BCEB4EC960345C1A395099809910366162A9B3AC29B4CB0724F2B2EADE416CE4` |
| `src/test/java/com/ashenrealms/rpg/listeners/VanillaIsolationAndCooldownTest.java` | Mới (`3` tests) | `7447F884B5319A0EE41FE41F222EDF44655A278FCA552D34B9224EE53A6A0D03` |
