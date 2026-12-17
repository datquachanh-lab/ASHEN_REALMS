# ASHEN REALMS — WORLD 01–07 DETAILED MAP, CITY & SAFE ZONE BLUEPRINT

**Ngày lập:** 17/12/2026 · **Phạm vi:** Lựa chọn 2 (Bàn giao M4/M5 cho Codex & Map Builders)  
**Ngân sách:** `0 VNĐ` (Hybrid: Vanilla 1.21.4 block palettes + cấu trúc tự dựng/public hợp lệ)  
**Đồng bộ tuyệt đối với:** `asset_workspace/m4_mobs/config/m4_spawn_rules.yml` (161 quái vật đã LOCK) & `src/main/resources/config/items.yml` (14 nguyên liệu `mat_floor_01..14`).

---

## 1. Kiến trúc không gian chuẩn cho cả 7 Thế giới (Spatial Contract)

Mỗi thế giới là một world Paper độc lập (`world_01` → `world_07`, cộng thêm hub `world_nexus`), kích thước vùng chơi chuẩn **`2,000 × 2,000` blocks** (tâm `(0, y, 0)`, giới hạn `worldborder = 2000`), chia làm **4 vòng đồng tâm** để tối ưu Dynamic Spawn (`18–44` blocks quanh người chơi, tối đa `6` quái/người, trần `120` entity/world):

```
                       [NORTH: VÙNG ELITE & MINI BOSS #1–#2]
                                        ▲
                                        │ (r = 550..900)
[WEST: VÙNG FARM & DI TÍCH] ◄── [TÂM (0,0): THÀNH PHỐ AN TOÀN r=120] ──► [EAST: VÙNG HOANG DÃ TÀI NGUYÊN]
        (r = 140..550)                  │                                        (r = 140..550)
                                        ▼
                        [SOUTH: CỔNG BOSS SANCTUM (r = 750..950)]
```

### Quy chuẩn Thành phố Trung tâm — Safe Zone (`r = 120 blocks`)
Mọi thành phố trung tâm ở cả 7 tầng đều bảo đảm **6 điểm dịch vụ cố định** (tọa độ tương đối quanh điểm hồi sinh `(0, y, 0)`):
1. **Sanctuary Waystone Plaza `(0, y, 0)`:** Điểm hồi sinh khi tử trận & cổng dịch chuyển về **The Nexus** / tầng đã mở khóa.
2. **Royal Blacksmith Forge `(+32, y, -18)`:** NPC Thợ Rèn mở `/ashen blacksmith` (Chế tạo T1, Nâng Tier T1→T7, Sửa chữa, Khảm Rune, Ghép đá 5:1, Xem chỉ số).
3. **Quest & Lore Hall `(-32, y, -18)`:** NPC Chính tuyến tầng (Main Quest Giver) + Bảng nhiệm vụ phe phái.
4. **Bazaar & Supply Quarter `(+28, y, +26)`:** Thương nhân vật phẩm cơ bản, mua/bán, điểm `/trade`.
5. **Guild & Storage Vault `(-28, y, +26)`:** Kho cá nhân, quản trị Guild, bảng xếp hạng.
6. **Guardian Gatekeeper Shrine `(0, y, +92)`:** Cổng phía Nam dẫn ra đường tới **World Guardian Sanctum**, nơi kiểm tra `Challenge Key` và lập Party tối đa 5 người.

**Quy tắc kỹ thuật Safe Zone (`r ≤ 120`):**
- `safe_zone_no_spawn: true` — Dynamic Spawn tuyệt đối không sinh quái bên trong.
- `pvp: false` — Cấm PvP trong thành phố; quái đuổi theo từ ngoài sẽ reset aggro tại ranh giới `r = 125`.
- Toàn bộ NPC sử dụng bất tử (`invulnerable: true`, `ai: false`) và hỗ trợ gắn model 3D BetterModel ở Chặng 3.

---

## 2. The Nexus — Hub Trung tâm Liên tầng (`world_nexus`)

