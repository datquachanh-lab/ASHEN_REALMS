# ASHEN REALMS — MAIN QUESTLINE, LORE, FACTIONS & 4 ENDINGS BLUEPRINT

**Ngày lập:** 17/12/2026 · **Phạm vi:** Lựa chọn 2 (Bàn giao M4/M5 cho Codex)  
**Liên kết dữ liệu chuẩn:** `m4_quests_progression.yml` · `m4_mobs_registry.yml` · `items.yml` (`mat_floor_01..14`).

---

## 1. Hợp đồng Mở khóa Tầng (4-Gate Floor Unlock Contract)

Để mở khóa vĩnh viễn tầng `N + 1` (từ Tầng 1 → Tầng 7, và Tầng 7 → The Eternal Nexus), người chơi phải đạt **đồng thời 4 điều kiện**:

| Cổng | Điều kiện | Cơ chế xác minh trong AshenRPG Core |
| :---: | :--- | :--- |
| **Gate 1** | **Level** | Đạt mốc cấp độ tối thiểu của tầng (`W01→W02: Lv.8`, `W02→W03: Lv.16`, `W03→W04: Lv.23`, `W04→W05: Lv.30`, `W05→W06: Lv.37`, `W06→W07: Lv.45`, `W07→Nexus: Lv.50`) |
| **Gate 2** | **Main Quest** | Hoàn thành nhiệm vụ chính tuyến bước 4 của tầng (đủ điều kiện nhận `Challenge Key`) |
| **Gate 3** | **World Guardian** | Tham gia hợp lệ (gây sát thương / hỗ trợ trong arena) và hạ gục World Guardian (Solo hoặc Party ≤ 5 người) |
| **Gate 4** | **Floor Seal** | Sở hữu `floor_0N_seal` (cấp tự động vào progression SQLite sau khi hạ Boss khi đã đạt Gate 2) |

---

## 2. Tuyến Nhiệm vụ Chính tuyến 7 Tầng (35 Main Quests + Finale)

Mỗi tầng tuân theo **nhịp 5 nhiệm vụ chuẩn** gắn liền với vòng lặp RPG (Khám phá → Săn quái → Rèn/Nâng cấp tại Lò Rèn M3 → Săn Tinh Anh/Mini Boss lấy Chìa Khóa → Chinh phục World Guardian nhận Thánh Tích):

### Tầng 1 — Valthera (`Lv. 1–8` · Thánh Tích: **Solar Heart**)
1. **`q_w01_01` — Dấu Ấn Tỉnh Thức:** Nói chuyện với Chỉ huy Aldric tại Dawnwatch, chọn Class & trang bị vũ khí đầu tiên ở ô 1.
2. **`q_w01_02` — Bóng Đen Đồng Cỏ:** Hạ 8 quái Normal tại Đồng cỏ Tro Tàn (`valthera_ashen_wolf` / `valthera_ash_boar`) và thu 4 `mat_floor_01` + 2 `mat_floor_02`.
3. **`q_w01_03` — Lò Rèn Chiến Binh:** Ghé Thợ Rèn Dawnwatch, chế tạo 1 món T1 và nâng cấp lên T2 bằng `stone_t1` (dạy người chơi toàn bộ vòng lặp M3 Blacksmith).
4. **`q_w01_04` — Dấu Vết Kẻ Phản Thệ:** Hạ 2 Elite (`valthera_oathbreaker_knight` / `valthera_mercenary_halberdier`) và 1 Mini Boss tầng 1 → nhận **`Challenge Key W01`**.
5. **`q_w01_05` — Thử Thách Hộ Vệ Sa Ngã:** Vào Thánh điện phía Nam, đánh bại **World Guardian `valthera_fallen_guardian`** → nhận `floor_01_seal` + **`Solar Heart`**, mở khóa Tầng 2 (`Sylvaris`).

### Tầng 2 — Sylvaris (`Lv. 9–16` · Thánh Tích: **Verdant Seed**)
1. **`q_w02_01` — Lời Thì Thầm Cổ Thụ:** Gặp Trưởng lão Lyra tại Aethelgard, điều tra nguồn hủ hóa trong rừng.
2. **`q_w02_02` — Mầm Bệnh Trong Sương:** Hạ 10 quái Normal rừng sâu, thu `mat_floor_03` & `mat_floor_04`.
3. **`q_w02_03` — Lực Lượng Cổ Ngữ:** Nâng trang bị lên T3 (`stone_t2`) và khảm tối thiểu 1 Rune tại Lò Rèn.
4. **`q_w02_04` — Săn Lùng Thủ Lĩnh Rừng:** Hạ 3 Elite (`sylvaris_elder_treant` / `sylvaris_canopy_wyvern`) + 1 Mini Boss (`sylvaris_archdruid_queen` hoặc tương đương) → nhận **`Challenge Key W02`**.
5. **`q_w02_05` — Trái Tim Đại Ngàn:** Hạ **World Guardian `sylvaris_ancient_forest_warden`** → nhận `floor_02_seal` + **`Verdant Seed`**, mở khóa Tầng 3.

