# 07 – MA TRẬN SỨC MẠNH & TƯƠNG TÁC 28 TỔ HỢP CLASS × CHỦNG TỘC
**Milestone:** 2.2 – Combat & Skill Foundation  
**Dữ liệu gốc:** [balance_28_combos.csv](../04_balance_analysis/balance_28_combos.csv) (V2 Tuned, `Calculated`, `TrackA_Naked`, `variant=DEFAULT`)

---

## 1. Bảng Toàn bộ 28 Tổ hợp tại Mốc Late Game (Lv 50 — `Calculated`)

| Class | Race | ST DPS | AoE3 DPS | Phys EHP | Mag EHP | HPS Solo / P5 | `SelfSustain` | `T_OOM / T_OOS` | Solo Boss TTK | `RPI` (Rank) | Đánh giá Vai trò |
|---|---|---:|---:|---:|---:|---|---:|---|---:|---|---|
| **Vanguard** | `seraphim` | `116.30` | `219.60` | `2,902.1` | `2,676.8` | `0 / 8.62` | `0.071` | `— / 12.7s` | `164.2s` | **`102.76` (`#1`)** | Chống phép & hỗ trợ khiên nhóm nhẹ (`S-`) |
| **Vanguard** | `drakari` | `120.58` | `238.10` | `2,902.1` | `2,632.7` | `0 / 0` | `0.041` | `— / 12.7s` | `158.6s` | **`101.15` (`#2`)** | Bruiser công kích, `Dragon Roar` bù AoE (`A+`) |
| **Vanguard** | `umbrakin` | `118.16` | `223.62` | `2,902.1` | `2,632.7` | `0 / 0` | `0.041` | `— / 14.0s` | `161.7s` | **`99.88` (`#3`)** | Dodge tiết kiệm STA (`22.5`), cơ động (`A`) |
| **Vanguard** | `dwarf` | `111.45` | `210.21` | `2,959.3` | `2,632.7` | `0 / 0` | `0.042` | `— / 12.7s` | `171.0s` | **`99.37` (`#5`)** | Tank PhysEHP cao nhất (`A`) |
| **Vanguard** | `human` | `113.96` | `214.98` | `2,936.4` | `2,665.8` | `0 / 0` | `0.042` | `— / 12.7s` | `167.4s` | **`99.69` (`#4`)** | Cân bằng toàn diện, không điểm yếu (`A`) |
| **Vanguard** | `high_elf` | `117.70` | `222.58` | `2,849.3` | `2,584.9` | `0 / 0` | `0.043` | `— / 12.7s` | `161.4s` | **`99.04` (`#6`)** | Xoay `Iron Wall` / Ult nhanh hơn qua `Elven Focus` (`B+`) |
| **Vanguard** | `beastfolk` | `110.73` | `208.98` | `2,879.3` | `2,632.7` | `0 / 0` | `0.041` | `— / 12.7s` | `172.1s` | **`98.09` (`#7`)** | Tốc chạy `+4%` bù đắp cự ly cận chiến (`B+`) |
| **Arcanist** | `drakari` | `163.30` | `277.68` | `1,928.1` | `2,025.3` | `0 / 0` | `0.075` | `16.3s / —` | `114.4s` | **`103.61` (`#1`)** | `+4% Fire` hợp `Flame Burst`/`Meteor Fall` (`S-`) |
| **Arcanist** | `human` | `156.24` | `250.15` | `1,952.3` | `2,049.9` | `0 / 0` | `0.076` | `16.3s / —` | `119.6s` | **`101.29` (`#2`)** | `#1` Early game; `Resolve +8%` gọn nhẹ (`A+`) |
| **Arcanist** | `umbrakin` | `153.39` | `244.49` | `1,928.1` | `2,025.3` | `0 / 0` | `0.075` | `16.3s / —` | `121.6s` | **`100.22` (`#3`)** | Dodge rẻ (`22.5 STA`) + `Veil` cắt aggro (`A`) |
| **Arcanist** | `beastfolk` | `154.41` | `247.24` | `1,912.0` | `2,025.3` | `0 / 0` | `0.074` | `16.3s / —` | `120.9s` | **`100.13` (`#4`)** | Thả diều (`+4%` Speed) & bùng nổ CRIT (`A`) |
| **Arcanist** | `dwarf` | `151.66` | `242.76` | `1,968.5` | `2,025.3` | `0 / 0` | `0.076` | `16.3s / —` | `122.9s` | **`99.26` (`#5`)** | Pháp sư lì đòn (`Mountain Stance -20%`, `B+`) |
| **Arcanist** | `seraphim` | `148.03` | `238.90` | `1,928.1` | `2,058.2` | `0 / 8.24` | `0.101` | `16.3s / —` | `125.7s` | **`98.13` (`#6`)** | Bù DEF yếu bằng 2 lớp khiên + `RES +4%` (`B+`) |
| **Arcanist** | `high_elf` | `146.70` | `237.80` | `1,887.5` | `1,982.6` | `0 / 0` | `0.075` | `16.3s / —` | `126.0s` | **`97.37` (`#7`)** | Hồi chiêu nhanh nhất & dư MP ở cuối trận (`B+`) |
| **Ranger** | `drakari` | `160.69` | `208.67` | `1,928.1` | `1,928.1` | `0 / 0` | `0.000` | `— / 13.3s` | `117.2s` | **`101.67` (`#1`)** | `Dragon Roar` 4-chỉ-số bù AoE cho Ranger (`A+`) |
| **Ranger** | `umbrakin` | `160.25` | `187.43` | `1,928.1` | `1,928.1` | `0 / 0` | `0.000` | `— / 14.0s` | `117.5s` | **`101.24` (`#2`)** | Tiết kiệm `STA` cho cả Dodge lẫn chiêu (`A+`) |
| **Ranger** | `high_elf` | `166.46` | `193.64` | `1,887.5` | `1,887.5` | `0 / 0` | `0.000` | `— / 13.3s` | `112.9s` | **`100.64` (`#3`)** | Dùng MP rảnh cho `Elven Focus` lên `Precise Shot` (`A`) |
| **Ranger** | `seraphim` | `160.54` | `187.60` | `1,928.1` | `1,960.4` | `0 / 7.46` | `0.023` | `— / 13.3s` | `117.3s` | **`100.24` (`#4`)** | Tự bảo vệ bằng khiên MP dư thừa (`A`) |
| **Ranger** | `human` | `156.44` | `184.42` | `1,952.3` | `1,952.3` | `0 / 0` | `0.000` | `— / 13.3s` | `120.1s` | **`99.55` (`#5`)** | Chuẩn mực ổn định 3 giai đoạn (`A`) |
| **Ranger** | `dwarf` | `152.56` | `179.74` | `1,968.5` | `1,928.1` | `0 / 0` | `0.000` | `— / 13.3s` | `123.0s` | **`98.50` (`#6`)** | Chống sốc khi bị áp sát (`B+`) |
| **Ranger** | `beastfolk` | `153.07` | `180.90` | `1,912.0` | `1,928.1` | `0 / 0` | `0.000` | `— / 13.3s` | `122.6s` | **`98.16` (`#7`)** | Tốc chạy `+4%` + `Predator +12 CRIT` dồn burst (`B+`) |
| **Warden** | `seraphim` | `89.88` | `130.98` | `2,443.9` | `2,736.4` | `49.89 / 123.88` | `0.502` | `21.4s / —` | `202.1s` | **`101.94` (`#1`)** | Chủ lực bảo kê Party & `RES` cao (`A+`) |
| **Warden** | `drakari` | `98.12` | `159.17` | `2,443.9` | `2,694.0` | `49.89 / 114.74` | `0.473` | `21.4s / —` | `186.5s` | **`100.78` (`#2`)** | Dọn quái & solo Boss nhanh nhất (`A`) |
| **Warden** | `dwarf` | `90.13` | `131.35` | `2,495.0` | `2,694.0` | `49.89 / 114.74` | `0.483` | `21.4s / —` | `201.5s` | **`100.03` (`#3`)** | Tank-Healer bám tuyến đầu cực chắc (`A`) |
| **Warden** | `human` | `93.37` | `136.85` | `2,474.6` | `2,725.8` | `49.89 / 114.74` | `0.479` | `21.4s / —` | `195.1s` | **`99.98` (`#4`)** | Cân bằng solo lẫn party (`A`) |
| **Warden** | `beastfolk` | `92.07` | `134.08` | `2,423.4` | `2,694.0` | `49.89 / 114.74` | `0.469` | `21.4s / —` | `197.6s` | **`99.26` (`#5`)** | Tốc chạy di chuyển hỗ trợ đồng minh tốt (`B+`) |
| **Warden** | `umbrakin` | `90.13` | `131.35` | `2,443.9` | `2,694.0` | `48.39 / 114.61` | `0.464` | `21.4s / —` | `201.5s` | **`99.21` (`#6`)** | Dodge rẻ bù trừ `-3%` nhận hồi máu (`B+`) |
| **Warden** | `high_elf` | `90.13` | `131.35` | `2,397.3` | `2,642.6` | `50.14 / 116.42` | `0.475` | `21.4s / —` | `200.3s` | **`98.80` (`#7`)** | Giảm hồi chiêu `Healing Light` / `Sanctuary` (`B+`) |

---

## 2. Kết luận Phân tích Cộng hưởng (`G1`)

- Toàn bộ 28/28 tổ hợp đạt xếp hạng **`B+` đến `S-`** (`RPI` dao động rất hẹp từ **`98.09` đến `103.61`** ở Lv 50 và **`95.33` đến `103.48`** ở Lv 5).
- **Đa dạng chiến thuật được bảo đảm:**
  - Người chơi thích cày Solo `Warden` có thể chọn `Drakari` (`TTK 186.5s`, nhanh hơn trung bình ~15s), thích đi Party chọn `Seraphim` (`HPS Party5 = 123.88`), thích tuyến đầu cứng chọn `Dwarf` (`PhysEHP 2,495`).
  - Không một chủng tộc nào giữ `#1` hay `#7` ở quá 2 Class (đạt quy tắc **Anti-Dominance & Anti-Trap**).