- **Chủ đề:** Đại sảnh Tháp Vĩnh Hằng lơ lửng giữa hư không ánh vàng cổ đại (`Quartz`, `Deepslate Tiles`, `Gilded Blackstone`, `Sea Lantern`, `Gold Block`).
- **Tọa độ chính:**
  - Spawn & Thần Ấn Đài `(0, 100, 0)`: Nơi người chơi mới hoàn tất Tạo nhân vật (7 Race × Male/Female × 4 Class) và bước vào Cổng Tầng 1 (`Valthera`).
  - **7 Cổng Dịch chuyển Tầng** xếp hình bán nguyệt (`r = 42`): Chỉ mở khi người chơi thỏa mãn đủ 4 điều kiện (Level + Main Quest + Boss + Floor Seal).
  - **Khu Đấu giá (`/ah`), Sảnh 6 Phe phái & Đài Thánh Tích (7 Divine Relics):** Hiển thị tiến độ 7 Thánh Tích mở đường vào **The Eternal Nexus (Trận chiến Aetherion)**.

---

## 3. Thiết kế chi tiết 7 Thế giới (World 01 → World 07)

### WORLD 01 — VALTHERA (`world_01` · Valoria · Lv. 1–8 · **M4 VERTICAL SLICE ƯU TIÊN #1**)
- **Chủ đề mỹ thuật:** Vương quốc trung cổ bị tro tàn bao phủ — đồng cỏ xám, tường thành đổ nát, rừng sồi cổ, trại lính đánh thuê.
- **Bảng vật liệu Vanilla 1.21.4:** `Stone Bricks`, `Mossy Cobblestone`, `Spruce Planks`, `Oak Logs`, `Podzol`, `Coarse Dirt`, `Lantern`, `Campfire`.
- **Thành phố an toàn:** **Thành trì Dawnwatch (`r = 120`)** — tường đá trung cổ 4 cổng, quảng trường Thánh Hỏa ở tâm `(0, 65, 0)`.
- **Nguyên liệu tầng (M3 Canonical):** `mat_floor_01` (*Ashen Iron Shard*) · `mat_floor_02` (*Mossy Stone Core*) · Đá `stone_t1`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 1A — Đồng cỏ Tro Tàn (Đông, `r=140..480`, Lv.1–3):** `valthera_rusted_rat`, `valthera_scavenger_crow`, `valthera_ash_boar`, `valthera_rotting_hound`, `valthera_moss_crawler`, `valthera_pebble_golem`.
  - **Zone 1B — Phế tích Tiền đồn (Tây, `r=140..520`, Lv.3–6):** `valthera_ashen_wolf`, `valthera_timber_bear`, `valthera_fallen_militia`, `valthera_hollow_archer`, `valthera_starving_brigand`, `valthera_ash_cultist`.
  - **Zone 1C — Doanh trại Phản đồ & Rừng Gai (Bắc, `r=520..820`, Lv.5–8 · Elite & Mini Boss):**
    - *Elite:* `valthera_briar_stalker`, `valthera_hollow_sharpshooter`, `valthera_mercenary_halberdier`, `valthera_moss_sentinel`, `valthera_oathbreaker_knight`, `valthera_runic_warden_corrupt`.
    - *Mini Boss Lairs (4 điểm cố định + Dynamic 0.5%):* `valthera_armored_warbear` (`-420, 65, -620`), `valthera_crimson_executioner` (`+380, 65, -650`), `valthera_gilded_warhound` (`-640, 65, +120`), `valthera_wardstone_colossus` (`+640, 65, +140`).
  - **Zone 1D — Thánh điện Hộ Vệ Sa Ngã (Nam, `0, 68, +840` · Boss Arena):** **World Guardian `valthera_fallen_guardian`** (đấu trường hình tròn `r = 45`, yêu cầu `Challenge Key W01`, thưởng `floor_01_seal` + Thánh Tích `solar_heart`).

---