### Tầng 3 — Khazrund / Khaz Drumm (`Lv. 17–23` · Thánh Tích: **Tidal Crown**)
1. **`q_w03_01` — Tiếng Búa Lòng Núi:** Gặp Đại Sư Rèn Borin tại Ironhearth, khôi phục lò dẫn nhiệt tầng 3.
2. **`q_w03_02` — Quặng Đen & Hơi Nóng:** Hạ 12 quái Normal hầm mỏ/cổ máy, thu `mat_floor_05` & `mat_floor_06`.
3. **`q_w03_03` — Hợp Đá Lò Rèn:** Dùng tính năng Ghép đá 5:1 tại Lò Rèn tạo `stone_t3` và nâng vũ khí lên T4.
4. **`q_w03_04` — Trái Tim Cổ Máy:** Hạ 3 Elite + 1 Mini Boss (`khazdrumm_furnace_behemoth` / `khazdrumm_clockwork_sovereign`) → nhận **`Challenge Key W03`**.
5. **`q_w03_05` — Người Khổng Lồ Đá Quý:** Hạ **World Guardian `khazdrumm_iron_colossus`** → nhận `floor_03_seal` + **`Tidal Crown`**, mở khóa Tầng 4.

### Tầng 4 — Drak'Gor (`Lv. 24–30` · Thánh Tích: **Ember Core**)
1. **`q_w04_01` — Lời Thề Thảo Nguyên:** Gặp Tù Trưởng Krag tại Sunfang, vượt qua nghi thức công nhận chiến binh.
2. **`q_w04_02` — Bão Cát & Xương Thú:** Hạ 14 quái Normal hoang mạc, thu `mat_floor_07` & `mat_floor_08`.
3. **`q_w04_03` — Giáp Hộ Vệ Bộ Lạc:** Kích hoạt Set Bonus tối thiểu 4 món `Ashen Sentinel` (T4→T5).
4. **`q_w04_04` — Huyết Chiến Thủ Lĩnh:** Hạ 4 Elite + 1 Mini Boss (`drakgor_warlord_chieftain` / `drakgor_bone_leviathan`) → nhận **`Challenge Key W04`**.
5. **`q_w04_05` — Quái Thú Nguyên Thủy:** Hạ **World Guardian `drakgor_primal_behemoth`** → nhận `floor_04_seal` + **`Ember Core`**, mở khóa Tầng 5.

### Tầng 5 — Noctharis (`Lv. 31–37` · Thánh Tích: **Soul Prism**)
1. **`q_w05_01` — Ngọn Nến Trong Sương:** Gặp Giám mục Seraphina tại Duskveil, giải mã bia đá bóng tối của Noctyra.
2. **`q_w05_02` — Tiếng Chuông Vong Linh:** Hạ 15 quái Normal nghĩa địa/phố cổ, thu `mat_floor_09` & `mat_floor_10`.
3. **`q_w05_03` — Khắc Ấn Chống Nguyền:** Nâng vũ khí chính lên T5 (`stone_t4`/`stone_t5`) và trang bị đủ 6 món kích hoạt Set Bonus 6/6.
4. **`q_w05_04` — Bốn Hộ Vệ Thánh Đường:** Hạ 4 Elite + 1 Mini Boss (`noctharis_cathedral_reaper` / `noctharis_iron_ophanim`) → nhận **`Challenge Key W05`**.
5. **`q_w05_05` — Lời Sấm Mạng Che:** Hạ **World Guardian `noctharis_veiled_prophet`** → nhận `floor_05_seal` + **`Soul Prism`**, mở khóa Tầng 6.

### Tầng 6 — Draconis (`Lv. 38–45` · Thánh Tích: **Moon Fragment**)
1. **`q_w06_01` — Khúc Ca Hắc Diện Thạch:** Gặp Long Kỵ Sĩ Vaelor tại Scalewatch, nghe sự thật về giao ước của Ignar.
2. **`q_w06_02` — Bão Tố Tứ Nguyên Tố:** Hạ 16 quái Normal núi lửa/tinh thể, thu `mat_floor_11` & `mat_floor_12`.
3. **`q_w06_03` — Rèn Luyện Huyền Thoại:** Nâng trang bị lên T6 (`stone_t5`) và tối ưu hóa 3 ô Rune vũ khí.
4. **`q_w06_04` — Chế Ngự Tứ Long Vệ:** Hạ 4 Elite + 1 Mini Boss (`draconis_ignis_hydra` / `draconis_tempest_sovereign`) → nhận **`Challenge Key W06`**.
5. **`q_w06_05` — Long Chúa Huyết Viêm:** Hạ **World Guardian `draconis_crimson_dragon_lord` (IGNARION)** → nhận `floor_06_seal` + **`Moon Fragment`**, mở khóa Tầng 7.

