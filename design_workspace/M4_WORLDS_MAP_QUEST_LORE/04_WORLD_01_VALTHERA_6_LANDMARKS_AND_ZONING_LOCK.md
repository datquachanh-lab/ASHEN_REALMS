# ASHEN REALMS — WORLD 01 (VALTHERA) OWNER-LOCKED 6-LANDMARK & VERTICAL SLICE SPEC

**Ngày chốt (Owner Approved):** 17/12/2026 · **Nhánh:** `codex/scale-04b-review`  
**Nền Map:** `Fantasy Medieval City (1.21.4)` (`Silveran666` · CurseForge File `7375330`) + Datapack Overlay V6 (`ashen_w01_valthera_overlay`, `/function ashen_w01:apply_all`).  
**Trạng thái:** **OWNER LOCKED — READY FOR CODEX M4 VERTICAL SLICE INTEGRATION**.

---

## 1. Kiến trúc hạ tầng đã hoàn thiện trên World 01 (V6 Clean)
- **Safe City — Dawnwatch Citadel (`center: 95, 66, 175`, `r = 95`):**
  - Tường bao bám núi cao `15` block (`y = 70..96`, đã lọc rìa Đảo Bay), `12` chòi canh đốt lửa (`20` block) & `4` cổng thành đôi (`21` block) đánh dấu ranh giới `no_spawn: true`, `pvp_enabled: false`, `aggro_reset_radius: 100`.
  - **12 NPC cốt lõi & nhiệm vụ** ngay trong thung lũng thành phố (Waystone, Lò Rèn, Nhiệm vụ chính tuyến, Chợ, Kho Guild, Gatekeeper, Bounty Săn quái, Thu thập, Độc dược, Thám hiểm, Huấn luyện, Cổ sử).
- **Cầu Vịnh Bắc (`bridge_north_bay` · `z = 134 → z = -26`):** Cầu vòm đá trung cổ rộng `7` block xuyên qua Cổng Bắc `(95, 65, 80)` nối thẳng sang Thành phố Cảng Sa Mạc.
- **Đại Lộ Hoàng Gia Nam (`highway_south_sanctum` · `96, 276 → 480, 424`):** Đường đất đi bộ A* (`|dy| ≤ 1`, rộng `5` block, bó vỉa đá, cầu gỗ lan can & cột đèn lồng) dẫn thẳng tới **Đấu trường Boss Cuối**.
- **Đấu trường Boss Cuối (`Fallen Guardian Sanctum` · `480, 74, 480, r = 45`):** Đấu trường Gothic V2 có Cổng Thành Đôi, `12` cột vòm nhọn treo đèn lồng, Thánh Đường Phế Tích 3 cửa kính màu và **Cột Beacon Vàng** cho World Guardian `valthera_fallen_guardian`.

---

## 2. Phân bổ 6 Địa danh AAA & Toàn bộ 23/23 Quái Valthera (Cross-Validated)

| # | Địa danh có sẵn trên Map | Vai trò & Cấp độ | Quái & Boss phân bổ (`23/23` LOCK) | Nhiệm vụ & Phần thưởng (`m4_quests_progression.yml`) |
| :-: | :--- | :--- | :--- | :--- |
| **01** | **Thành phố Cảng Sa Mạc & Thuyền Buồm** *(qua Cầu Vịnh Bắc)* | Thương Cảng Bị Chiếm Đóng (`Lv. 2–4`) | 4 Normal (`starving_brigand`, `fallen_militia`, `ash_boar`, `ashen_wolf`) · 1 Elite (`mercenary_halberdier`) · **Mini Boss:** `valthera_gilded_warhound` | `q_w01_lm01_harbor_liberation` (`+450G`, `6 mat_floor_01`, mở khóa NPC **Ferryman Corin**) |
| **02** | **Lâu Đài Gothic Mái Đỏ & Cối Xay Gió** | Sào Huyệt Giáo Phái Tro Tàn (`Open-World Dungeon · Lv. 6–8`) | 3 Normal (`ash_cultist`, `hollow_archer`, `timber_bear`) · 2 Elite (`hollow_sharpshooter`, `briar_stalker`) · **Mini Boss:** `valthera_crimson_executioner` | `q_w01_lm02_crimson_stronghold` (`+650G`, rơi **Mảnh Chìa Khóa A** `challenge_key_world_01_fragment_a`) |
| **03** | **Thành Phố Thác Nước & Đài Thiên Văn Pha Lê** | Phế Tích Cổ Ngữ Ven Thác (`Lv. 5–7`) | 2 Normal (`pebble_golem`, `moss_crawler`) · 3 Elite (`runic_warden_corrupt`, `oathbreaker_knight`, `moss_sentinel`) · **Mini Boss:** `valthera_wardstone_colossus` | `q_w01_lm03_waterfall_observatory` (`+650G`, `2 stone_t1`, rơi **Mảnh Chìa Khóa B** + Rương Cổ Sử đỉnh Đài Thiên Văn) |
| **04** | **Cung Điện Hoa Anh Đào** | Tiền Đồn Hòa Bình thứ 2 (`Sanctuary Outpost · No-Spawn · No-PvP`) | Không spawn quái; đặt 2 NPC mới (**Sylvan Envoy Thalia** & **Blademaster Ren**) + Đài Tỷ Võ 1v1 | `q_w01_lm04_cherry_blossom_sanctuary` (`+380G`, `+150` Danh vọng `The Verdant Circle`, giảm giá bình hồi máu) |
| **05** | **Tháp Ma Pháp Tím & Quần Đảo Bay Khí Cầu** | Khu Bí Mật & World Event Trên Không (`Skyward Rift · Lv. 6–8`) | Bệ dịch chuyển Arcane từ chân Tháp Tím · **Mini Boss:** `valthera_armored_warbear` | `q_w01_lm05_skyward_rift` (`+800G`, `4 stone_t1`, Rương Trên Mây + Cổng lên **Tầng 2 Sylvaris**) |
| **06** | **Nghĩa Địa Tường Đá Cổ** *(sát thành Dawnwatch)* | Bãi Tân Thủ Cận Thành (`Lv. 1–2`) | 3 Normal (`rusted_rat`, `scavenger_crow`, `rotting_hound`) | `q_w01_lm06_graveyard_first_blood` (`+180G`, `3 mat_floor_01`, `2 mat_floor_02`) |
| **BOSS** | **Fallen Guardian Sanctum** `(480, 74, 480, r=45)` | Đấu trường World Guardian (`Lv. 8`) | **World Guardian:** `valthera_fallen_guardian` (yêu cầu ghép Mảnh A + B thành `challenge_key_world_01`) | `q_world_01_05` → `floor_01_seal` + Thánh Tích `solar_heart` |

---

## 3. Tổng hợp tài nguyên World 01 sẵn sàng cho Codex
- `config/m4_worlds_regions.yml` — `6` Landmarks + `2` Bridges/Highways + Safe City `r=95` + Boss Sanctum `r=45` (`23/23` mob verified).
- `config/m4_npcs_cities.yml` — **`15` NPC World 01** (`12` Dawnwatch + `3` Landmark Outposts).
- `config/m4_quests_progression.yml` — **`5` Main Quests + `8` Bounty/Side Quests + `6` Landmark Quests + `1` Racial Quest (`20` nhiệm vụ riêng cho Tầng 1!)**.
- `datapack/ashen_w01_valthera_overlay/` — Datapack V6 chạy 1 lệnh `/function ashen_w01:apply_all`.
