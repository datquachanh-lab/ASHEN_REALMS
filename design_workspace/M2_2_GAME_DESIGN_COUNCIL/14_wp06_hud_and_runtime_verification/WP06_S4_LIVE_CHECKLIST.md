# WP06_S4 · Hướng dẫn Thực thi & Thu thập Bằng chứng 2 Client Thật

**ASHEN REALMS: THE ETERNAL TOWER · Milestone 2.2c · WP06-S4-A · 04/12/2026**

> [!IMPORTANT]
> Tài liệu này dùng cho Owner / QA chạy kiểm chứng trên **2 Minecraft client 1.21.4 thật** theo `Q19 = B` và `Q22 = B`. **KHÔNG** đánh dấu `WP06-QA-13` hoặc `WP06-QA-14` là `PASS` cho tới khi thu thập đủ log server + ảnh chụp có timestamp từ cả 2 client vào `S4_EVIDENCE/`.

---

## 1. Thông tin Kết nối & Khởi động Sandbox

- **Thư mục sandbox:** `.runtime_sandbox/wp06_s4_20261204_130304/`
- **Script khởi động:** `start_s4_sandbox.bat` (hoặc `start_s4_sandbox.ps1`) — chạy `java -Xms1G -Xmx2G -jar paper-1.21.4.jar --nogui`, tự sao lưu `logs/latest.log` và `ashen_realms.db` vào `S4_EVIDENCE/` sau khi gõ `stop`.
- **Địa chỉ kết nối:** `127.0.0.1:25568`
- **Phiên bản Minecraft:** `1.21.4` (`online-mode=false`, `pvp=true` server-level / `pvp-enabled: false` trong `combat.yml`).
- **Staging JAR:** `plugins/AshenRPG-wp06-s3-staging.jar` (`SHA-256: 0EEE735949AEF8D267C420B7FB749A60178787AF3187DC6011F6139DF4B286B1`).
- **2 Client thử nghiệm (mở 2 launcher offline khác UUID/tên):**
  - **Client 1:** `AshenTester1` (OP hoặc dùng console cấp lệnh)
  - **Client 2:** `AshenTester2`

### Lệnh chuẩn bị nhanh trên Console (sau khi 2 client vào server)

```text
op AshenTester1
ashen admin setrace AshenTester1 high_elf
ashen admin setclass AshenTester1 vanguard
ashen admin tutorial AshenTester1 true
ashen admin setlevel AshenTester1 10

ashen admin setrace AshenTester2 human
ashen admin setclass AshenTester2 warden
ashen admin tutorial AshenTester2 true
ashen admin setlevel AshenTester2 10
```

> **Lưu ý về World & Provider (`WP06-R06`):**
> - Sandbox cấu hình `world_eternal_nexus` (Safe Zone) và `floor_01_valthera` / `floor_1` (Managed Combat World). Dùng lệnh vanilla `/execute in minecraft:world_eternal_nexus run tp ...` hoặc `/mv tp` (nếu có plugin world) / tạo world phụ `floor_01_valthera` & `world` (Unmanaged) để kiểm tra chuyển world.
> - **Ghi chú trung thực về External Providers:** Trên bản staging độc lập chưa có plugin ngoài đăng ký `Duel` allow hay `Arena` allow động. Do đó:
>   - PvE mặc định + chặn PvP khi `pvp-enabled: false` + Arena VETO (`/tag <player> add ashen.arena`) kiểm chứng được ngay.
>   - Nếu chưa có provider Duel/Arena allow ngoài lúc chạy S4, phải giữ `WP06-QA-14` ở trạng thái **`PARTIAL`** theo đúng `Q22 B` (không đánh `PASS` khi nhánh allow của provider chưa chạy thật).

---

## 2. Kịch bản Kiểm chứng 4 Nhóm & Danh mục Bằng chứng (`Q22 B`)

### Nhóm 1 · Hotbar, PDC & Visual Cooldown (`WP06-QA-13`)
- **Thư mục ảnh:** `S4_EVIDENCE/group1_hotbar_pdc/`
- **Thao tác trên Client 1 (`AshenTester1`):**
  1. Lấp đầy 36 ô túi đồ bằng item thường (đất/đá), sau đó dùng `/ashen admin setclass AshenTester1 vanguard` rồi `ashen admin reset` / chọn lại class để kiểm tra sơ tán đồ toàn stack (không mất/nhân stack).
  2. Thử nhấn `Q` / `Ctrl+Q`, `F` (swap offhand), nhấn phím số `1..7` vào chest/hopper, kéo thả trong inventory, craft, bundle, item frame, armor stand.
  3. Kiểm tra ô `8–9` (utility slot) dùng bình thường; các ô kỹ năng cùng chất liệu `AMETHYST_SHARD` (ví dụ `Shield Bash` và `Iron Wall`) khi thi triển chỉ phủ overlay `UseCooldownComponent` (`ashenrpg:skill_<id>`) lên đúng 1 ô skill vừa dùng.
- **Ảnh chụp & đối chứng:**
  - `g1_c1_fullbag_sync.png` (trước/sau sync khi đầy 36 ô)
  - `g1_c1_cooldown_group.png` (2 icon `AMETHYST_SHARD` nhưng chỉ 1 ô có đồng hồ hồi)