### WORLD 02 — SYLVARIS (`world_02` · Lv. 9–16)
- **Chủ đề mỹ thuật:** Đại ngàn ma thuật cổ thụ, tán cây phát sáng, đầm nấm linh lực, tàn tích tinh linh.
- **Bảng vật liệu Vanilla 1.21.4:** `Moss Block`, `Azalea Leaves`, `Dark Oak`, `Mangrove Roots`, `Shroomlight`, `Verdant Froglight`, `Glow Lichen`.
- **Thành phố an toàn:** **Cổ Thụ Thành Aethelgard (`r = 120`)** — thành phố xây quanh gốc đại thụ khổng lồ với cầu treo gỗ và suối pha lê.
- **Nguyên liệu tầng:** `mat_floor_03` (*Crypt Bone Fragment*) · `mat_floor_04` (*Sunken Copper Ingot*) · Đá `stone_t2`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 2A — Rừng Đom Đóm (Đông, Lv.9–11):** `sylvaris_amber_beetle`, `sylvaris_bloom_weaver`, `sylvaris_grove_moth`, `sylvaris_lantern_wisp`, `sylvaris_moss_tortoise`, `sylvaris_wild_stag`.
  - **Zone 2B — Đầm Nấm & Dây Leo (Tây, Lv.11–14):** `sylvaris_blossom_mantis`, `sylvaris_canopy_owl`, `sylvaris_silk_weaver`, `sylvaris_snaptrap_flora`, `sylvaris_spore_crawler`, `sylvaris_vine_serpent`.
  - **Zone 2C — Thánh Lâm Hủ Hóa (Bắc, Lv.13–16):**
    - *Elite:* `sylvaris_antler_alpha`, `sylvaris_canopy_wyvern`, `sylvaris_elder_treant`, `sylvaris_grove_sentinel`, `sylvaris_mycelium_brute`, `sylvaris_spirit_fox`.
    - *Mini Boss Lairs:* `sylvaris_ancient_shellback`, `sylvaris_archdruid_queen`, `sylvaris_heartwood_hydra`, `sylvaris_verdant_stag_lord`.
  - **Zone 2D — Rễ Cây Nguyên Thủy (Nam, `0, 72, +850`):** **World Guardian `sylvaris_ancient_forest_warden`** → thưởng `floor_02_seal` + `verdant_seed`.

---

### WORLD 03 — KHAZRUND / KHAZ DRUMM (`world_03` · Lv. 17–23)
- **Chủ đề mỹ thuật:** Vương quốc lòng núi Người Lùn, đại lò rèn dung nham, đường ray cổ máy, hang tinh thể cổ ngữ.
- **Bảng vật liệu Vanilla 1.21.4:** `Deepslate Bricks`, `Polished Basalt`, `Oxidized/Waxed Copper`, `Magma Block`, `Amethyst Block`, `Chain`, `Soul Lantern`.
- **Thành phố an toàn:** **Pháo đài Lò Rèn Ironhearth (`r = 120`)** — đại sảnh vòm đá đen với bể dung nham dẫn nhiệt và cầu đồng cổ ngữ.
- **Nguyên liệu tầng:** `mat_floor_05` (*Blighted Resin*) · `mat_floor_06` (*Ember Cinder*) · Đá `stone_t3`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 3A — Hầm Mỏ Khí Nóng (Đông, Lv.17–19):** 6 Normal mob hầm mỏ & bọ khoáng thạch.
  - **Zone 3B — Xưởng Cổ Máy Bỏ Hoang (Tây, Lv.19–21):** 6 Normal mob máy đồng & golem nhỏ.
  - **Zone 3C — Hành Lang Cổ Ngữ & Lò Nung Sâu (Bắc, Lv.21–23):** 6 Elite + 4 Mini Boss (`khazdrumm_clockwork_sovereign`, `khazdrumm_crystal_wyrm`, `khazdrumm_forge_scorpion`, `khazdrumm_furnace_behemoth`).
  - **Zone 3D — Đại Lò Rèn Cổ Đại (Nam, `0, 62, +860`):** **World Guardian `khazdrumm_iron_colossus`** (Người Khổng Lồ Đá Quý & Quặng Mỏ) → thưởng `floor_03_seal` + `tidal_crown`.

---

