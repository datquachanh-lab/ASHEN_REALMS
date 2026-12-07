# M3_00 · Kiểm kê Bàn giao & Kiểm toán Mã nguồn Chuyển tiếp sang Milestone 3

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001` Mixed Items, Equipment, Crafting & Enhancement) · Revision 1.0 · 06/12/2026**

**Chế độ thực thi:** `READ-ONLY AUDIT — DESIGN & PLANNING ONLY` (**0** sửa mã nguồn/test/YAML/DB, **0** build/test/Paper, **0** ghi Git).
**Quy ước nhãn phân loại:** `VERIFIED` (đã đọc trực tiếp từ tệp/lệnh), `APPROVED` (Owner đã ký), `PROPOSED` (đề xuất kiến trúc), `PENDING_OWNER` (chờ Owner quyết định), `NOT_VERIFIED` (chưa hiện diện trong repo hoặc chưa kiểm chứng thực tế).

---

## Phần 1 — Đối chiếu Git Local vs GitHub Remote

| Hạng mục | Kết quả quan sát thực tế | Nhãn |
|---|---|---|
| Nhánh & `HEAD` local | `* main f150f01 [origin/main: ahead 2]` | `VERIFIED` |
| Chuỗi commit local gần nhất | `f150f01` (`tag: m2.2-wp03-complete`) -> `f4f4e12` (`tag: m2.2-complete`) -> `4ea2ff5` (`origin/main`) -> `4701ada` (`Initial commit`) | `VERIFIED` |
| Commit gốc (`rev-list --max-parents=0 HEAD`) | `4701ada40b702d3f0a629f2479a71940ecd84141` | `VERIFIED` |
| Remote cấu hình (`git remote -v`) | `origin https://github.com/datquachanh-lab/ASHEN_REALMS.git` (fetch/push) | `VERIFIED` |
| Truy vấn trực tiếp GitHub (`git ls-remote`) | `4ea2ff5fac3f81ca9a6c74ea57b9a1f0df10f6c5 refs/heads/main` (trùng khớp mốc `4ea2ff5` trong Handover; chưa có commit mới hơn trên GitHub) | `VERIFIED` |
| Quan hệ lịch sử Local vs GitHub | **Cùng chung tổ tiên (`4701ada`), KHÔNG phải `unrelated histories`**. Nhánh local `main` đi trước `origin/main` đúng `2` commit (`f4f4e12`, `f150f01`) và có thể fast-forward trực tiếp | `VERIFIED` |
| Trạng thái working tree trước báo cáo | `git status --short` sạch (`0` thay đổi); `3/3` artifact `WP03-S4` khớp SHA-256 | `VERIFIED` |

### Đề xuất Đồng bộ GitHub (`GIT-01` — `PENDING_OWNER`)
- **Option A (`Fast-Forward Push`, khuyến nghị):** `git push origin main --follow-tags` (đẩy thẳng 2 commit `f4f4e12`, `f150f01` và 2 tag `m2.2-complete`, `m2.2-wp03-complete` lên `origin/main` mà không tạo merge commit).
- **Option B (`Giữ local-only`):** Tiếp tục giữ `BASE-08 B` local-only qua hết `M3` rồi đẩy một lượt khi chốt `M3`.

---

## Phần 2 — Kiểm kê `GAD-01` & Kho Asset 3D / Armor QA trên Đĩa

Quét toàn bộ cây thư mục `C:\Users\Admin\Desktop\ASHEN_REALMS` (bỏ qua `target/`, `.git/`, `.backups/`, `.runtime_sandbox/`, `server/`, `test_runtime_server/`):

| Hạng mục | Hiện trạng trong repo | Nhãn |
|---|---|---|
| `design_workspace/` | Chỉ có `design_workspace/M2_2_GAME_DESIGN_COUNCIL/` (16 thư mục con `00_project_baseline` .. `15_wp03_batch_persistence`). **Chưa có** `MASTER_GAME_ART_DESIGN/` (`00_MASTER_BLUEPRINT_ADDENDUM.md`..`08_SOURCE_AND_HANDOVER.md`) và **chưa có** thư mục M3 trước báo cáo này | `VERIFIED` |
| `docs/` | Có `23` tài liệu Markdown từ `M1`, `M2.1`, `M2.2` (`DEVELOPMENT_ROADMAP.md`, `MILESTONE_2_1_BASELINE_FREEZE.md`, `MILESTONE_2_2_HANDOVER_NOTES.md`, ...) | `VERIFIED` |
| Kho Asset 3D & Texture (`.bbmodel`, `.obj`, `.gltf`, `.glb`, `.png`, `.mcmeta`, `resourcepack/`, `assets/`, `models/`, `ACB-01`, Armor QA, Male/Female models) | **Không tồn tại trong cây thư mục dự án** (chỉ tìm thấy `1` tệp `build/wp02-playtest-20261202-221103/world/datapacks/bukkit/pack.mcmeta` `127 B` và `15` tệp JSON runtime playtest trong `build/` + `.vscode/settings.json`) | `NOT_VERIFIED` *(chưa đưa vào repo)* |

