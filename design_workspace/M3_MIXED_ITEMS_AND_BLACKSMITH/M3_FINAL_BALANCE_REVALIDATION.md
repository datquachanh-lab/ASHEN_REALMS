# M3_FINAL_BALANCE_REVALIDATION.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06
> **Verification Suite:** `src/test/java/com/ashenrealms/rpg/items/M3BalanceRevalidationTest.java` (`2/2 PASS`)
> **Guardrail:** KHÔNG sửa bất kỳ công thức Combat M2.2 nào đã lock (`DamageCalculator`, `StatManager`, `Tier`, `Rarity`).

---

## 1. Giải đáp đầy đủ 4 câu hỏi điều tra cân bằng (Task 3)

1. **Tại sao `Vanguard` và `Arcanist` ST DPS gần bằng nhau (`288.21` vs `288.15` trong `validateFull28CombinationsAnd12WeaponLines`)?**
   - `Vanguard` mạnh về Basic Attack ST (`229.24` vs `191.90`) và Poise/s (`50.76` vs `33.08`), trong khi `Arcanist` bù lại bằng các kỹ năng chủ động ST + AoE (`369.07` AoE DPS, tiêu hao `9.38 MP/s`). Tổng ST Rotation hội tụ ở `~288`, còn vai trò AoE/Poise/Resource tách biệt rõ ràng.
2. **Tại sao `Ranger` chỉ đạt `67.3%` ST DPS của `Vanguard` (`194.01` vs `288.21`) trong lượt chạy trước?**
   - Do **thiên lệch loadout thử nghiệm**, không phải lỗi `WeaponPower` của Ranger:
     1. `validateFull28CombinationsAnd12WeaponLines` đã gắn `rune_ruby` (`+4 STR`) cho Ranger thay vì `rune_topaz` (`+4 AGI, +2 DEX`).
     2. Bộ thử nghiệm `ashen_sentinel_set` (4-piece `+6 STR`) và `acc_ashen_ring` (`+3 STR`) chỉ cộng `STR`, không có `DEX`.
   - Khi thử nghiệm **Class-Appropriate Loadout** (`sevenWorldMaterialContractAndClassIdentityLoadouts`, dùng `rune_topaz` cho Ranger), Ranger đạt **`314.78` ST Rotation DPS** (vượt Vanguard `270.04` và Arcanist `267.89`) mà **không cần sửa Weapon Power hay công thức Combat**.
3. **Tại sao `Warden` Full Rotation DPS bằng Basic DPS (`172.20`)?**
   - Toàn bộ kỹ năng slot `2..5` của `Warden` trong `skills.yml` là kỹ năng **Hồi phục (`is-heal: true`, `36.26–44.12` HPS)** và **Tạo Khiên (`is-shield: true`, `17.11–20.82` shield/s)** + tiện ích bảo vệ đồng đội, không có kỹ năng thuần sát thương trực tiếp ở slot 2–5. Do đó `rotStDps = basicDps`, còn giá trị chiến đấu của Warden nằm ở **EHP (`162.85–180.26`), HPS và Shield/s**.
4. **Tại sao `EHP` của `Vanguard`, `Arcanist` và `Ranger` bằng nhau (`153.46` / `152.62`) trong bảng tổng hợp?**
   - Vì trong cùng bài đo tĩnh (`HP / avgMit`), cả 3 class mặc cùng bộ `ashen_sentinel_set` và `StatConfig.defaults()` có cùng base `HP/VIT/DEF/RES`, trong khi công thức chưa cộng thêm **active shields (`Arcanist` `+2.81..2.98` shield/s)**, **active DR buffs của Vanguard (`Mountain Stance`, `Iron Wall`, `Unbreakable`)**, hoặc **dodge/kiting survivability của Ranger**.

---

## 2. Kết quả đo đạc Class-Appropriate Loadouts (`M3BalanceRevalidationTest`, `LATE` `T7 Mythic` Lv 50)

| Class | Loadout Runes | Basic ST DPS | Full Rot ST DPS | Full Rot AoE DPS | Static EHP | HPS | Shield/s |
|---|---|---:|---:|---:|---:|---:|---:|
| `vanguard` | `rune_ruby` + `rune_emerald` | `212.82` | `270.04` | `327.20` | `152.62` | `0.00` | `0.00` |
| `arcanist` | `rune_sapphire` + `rune_emerald` | `177.00` | `267.89` | **`344.30`** | `152.62` | `0.00` | `2.81` |
| `ranger` | **`rune_topaz`** (`+4 AGI, +2 DEX`) | **`239.84`** | **`314.78`** | `339.07` | `152.62` | `0.00` | `0.00` |
| `warden` | `rune_amethyst` + `rune_diamond` | `110.64` | `110.64` | `110.64` | **`180.26`** | **`44.12`** | **`20.82`** |

---

## 3. Đối chiếu 12 Dòng Vũ Khí & Phụ Kiện (`PENDING_OWNER`)

- **12 dòng vũ khí (`M3-Q06=B`):** Đều là tên & chỉ số `PROPOSED / PENDING_OWNER` (`wpn_vanguard_*`, `wpn_arcanist_*`, `wpn_ranger_*`, `wpn_warden_*`); **không** coi tên hiện tại là đã được Owner duyệt chỉ vì Owner chọn `Q06 B`. Cần đối chiếu trực tiếp với danh mục model 3D trong Google Drive `1yuLx29yWteESAWElRPmL5s95vualiuYl` (`M3_ASSET_INTEGRATION_CONTRACT.md`).
- **Phụ kiện & Set (`P05` `PENDING_OWNER`):** Khuyến nghị Owner xem xét bổ sung phụ kiện/set `DEX` và `INT` song song với `ashen_sentinel_set` (`STR`-biased) trong `M3_OWNER_PARAMETER_APPROVAL_PACKAGE.md`.