### Tầng 7 — Aetherion (`Lv. 46–50+` · Thánh Tích: **Celestial Sigil**)
1. **`q_w07_01` — Ngưỡng Cửa Tinh Giới:** Gặp Sứ Giả Solis tại Solis Sanctum, hợp nhất 6 Thánh Tích trước đó vào Thần Ấn.
2. **`q_w07_02` — Ánh Sáng Rạn Nứt:** Hạ 18 quái Normal thiên giới, thu `mat_floor_13` & `mat_floor_14`.
3. **`q_w07_03` — Vũ Khí Thăng Hoa (T7):** Ghép 5 `stone_t6` → `stone_t7` và nâng vũ khí chủ lực lên **Tier 7**.
4. **`q_w07_04` — Tòa Án Hoàng Đạo:** Hạ 5 Elite + 2 Mini Boss (`aetherion_fallen_archangel`, `aetherion_cosmic_orrery` hoặc tương đương) → nhận **`Challenge Key W07`**.
5. **`q_w07_05` — Thần Khởi Nguyên Thức Tỉnh:** Hạ **World Guardian `aetherion_celestial_sentinel` (AETHERION)** 3 giai đoạn → nhận `floor_07_seal` + **`Celestial Sigil`**, mở cánh cổng **The Eternal Nexus — Quyết định Vận mệnh Elarion**.

---

## 3. 7 Nhiệm vụ Chủng tộc (Racial Heritage Quests)

Mỗi chủng tộc mở khóa 1 chuỗi nhiệm vụ bản sắc riêng tại tầng tương ứng với cội nguồn của mình (thưởng Danh hiệu, Ngoại trang/Phụ kiện danh dự và Gold/Stone):
1. **Human (`q_race_human` · Tầng 1 Valthera):** *Lời Thề Thành Dawnwatch* — Truy tìm lá cờ cổ của Vương triều đầu tiên.
2. **High Elf (`q_race_high_elf` · Tầng 2 Sylvaris):** *Giọt Sương Vĩnh Cửu* — Thanh tẩy hồ linh lực bị hủ hóa.
3. **Dwarf (`q_race_dwarf` · Tầng 3 Khazrund):** *Búa Thần Khaz Drumm* — Khôi phục bản vẽ rèn cổ thất truyền.
4. **Beastfolk (`q_race_beastfolk` · Tầng 4 Drak'Gor):** *Tiếng Gầm Đầu Đàn* — Săn đơn độc một Hoàng Thú Tinh Anh mà không dùng hồi máu.
5. **Umbrakin (`q_race_umbrakin` · Tầng 5 Noctharis):** *Bóng Đêm Không Chủ* — Xóa bỏ khế ước bóng tối tại tháp chuông cổ.
6. **Drakari (`q_race_drakari` · Tầng 6 Draconis):** *Huyết Mạch Cổ Long* — Vượt qua thử thách lửa nguyên thủy của Ignar.
7. **Seraphim (`q_race_seraphim` · Tầng 7 Aetherion):** *Đôi Cánh Gãy* — Tìm lại ký ức về cuộc phong ấn Aetherion hàng ngàn năm trước.

---

## 4. 6 Phe phái & 4 Kết cục Server (The Eternal Nexus Finale)

Khi đạt `Lv. 20+`, người chơi chọn đồng hành cùng 1 trong **6 Phe phái** (tích lũy Danh vọng từ Nhiệm vụ ngày, Boss tầng và Hiến nạp nguyên liệu). Tổng lựa chọn của cộng đồng / tổ đội khi hoàn tất trận **Aetherion Phase 3** sẽ kích hoạt **1 trong 4 Kết cục Server**:

| Kết cục Server | Phe phái dẫn dắt | Lựa chọn cốt truyện tại The Eternal Nexus | Hiệu ứng Thế giới (Season/Cycle) |
| :--- | :--- | :--- | :--- |
| **Ending I — Eternal Seal** *(Phong Ấn Vĩnh Cửu)* | `The Dawn Covenant` · `The Verdant Circle` | Hy sinh 7 Thánh Tích để khóa chặt Aetherion thêm ngàn năm | Thế giới ổn định, tăng buff phòng thủ & hồi phục toàn server |
| **Ending II — Shattered Rebirth** *(Tái Sinh Trong Tro Tàn)* | `The Ashen Choir` | Giải phóng hoàn toàn Aetherion để đốt cháy trật tự cũ | Mở chế độ **Ashen Hardcore / World Event Tro Tàn** (+tỷ lệ rơi đá) |
| **Ending III — Divine Ascension** *(Thần Quyền Mới)* | `The Arcane Conclave` · `The Dragon Throne` | Hấp thụ lõi Aetherion để kẻ chiến thắng kế thừa quyền năng Thần | Mở khóa Danh hiệu tối thượng & Buff sát thương nguyên tố toàn server |
| **Ending IV — Mortal Freedom** *(Tự Do Phàm Trần)* | `The Veiled Order` | Phá hủy cả Tháp Vĩnh Hằng lẫn Xiềng Xích của Thất Thần | Giải phóng Elarion khỏi mọi lời nguyền, mở **Endless Tower Mode** |