---

## Phần 3 — Kiểm toán Mã nguồn `M3_00` & Đánh giá Tác động `M3-CR-001`

### 3.1. Database & Migration (`database/*`)
- **Hiện trạng (`VERIFIED`):**
  - `MigrationRunner.java` (`runPendingMigrations`, lines 36–66) quản lý bảng `schema_migrations(version, description, applied_at)` và chạy tuần tự các `DatabaseMigration` trong transaction từng bước.
  - `V1InitialSchemaMigration.java` (lines 55–80) định nghĩa nguyên văn:
    ```sql
    CREATE TABLE IF NOT EXISTS item_instances (
        instance_id TEXT PRIMARY KEY NOT NULL,
        owner_uuid TEXT NOT NULL,
        template_id TEXT NOT NULL,
        rarity TEXT NOT NULL,
        enhancement_level INTEGER NOT NULL DEFAULT 0,
        unlocked_sockets INTEGER NOT NULL DEFAULT 0,
        broken_sockets INTEGER NOT NULL DEFAULT 0,
        socketed_runes TEXT NOT NULL DEFAULT '[]'
    )
    ```
    cùng `auction_listings(listing_id, seller_uuid, item_instance_id, price, created_at)` và index `idx_item_instances_owner`.
  - `V2CharacterResourcesMigration.java` nâng schema lên `v2`.
- **Tác động `M3-CR-001` (`PROPOSED`):**
  - Có thể thêm `V3ItemsAndEquipmentMigration` (`version = 3`) dùng `ALTER TABLE item_instances ADD COLUMN ...` (hoặc bảng `equipped_items`) mà **không** sửa `V1`/`V2`, giữ tương thích `PRAGMA integrity_check = ok`, `WP01-OPEN-02`, và không ảnh hưởng `CharacterRepository.updateBatch` (`WP-03`, vì bảng `players` giữ nguyên).

### 3.2. Stat System (`stats/*`)
- **Hiện trạng (`VERIFIED`):**
  - `StatManager.java` (lines 23–254) giữ Option A: `calculate(CharacterData)` (lines 68–93) gọi tuần tự `raceModifiers`, `classModifiers`, vòng lặp `for (StatModifierProvider provider : providers)`, và `customModifiers` trước khi gọi `CharacterStats.calculate(...)`.
  - `StatModifierProvider.java` (lines 14–21) cung cấp `getStatModifiers(CharacterData)` và `default getResourceModifiers(CharacterData)` — Pure-Java **0** Bukkit/Paper.
  - `StatModifierSource.java` (line 11) đã khai báo sẵn `EQUIPMENT`.
  - `StatManager.calculateSnapshotOnly(CharacterData)` (lines 63–66) cho phép tính offline/preview không ghi cache hay bắn listener.
- **Tác động M3 (`PROPOSED`):**
  - `EquipmentStatProvider`, `SetBonusStatProvider`, `RuneStatProvider` cài đặt `StatModifierProvider` và đăng ký qua `StatManager.registerProvider(...)` (line 192) giữ nguyên kiến trúc Option A và ranh giới Pure-Java.

### 3.3. Weapon Power & Combat (`skills/*`, `stats/DamageCalculator.java`, `listeners/PaperSkills.java`)
- **Hiện trạng (`VERIFIED`):**
  - `BasicAttackRules.weaponPower(int level)` nằm ở `skills/BasicAttackRules.java` (lines 10–17): trả về `10 / 13 / 18 / 24 / 30` theo mốc level `<5 / <17 / <31 / <46 / >=46`.
  - Toàn bộ callsite (`VERIFIED`):
    1. `SkillDefinition.primaryPowerAtLevel(int level)` (`skills/SkillDefinition.java:16`): khi `slot == 1` trả về `BasicAttackRules.weaponPower(level)`.
    2. `SkillExecutor.base(Cast c)` (`skills/SkillExecutor.java:132`): gọi `c.skill().primaryPowerAtLevel(c.actor().level())`.
    3. `PaperSkills.tutorial(Actor)` (`listeners/PaperSkills.java:271`): truyền `BasicAttackRules.weaponPower(actor.level())` vào `DamageInput.Power(base, actor.stat("STR"), 1)`.
    4. `SkillCoreTest.java:44` (test đơn vị).
  - `DamageCalculator.calculate(...)` (`stats/DamageCalculator.java:12`): `raw = power.base() * (1 + power.stat() * power.scalingRate()) * power.multiplier()`.