### WORLD 04 — DRAK'GOR (`world_04` · Primal Tribal · Lv. 24–30)
- **Chủ đề mỹ thuật:** Thảo nguyên hoang mạc đỏ, hẻm núi xương thú khổng lồ, doanh trại bộ lạc cổ, ốc đảo bão cát.
- **Bảng vật liệu Vanilla 1.21.4:** `Red Sandstone`, `Terracotta`, `Bone Block`, `Acacia`, `Dead Coral`, `Campfire`, `Stripped Jungle`.
- **Thành phố an toàn:** **Trại Liên Minh Sunfang (`r = 120`)** — pháo đài xương thú và lều da lớn quanh ốc đảo nước trong.
- **Nguyên liệu tầng:** `mat_floor_07` (*Frostbitten Crystal*) · `mat_floor_08` (*Obsidian Plate*) · Đá `stone_t4`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 4A — Cồn Cát Bọ Cạp (Đông, Lv.24–26):** 6 Normal mob sa mạc & hoang thú.
  - **Zone 4B — Hẻm Xương Cổ Đại (Tây, Lv.26–28):** 6 Normal mob bộ lạc & thú săn mồi.
  - **Zone 4C — Đấu Trường Bộ Lạc Huyết Chiến (Bắc, Lv.28–30):** 6 Elite + 4 Mini Boss (`drakgor_bone_leviathan`, `drakgor_dread_scorpion`, `drakgor_sabretooth_alpha`, `drakgor_warlord_chieftain`).
  - **Zone 4D — Hố Tử Thần Nguyên Thủy (Nam, `0, 66, +860`):** **World Guardian `drakgor_primal_behemoth`** → thưởng `floor_04_seal` + `ember_core`.

---

### WORLD 05 — NOCTHARIS (`world_05` · Gothic Dark · Lv. 31–37)
- **Chủ đề mỹ thuật:** Đô thị Gothic chìm trong sương tím, thánh đường vỡ nát, nghĩa trang lồng đèn linh hồn, tháp chuông nguyền rủa.
- **Bảng vật liệu Vanilla 1.21.4:** `Blackstone`, `Tuff Bricks`, `Soul Fire`, `Crying Obsidian`, `Purple Stained Glass`, `Iron Bars`, `Spruce`.
- **Thành phố an toàn:** **Tu viện Ánh Nến Duskveil (`r = 120`)** — vòng tròn kết giới ánh bạc bảo vệ giữa sương mù vong linh.
- **Nguyên liệu tầng:** `mat_floor_09` (*Stormforged Coil*) · `mat_floor_10` (*Abyssal Pearl*) · Đá `stone_t5`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 5A — Nghĩa Địa Chuông Tàn (Đông, Lv.31–33):** 6 Normal mob vong linh & quạ dịch hạch.
  - **Zone 5B — Phố Cổ Bóng Tối (Tây, Lv.33–35):** 6 Normal mob tháp chuông & lồng đèn ma.
  - **Zone 5C — Đại Thánh Đường Bị Nguyền (Bắc, Lv.35–37):** 6 Elite + 4 Mini Boss (`noctharis_belfry_leviathan`, `noctharis_cathedral_reaper`, `noctharis_dullahan_rider`, `noctharis_iron_ophanim`).
  - **Zone 5D — Điện Tiên Tri Mạng Che (Nam, `0, 70, +860`):** **World Guardian `noctharis_veiled_prophet`** → thưởng `floor_05_seal` + `soul_prism`.

---