### Nhóm 2 · Movement, Geometry & Mob (`WP06-QA-13`)
- **Thư mục ảnh:** `S4_EVIDENCE/group2_movement_geometry_mob/`
- **Thao tác (ở world combat `floor_01_valthera` hoặc world managed):**
  1. Nhấn `F` / double-`Shift` để Dodge ở các góc nhìn pitch `+90°` và `-90°`, kiểm tra `STA` giảm và ActionBar hiện `IFRAME`. Nhảy từ độ cao `25 block` (hoặc trên thang/nước) để kiểm tra `fallDistance` / né.
  2. Dùng `Shadow Step` (chọn `umbrakin` + `ranger`/`arcanist` tùy skill) vào tường, song sắt, bậc chênh cao `1.50 block` (hợp lệ) vs `1.51 block` (bị chặn, `0` STA/CD), và khi gắn `/tag AshenTester1 add ashen.arena` (Arena VETO -> bị chặn).
  3. Spawn 2 mob thử nghiệm:
     - Có PDC poise: `/summon minecraft:zombie ~ ~ ~ {BukkitValues:{"ashenrpg:max_poise":120.0d}}`
     - Không có PDC poise: `/summon minecraft:zombie ~ ~ ~`
     Đánh cả 2 mob bằng Client 1 & quan sát cùng Client 2: kiểm tra `MobEntityHealth` đồng bộ, `1` impact chỉ trừ `1` lần HP/Poise.
- **Ảnh chụp:** `g2_c1_dodge_pitch.png`, `g2_c1_shadowstep_ledge.png`, `g2_c1_c2_mob_combat.png`.

### Nhóm 3 · Isolation, Death & 20-Heart HUD (`WP06-QA-14`)
- **Thư mục ảnh:** `S4_EVIDENCE/group3_isolation_death_hud/`
- **Thao tác:**
  1. Trên `AshenTester1` ở world managed: ăn Golden Apple, uống Potion hồi máu, cầm Totem of Undying, đứng cạnh Beacon Regeneration, chịu sát thương lửa rồi chịu đòn đánh. Quan sát **không** có hồi máu Vanilla, Totem **không** kích hoạt, Gapple **không** cộng tim vàng Vanilla.
  2. Dùng `/ashen admin resource AshenTester1 consume HP <gần_max>` để đưa RPG HP về `0.001` → xác nhận thanh tim giữ sàn dương tối thiểu `0.5` (`1/2` tim), ActionBar hiển thị `HP ...` khớp.
  3. Bật buff khiên (`Sacred Shield` / `Arcane Shield`) → xác nhận tim vàng absorption hiện tối đa `9.0` điểm (`4.5` tim vàng) và ActionBar hiện `(+<shd>)`; phá khiên rồi đánh tiếp.
  4. Cho `AshenTester1` chết (HP về `0`), **ngắt kết nối ngay tại màn hình Death Screen** rồi đăng nhập lại (`aliveJoin` HP=0) → xác nhận teleport về Sanctuary, phục hồi tài nguyên, chỉ phạt XP **1 lần**, `1` `deathId`, và thanh tim/HUD chỉ bật lại **sau** khi restore hoàn tất.
- **Ảnh chụp:** `g3_c1_tiny_hp_floor.png`, `g3_c1_shield_hearts.png`, `g3_c1_death_rejoin_sanctuary.png`.

### Nhóm 4 · Policy, Safe Zone & Solo Fallback (`WP06-QA-14`)
- **Thư mục ảnh:** `S4_EVIDENCE/group4_policy_solo_lifecycle/`
- **Thao tác với 2 Client (`AshenTester1` & `AshenTester2`):**
  1. Ở `world_eternal_nexus` (Safe Zone): 2 client đánh nhau / cast AoE → xác nhận không gây sát thương (PvE/Safe).
  2. Ở `floor_01_valthera` (Managed Combat): kiểm tra đánh nhau mặc định bị chặn khi `pvp-enabled: false`; test các kỹ năng solo fallback của `Warden` (`Healing Light`, `Sacred Shield`, `Purifying Wave`, `Guardian Bond`, `Divine Sanctuary`, `Celestial Blessing`) cạnh người lạ (`AshenTester2`) → người lạ không nhận nhầm buff/shield, `Divine Sanctuary` không stack.
  3. Chuyển `AshenTester1` từ world managed sang world unmanaged (`world`) → xác nhận `MAX_HEALTH`, `healthScale` hoàn trả nguyên vẹn và ActionBar HUD tắt sạch; quay lại world managed → HUD & 20-Heart bật lại đúng đời mới.
- **Ảnh chụp:** `g4_c1_c2_safe_nexus.png`, `g4_c1_c2_solo_fallback.png`, `g4_c1_unmanaged_world_restore.png`.

---

## 3. Quan sát Kết nối Thật cho `WP06-QA-12` (`Q21 A`)

Trong khi 2 client đứng yên (`idle` `10 s`) và giao tranh liên tục (`burst` `5 s`):
- Ghi nhận cảm quan thực tế ActionBar không nhấp nháy, không trễ phản hồi quá `1` tick (`<= 50 ms`) khi đổi HP/Shield/Stagger/CD.
- Sau khi hoàn tất, gõ `stop` trên console để `start_s4_sandbox` lưu `s4_server_<timestamp>.log` và `ashen_realms_s4_<timestamp>.db` vào `S4_EVIDENCE/`, sau đó gửi lại kết quả để tổng hợp **`WP06-S4-B`** và mở cổng **`WP06-S5`**.