- **Nguy cơ cộng trùng (`VERIFIED` risk):**
  - Nếu `Slot 1` cộng thêm Weapon Power vào `StatModifierSource.EQUIPMENT` dưới dạng stat `STR`/`INT` đồng thời lại cộng vào `power.base()`, sát thương sẽ bị nhân kép (`base` tăng *lẫn* `(1 + stat * rate)` tăng). Cần tách bạch: Weapon Power từ vũ khí trang bị thay thế `BasicAttackRules.weaponPower(level)` ở `power.base()` (fallback về `BasicAttackRules.weaponPower(level)` khi chưa trang bị vũ khí M3 hoặc tutorial blade để bảo toàn `655/655` test), còn các chỉ số phụ (`STR`, `INT`, `CRIT`, `DEF`, ...) đi qua `StatModifierSource.EQUIPMENT`.

### 3.4. Hotbar, PDC & Visual Model (`listeners/PaperHotbar.java`, `listeners/SkillHotbar.java`)
- **Hiện trạng (`VERIFIED`):**
  - `PaperHotbar.java` (lines 14–23) khóa chặt 6 PDC keys (`protected`, `hotbar_slot`, `skill_id`, `owner_uuid`, `skill_icon`, `issuance`) và cooldown group `ashenrpg:skill_<skillId>`.
  - `PaperHotbar.material(Binding)` (lines 45–51) ánh xạ cứng `slot == 0` sang `WOODEN_SWORD`, `BOW`, `BLAZE_ROD`, `IRON_SWORD`.
  - `PaperHotbar.matches(...)` & `authentic(...)` (lines 52–63) kiểm tra `stack.getType() == material(b)` và khớp đủ 6 khóa PDC; `SkillHotbar.sync(...)` (lines 30–53) sơ tán item lạ ở slot 0–6 ra 29 ô còn lại (slot 7–35) hoặc drop khi full-bag.
- **Tác động M3 (`PROPOSED`):**
  - Để Slot 1 hiển thị vũ khí M3 thật + `instance_id` + `ItemModel` / `CustomModelData` theo Tier `T1→T7`, cần thêm `item_instance_id` PDC (tùy chọn khi có vũ khí trang bị) và cho phép `PaperHotbar.matches` chấp nhận material/model từ `EquippedWeaponView` thay vì fix cứng 4 `Material`, đồng thời giữ nguyên nhánh mặc định khi chưa trang bị để bảo toàn `SkillHotbarAdapterTest` và `VanillaIsolationAndCooldownTest`.

### 3.5. Durability Hook & Death Penalty (`listeners/PaperCombat.java`, `listeners/DeathPenaltyListener.java`)
- **Hiện trạng (`VERIFIED`):**
  - `PaperCombat.Extensions.durability(SessionKey player)` (`listeners/PaperCombat.java:43`, default no-op).
  - `PaperCombat.Contributions.durability(SessionKey key)` (lines 101–106) đã có cơ chế chống trùng lặp theo `deathIds.applyAsLong(key)` (`Delivery(id, Set<Extensions>)`), đảm bảo mỗi cái chết chỉ trừ độ bền đúng 1 lần trên mỗi provider.
  - Gọi từ `DeathPenaltyListener.restore(SessionKey key)` (`listeners/DeathPenaltyListener.java:57`).
- **Tác động M3 (`PROPOSED`):**
  - `EquipmentDurabilityExtension` chỉ cần cài đặt `PaperCombat.Extensions`, đăng ký qua `PaperCombat.Contributions.register(...)`, và nhận `SessionKey` để trừ độ bền trang bị đang mặc khi chết (và thêm hook trừ độ bền khi đánh/nhận đòn nếu Owner chọn ở M3).

### 3.6. Mob Combat Foundation (`combat/NonPlayerCombatRegistry.java`)
- **Hiện trạng (`VERIFIED`):**
  - `NonPlayerCombatRegistry.java` (lines 7–55) quản lý `Pool(maxHp, maxPoise, armor, resistance)`, `CcDrTracker.State`, `PoiseManager.State`, `stunned`/`rooted` deadlines và `lastGeneration` chống stale spawn. Hoàn toàn tách biệt player state, sẵn sàng làm biên bàn giao sạch sang M4.

### 3.7. Tài nguyên YAML (`src/main/resources/*.yml`)
- **Hiện trạng (`VERIFIED`):**
  - `plugin.yml` (v`${project.version}`, `api-version: '1.21.4'`), `config.yml` (`496 B`), `config/stats.yml` (`1152 B`), `config/classes.yml` (`1210 B`), `config/races.yml` (`1589 B`), `config/skills.yml` (`23200 B`).
  - Chuẩn cấu trúc YAML dùng kebab-case (`base-stats`, `resource-policy.max-change`, `dirty-save-interval-seconds`), phù hợp để bổ sung `config/items.yml`, `config/recipes.yml`, `config/enhancement.yml` ở M3 mà không sửa các YAML cũ.