### WORLD 06 — DRACONIS (`world_06` · Draconic Elemental · Lv. 38–45)
- **Chủ đề mỹ thuật:** Đỉnh núi lửa hắc diện thạch, hẻm băng tinh thể, đài sấm sét nguyên tố, tổ rồng cổ đại.
- **Bảng vật liệu Vanilla 1.21.4:** `Obsidian`, `Blackstone`, `Lava`, `Packed Ice`, `Prismarine`, `Gilded Blackstone`, `Magma`.
- **Thành phố an toàn:** **Thành Quách Long Vệ Scalewatch (`r = 120`)** — pháo đài hắc diện thạch khắc phù văn chống lửa trên vách đá cao.
- **Nguyên liệu tầng:** `mat_floor_11` (*Solar Brass*) · `mat_floor_12` (*Voidtouched Silk*) · Đá `stone_t6`.
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 6A — Triền Nham Thạch (Đông, Lv.38–40):** 6 Normal mob ấu long & tinh linh lửa.
  - **Zone 6B — Vách Tinh Thể Nguyên Tố (Tây, Lv.40–43):** 6 Normal mob rồng đất, wyvern & nguyên tố.
  - **Zone 6C — Thung Lũng Tứ Nguyên Tố (Bắc, Lv.43–45):** 6 Elite + 4 Mini Boss (`draconis_glacius_leviathan`, `draconis_ignis_hydra`, `draconis_obsidian_juggernaut`, `draconis_tempest_sovereign`).
  - **Zone 6D — Miệng Núi Lửa Huyết Long (Nam, `0, 82, +880` · Đấu trường cực đại `r = 65`):** **World Guardian `draconis_crimson_dragon_lord` (IGNARION — 44.88W × 19.75H × 30.47D)** → thưởng `floor_06_seal` + `moon_fragment`.

---

### WORLD 07 — AETHERION (`world_07` · Divine Astral · Lv. 46–50+)
- **Chủ đề mỹ thuật:** Quần đảo thiên giới vàng trắng trôi giữa tinh tú, cầu ánh sáng, đài thiên văn cổ đại, cánh cổng phong ấn nguyên thủy.
- **Bảng vật liệu Vanilla 1.21.4:** `Smooth Quartz`, `Gold Block`, `End Stone Bricks`, `Sea Lantern`, `Pearlescent Froglight`, `Light Blue/White Stained Glass`.
- **Thành phố an toàn:** **Thánh Đô Solis Sanctum (`r = 120`)** — quảng trường cẩm thạch trắng và vòm hào quang vàng bảo hộ bởi Lục Thần.
- **Nguyên liệu tầng:** `mat_floor_13` (*Starsteel Alloy*) · `mat_floor_14` (*Eternal Aether Heart*) · Đá `stone_t6` (đề xuất KS: rơi đá `T6` để ghép 5:1 thành `stone_t7`).
- **Phân khu sinh thái (23/23 quái LOCK):**
  - **Zone 7A — Đảo Tinh Quang (Đông, Lv.46–47):** 6 Normal mob hộ vệ tinh tú.
  - **Zone 7B — Đài Thiên Văn Đổ Nát (Tây, Lv.47–49):** 6 Normal mob thực thể thần tính & thiên sứ sa ngã.
  - **Zone 7C — Vòng Tròn Hoàng Đạo (Bắc, Lv.49–50):** 6 Elite + 4 Mini Boss (`aetherion_astral_sphinx`, `aetherion_cosmic_orrery`, `aetherion_fallen_archangel`, `aetherion_solaris_phoenix`).
  - **Zone 7D — Đỉnh Tháp Vĩnh Hằng (Nam, `0, 110, +900` · Đấu trường tối thượng `r = 75`):** **World Guardian `aetherion_celestial_sentinel` (AETHERION — 51.57W × 25.57H × 19.40D)** → thưởng `floor_07_seal` + `celestial_sigil` → Mở khóa **The Eternal Nexus Finale (4 Kết cục Server)**.

---

## 4. Checklist ưu tiên M4 — World 01 Vertical Slice (`Valthera`)

Để Codex chạy được bản chơi hoàn chỉnh đầu tiên sớm nhất, **chỉ cần xây trước 2 world**:
1. `world_nexus` (1 sảnh nhỏ `r = 60` + cổng sang `world_01`).
2. `world_01` (`Valthera`):
   - Thành trì `Dawnwatch` (`r = 120`) với 6 NPC cố định.
   - 3 khu vực hoang dã (`1A`, `1B`, `1C`) kết nối trực tiếp với `m4_spawn_rules.yml` (22 quái Normal/Elite/Mini Boss).
   - 1 đấu trường `1D` (`0, 68, +840`) cho Boss `valthera_fallen_guardian` + cổng mở khóa sang `world_02`.
