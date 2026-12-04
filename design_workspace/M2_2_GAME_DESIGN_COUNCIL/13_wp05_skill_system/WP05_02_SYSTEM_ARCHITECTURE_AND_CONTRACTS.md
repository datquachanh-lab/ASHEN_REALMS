# WP05_02 · Kiến trúc và hợp đồng tích hợp

**ASHEN REALMS: THE ETERNAL TOWER · M2.2b Skill System & Kits · Revision 1.0 · 03/12/2026**

**LOCKED** áp dụng cho các hợp đồng kế thừa từ Blueprint, WP-01/02 và WP04_06 Rev 1.5. **PENDING_OWNER** áp dụng cho Q01..Q30. **DEFERRED** gồm WP-03, WP-06, M3, M6 và vận hành. Baseline của WP04-S5 là **279/279 PASS**. Hồ sơ WP-05 đang ở bước thiết kế.

## 1. Package, chiều phụ thuộc và quyền sở hữu

```text
Paper listeners / inventory / world / config loader (main thread)
    → skills.SkillExecutor → CastArbiter → SkillCostCalculator + CooldownManager
    → SkillCatalog → SkillDefinition
    → SoloTargetResolver + ActiveEffectRegistry → combat target/sink
    ← HitReport / grant events / StaggerResult → PassiveEngine
worker stat callback → CombatMailbox → kiểm epoch trên main thread → Paper
```

Đây là các tên và giao diện **đề xuất**. Mã đã tồn tại dùng package `com.ashenrealms.rpg.combat`, `stats`, `character`, `resources`, `listeners`. Domain mới dưới `com.ashenrealms.rpg.skills.*` và phần mở rộng `combat.*` nhận ID, snapshot bất biến, clock và port Java. Không truyền Player, Entity, Inventory, World, JavaPlugin, YamlConfiguration hay callback thao tác Bukkit vào domain.