---

## Phần 4 — Danh mục Câu hỏi Quyết định (`PENDING_OWNER`) cho `M3-CR-001` & `M3_06`

| Mã | Chủ đề | Option A | Option B | Tác động kỹ thuật |
|---|---|---|---|---|
| **`GIT-01`** | Đồng bộ GitHub `origin/main` (`4ea2ff5`) | Fast-forward `git push origin main --follow-tags` (đẩy `f4f4e12`, `f150f01`, tag `m2.2-complete`, `m2.2-wp03-complete`). | Giữ local-only qua M3 rồi push một lượt. | Quyết định đồng bộ remote cho ChatGPT/CI đọc nhánh `main`. |
| **`M3-Q01`** | Lưu `tier`, `durability`, `max_durability` trong SQLite | Thêm migration `V3` (`ALTER TABLE item_instances ADD COLUMN tier/durability/max_durability`). | Mã hóa Tier vào `template_id` (ví dụ `iron_blade_t3`) và giữ DDL `V1`. | A sạch schema, query dễ, tách bạch định danh template khỏi cấp Tier. |
| **`M3-Q02`** | Số phận cơ chế `+0..+10` cũ (`enhancement_level`, Pity, 5:1) | `SUPERSEDED`: giữ cột `enhancement_level = 0` trong DB để tương thích ngược, bỏ gameplay `+0..+10`. | Giữ song song cả Tier `T1..T7` và `+0..+10`. | A loại bỏ trùng lặp tiến trình nâng cấp theo đúng `M3-CR-001`. |
| **`M3-Q03`** | Quy tắc nâng Tier `T1 -> T7` bằng đá cường hóa | Thành công `100%` (không vỡ đồ, không Pity), dùng đá tương ứng từng bậc Tier (`T2..T7` hoặc 1 dòng đá tăng số lượng). | Có tỷ lệ thất bại / giáng cấp hoặc cần đá bảo vệ. | Quyết định UI/logic `Blacksmith` và kinh tế drop vật liệu. |
| **`M3-Q04`** | Quan hệ Dual Material Crafting vs Nâng Tier | Mỗi tầng chế tạo **T1** (hoặc Tier mở khóa của tầng) rồi nâng dần **T1->T7** bằng đá. | Mỗi tầng chế tạo thẳng trang bị ở Tier tương ứng của tầng đó (không cần nâng từ T1). | Quyết định vòng lặp gameplay giữa đi tháp lấy nguyên liệu và nâng cấp. |
| **`M3-Q05`** | Nối `BasicAttackRules.weaponPower` với vũ khí M3 | Vũ khí trang bị cung cấp `power.base()` thay `BasicAttackRules.weaponPower(level)` (fallback về `BasicAttackRules` khi chưa mặc vũ khí M3). | Cộng dồn `BasicAttackRules.weaponPower(level) + weaponPower`. | Cả 2 đều tránh cộng trùng `StatModifierSource.EQUIPMENT`, A chuẩn RPG theo gear. |
| **`M3-Q06`** | Công thức `Rarity (1.00x..1.75x) × Tier (T1..T7)` & số dòng vũ khí/class | Cố định công thức nhân `base * tierMult * rarityMult` và chốt `1`–`2` dòng vũ khí cốt lõi/class ở M3 (tổng `<= 4`–`8` template). | Mở full `3` dòng vũ khí/class (`588` biến thể) ngay từ M3. | A khớp thực tế asset chưa có trong repo, dễ cân bằng DPS. |
| **`M3-Q07`** | Phạm vi Dual Material Crafting (`Material A + B`) | Giai đoạn đầu M3 chỉ chế tạo **Vũ khí + 4 mảnh Giáp** (chưa có phụ kiện), có phí Gold, Rarity roll ngẫu nhiên hoặc mặc định Common/Uncommon. | Chế tạo toàn bộ cả Vũ khí, Giáp, Phụ kiện ngay trong M3. | Quyết định khối lượng recipe YAML và UI chế tạo. |
| **`M3-Q08`** | Thứ tự triển khai `M2.3` (Appearance Prototype) vs `M3` | Chạy `M3` Backend/Core (Pure-Java + DB + Stats + Crafting) trước/song song, tách `M2.3` ResourcePack/3D khi Owner đưa asset vào repo. | Chờ hoàn tất `M2.3` và asset 3D vào repo rồi mới triển khai `M3`. | A không bị nghẽn tiến độ lập trình khi asset 3D chưa nằm trong repo. |