| Thành phần | Đầu vào → đầu ra | Hợp đồng |
|---|---|---|
| SkillCatalog / SkillDefinition | DTO loader → catalog bất biến hoặc danh sách lỗi có path/ID | Kiểm version, 31 ID duy nhất, đúng owner/slot, resource/element/behavior/phase được hỗ trợ, số hữu hạn, miền giá trị, cardinality, thứ tự phase và caps. Catalog được publish trọn vẹn trước admission; lỗi không cấp icon hoặc đăng ký executor nửa chừng. Q01 chọn trường nào có thể override. |
| SkillCostCalculator | Level, giá nền, BaseClassMaxMP trước race → quote bất biến | Q05 quy định growth và tie-round. Ví dụ V2 ở Q05 dùng MP = round(base×(1+0,030×(L−1)) + 0,020×max(0,preMP−220)); STA dùng 0,015/cấp. Compute preMP trước bonus High Elf qua cùng pipeline class. Không suy ngược từ max MP cuối đã chịu buff. |
| CooldownManager | Clock đơn điệu, UUID/epoch, skill/ICD/GCD → admission, deadline còn lại | Một nguồn deadline cho cả đường cũ keepCooldown/coolingDown và đường mới; long >15 s qua death, giữ cooldown còn hạn qua quit, prune khi hết hạn. Q17 chốt đại lượng so ngưỡng và micro whitelist. Trạng thái Focus riêng: ready 8 s, tiêu tại successful commit slots 2–5/7 hoặc expiry, bắt đầu CD Focus đúng một lần, −15%, shave Ult ≤4 s, tổng CDR ≤35%. Q16 chốt cost/floor. |
| CastArbiter / SkillExecutor | Intent(session,slot,castId), policy, quote → terminal result và các phase được phép | Một active windup/phiên. Kiểm admission, race/class, slot, tài nguyên, deadline, GCD, epoch. Commit mới sinh hit, chi phí và CD theo settlement. Mỗi impact có khóa (castId, phase, ordinal, target). |
| PassiveEngine | HitReport và sự kiện về grant/cast → tác dụng theo nguồn và ICD | Bảng handler cho 4 passive. Trả tác dụng qua queue owner-thread sau khi sink commit. Chặn echo Riposte/Bond, hạn chế ICD theo source; gửi trùng cùng event ID chỉ có một proc. |
| SoloTargetResolver | Caster, skill, snapshot ally → target hợp lệ hoặc lý do từ chối | Trước M6 thực thi 6 fallback ở FR-05. Q13/Q15/Q26 định thứ tự resolve, replacement, grace và tie-break. Không mượn người đứng gần làm ally. |
| ActiveEffectRegistry | Session/life token, effectId + source + target, deadline → pulse/expire/clear | Lưu DoT, ground zone, projectile domain, trap, mark, temp buff ở RAM. Quy định refresh/stack/max targets/cleanse theo definition đã ký. Tick bỏ nhịp lỡ (#11), check world, đời caster và đích trước mọi pulse. Chốt snapshot theo Q20/21/25. |

## 2. Năm hợp đồng cần nối với WP-04

### 2.1. PvE Target, hit policy và mob sink · Q19–Q21, Q27

`CombatDamageListener.damage(EntityDamageEvent)` hiện chỉ route đầy đủ khi victim là Player. Với LivingEntity khác Player, adapter kiểm một số điều kiện bảo vệ rồi trả về. `CombatHits.hit(SessionKey,...)` đang nhận target đã có session resources; PoiseInput ở đường này nhận TargetKind.PLAYER. Giao diện dự kiến là `CombatTarget = PlayerTarget(SessionKey) | NonPlayerTarget(EntityId, worldId, generation, TargetKind.MOB/BOSS)`. EntityId là giá trị Java. Main thread sở hữu adapter mob cùng HP/Poise/CC pool riêng; despawn, đổi world hoặc generation làm vô hiệu hit chờ. Tránh tạo SessionKey giả hoặc ghi mob vào character DB.

Quy trình: lấy candidate trên main thread → áp world/safe/NPC/duel/arena, LOS, range, cap, authority theo Q19 → resolve phase/impact theo Q20/21 → một sink nhận quyền ghi hit. Player sink tiếp tục dùng DamageCalculator, ResourceManager và DeathClaims. Mob sink commit tổn thất và CC cho đúng entity còn sống, theo TargetKind thật. Chặn skill + vanilla cùng sở hữu một impact. Nếu cú đánh thuộc skill, hủy phần damage vanilla của chính event đó, chống re-entry khi adapter áp kết quả. Đường vanilla ngoài phạm vi vẫn đi tiếp theo policy hiện hành. Basic, projectile, impact, wave, DoT và redirect giữ cờ riêng cho crit, shield, Poise, i-frame và parry.

### 2.2. Sự kiện combat và composition · Q06, Q11, Q12, Q24, Q25

Giữ nguồn vào `CombatDamageListener.pipeline()`, `CombatHits.hit(...): Outcome`, `CombatHits.Hooks.consumeParry/bondRecipient/armor/fireElement/lethal` và `ShieldManager.absorb(...): Absorption`. Hướng A Q24 trả kết quả chi tiết qua entry mới với wrapper tương thích. Hướng B giữ Outcome và phát typed observer. Cả hai cung cấp **HitReport** chứa castId, impactId, source/target, cause, element, crit, parry, applied HP/Poise, StaggerResult và shield events. Báo kết quả sau khi sink chấp nhận, có cờ filtered/blocked riêng để tránh proc từ miss. StaggerResult.castInterrupted chuyển đến cast đang hoạt động của **victim**.

Mỗi grant có sourceId và định danh lần cấp. Thông báo absorbed/broken/expired/replaced kèm amount, từng đỡ hit hay chưa, caster, recipient và reason; kết thúc grant duy nhất một lần. Expiry phải có đường xử lý kể cả lúc không có hit mới. Refresh/replace/clear phiên phân biệt với vỡ do damage. Shield Rebuke và Arcane Shield pulse đọc đúng grant; oracle #4/#5 giữ cap 45%, FIFO cùng expiry, không nhân đôi Poise DR. Tác dụng cụ thể theo Q11/Q12.

`PaperCombat.setExtensions(Extensions)` hiện thay cả đối tượng. Đề xuất giữ API legacy và đăng ký contributions có thể tháo theo lifecycle, với đường gọi cũ hoạt động nếu chỉ có provider cũ. Chỉ một consumer tiêu parry, một recipient cho bond, một lần durability cho deathId. Tổng hợp quyền duel/arena/safe qua policy hiện hữu trước khi bắn skill. Các hook chỉ quan sát không được sửa kết quả đã commit. Test phải gọi cả legacy provider và skill provider; thuật toán merge modifier theo Q25.

### 2.3. Windup, Dodge và thứ tự quyết toán · Q22, Q29

Máy trạng thái dự kiến: IDLE → WINDUP(token,quote) → COMMITTED hoặc CANCELLED_DODGE/FIZZLED_STAGGER/INVALIDATED. Các nhánh terminal từ chối replay. Đánh dấu SETTLING trước khi gọi manager có thể re-enter, rồi xác thực lại token/epoch trước khi công bố hiệu ứng. Q22 chọn reserve ở start hoặc charge khi commit; với mỗi lựa chọn phải ký cả chính sách thiếu MP ở fizzle và thứ tự sự kiện cùng nhịp. Reserve chỉ ở RAM. Khi charge thất bại không xuất đòn hoặc tạo CD thành công.

`CombatLife.dodge(...)` tự kiểm STA và trả boolean. Windup không ghi vào `lockCast` chung khiến Dodge bị từ chối. Dodge **thành công** mới hủy windup, gỡ hyper-armor, 0 skill cost + mini-CD 1,5 s và vẫn trả STA Dodge. Dodge thất bại không tự hủy cast. Stagger đủ điều kiện quyết toán 50% quote + CD 2 s một lần. Sau Dodge, cast lock/i-frame 0,40 s của S4 giữ nguyên. lastDodgeNanos hoặc deadline tương đương theo Q29 khóa Shadow Step thêm tới mốc 0,80 s. Blink tự cấp 0 s i-frame, kiểm LOS, bounding box, world và độ lệch dọc ≤1,5 block tại vị trí đích.

### 2.4. F, PDC và sơ tán đồ · Q23

Một owner nhận PlayerSwapHandItemsEvent. Với held index 0..6, xét Dodge cho nhân vật đủ điều kiện trước, hủy swap của vật bảo vệ dù Dodge thất bại; guard thứ hai chỉ xử lý phần inventory chưa nhận, tránh gọi Dodge hai lần. Tôn trọng event đã bị policy bên ngoài từ chối. Ở 7..8 giữ utility và vẫn kiểm vật bảo vệ ở offhand. Double-Shift đi chung action Dodge.

Tra quyền từ CharacterData + slot server. PDC `ashenrpg:protected`, `skill_icon`, `owner_uuid`, `skill_id`, `hotbar_slot` dùng nhận diện và phục hồi; kiểu/index version theo Q23. Slot 1 chứa tutorial blade sau khi có race nhưng chưa có class; 2–5/7 khóa, slot 6 theo race. Trước sync lập kế hoạch cho mọi item thật theo stack/metadata, giữ owner duy nhất suốt di chuyển. Full bag xử lý drop an toàn hoặc stash khi được ký. Nếu đích nhận thất bại, giữ vật phẩm ban đầu, hoãn icon và cho phép sync lại. Chặn luồng chuyển qua container, hopper, craft, bundle, frame, armor stand và death drops. Chỉ xóa icon xác định được của plugin.

### 2.5. Snapshot, độ trễ và tốc độ chạy · Q25, Q28

StatManager Option A thông báo trên thread caller. Worker chỉ chuyển snapshot/bản sao qua mailbox, kiểm epoch, online và life trên main thread trước mọi thao tác Paper. `calculateSnapshotOnly(CharacterData)` dành cho lookup offline. Theo thiết kế Q25, tách chỉ số công chụp lúc cast với phòng thủ hiện hành ở impact; nếu Owner chọn resolver động phải có bảng trường snapshot/live cho từng phase. Tính delta Seraphim −0,03, Fire/Frost Drakari, active heal Umbrakin và modifier class/race đúng một lần theo nguồn. Đề xuất tổng hợp Dwarf ×0,97, Beastfolk ×1,04, Shadow Step +15% và strongest slow với sàn tốc 40% thành một cập nhật speed trên main thread, gỡ đúng modifier của plugin khi hết hiệu lực. Max pool đổi tuân CLAMP_CURRENT. Toàn bộ temp buff tách khỏi CharacterData.

## 3. Vòng đời và Lock Ordering DAG

| Thời điểm | Thứ tự và hậu điều kiện |
|---|---|
| onEnable | Validate đầu vào trước publish. Giữ thứ tự hiện hành restoreShutdownSnapshots → mở PaperCombat → đăng ký listener/command/timer. Chỉ mở skill admission sau catalog hợp lệ, recovery xong, observer/sink đầy đủ. Khi lỗi, giải phóng đăng ký dở dang. |
| join / chọn class | Khi session và resource entry sẵn sàng, xác minh epoch, khởi tạo state, sync hotbar idempotent. Callback từ lần load trước không sửa phiên mới. |
| quit / đổi world | Đóng admission tương ứng; invalidate token/flight/zone/trap/mark/buff, gỡ speed/icon runtime đúng owner, hủy callback; giữ deadline hợp lệ qua relog trong RAM, prune có hạn. Drop reference tới world/player. Quy tắc phase qua world theo Q20. |
| death / respawn | Qua cùng DeathClaims/deathId như S4; retire cast và effect trước respawn, lọc icon trong drops. Giữ CD dài theo Q17. Respawn dựng state đời mới dù cùng epoch, sync icon một lần. Giữ grace, hồi pool và durability như WP-04. |
| onDisable | Đóng skill admission, vô hiệu token, tháo timer/extension và dọn effect, icon tạm, speed; combat.close rồi PluginShutdown.stop theo luồng hiện hữu. Tôn trọng Minimal Fail-Closed và deferred close. |

**DAG.** Worker tạo snapshot → CombatMailbox.post → owner thread drain ngoài monitor → kiểm SessionRegistry → tính intent → gọi ResourceManager ngoài mọi lock skill → kiểm lại token → publish. Không chờ future DB trên main thread; callback trong settlement chỉ enqueue. Domain do owner thread sở hữu. Persistence giữ `connectionLock → deadLetterExportLock → pathLock → FileLock`, không có cạnh ngược hoặc lock skill bắc qua ResourceManager/DatabaseManager. Không dùng epoch thay cho deathId hay lưu nanoTime vào SQLite.

Hợp đồng hiện hành và các vị trí khác biệt có dẫn chứng theo lớp trong [WP05_00 §5](WP05_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md).
