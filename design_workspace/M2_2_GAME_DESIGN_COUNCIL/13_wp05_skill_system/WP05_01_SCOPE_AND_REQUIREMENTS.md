# WP05_01 · Phạm vi và yêu cầu

**ASHEN REALMS: THE ETERNAL TOWER · M2.2b Skill System & Kits · Revision 1.0 · 03/12/2026**

**LOCKED** áp dụng cho các hợp đồng kế thừa từ Blueprint, WP-01/02 và WP04_06 Rev 1.5. **PENDING_OWNER** áp dụng cho Q01..Q30. **DEFERRED** gồm WP-03, WP-06, M3, M6 và vận hành. Baseline của WP04-S5 là **279/279 PASS**. Hồ sơ WP-05 đang ở bước thiết kế.

## 1. Danh tính, phụ thuộc và mốc đầu vào

WP02-D1 đặt **WP-05 = M2.2b – Skill System & Kits** giữa combat foundation và lớp hiển thị. Trình tự là **WP-01 → WP-02 → WP-04 → WP-05 → WP-06**. WP-03 là nhánh độc lập. Báo cáo WP04-S5 ghi **279/279 PASS** (218 pre-WP-04 + 61 WP-04). WP-05 phải giữ từng định danh và bổ sung các test mới. [Bằng chứng WP04-S5](../12_wp04_combat_foundation/WP04_S5_PACKAGING_REPORT.md)

## 2. Yêu cầu và tiêu chí quan sát

| Yêu cầu | Chức năng | Kết quả phải quan sát khi triển khai | Hai kịch bản QA chính |
|---|---|---|---|
| WP05-FR-01 | Catalog và YAML | Nạp config/skills.yml vào SkillCatalog bất biến, kiểm đúng 31 ID và binding 4/20/7 trước admission. Cập nhật bốn class theo DEC-03, giữ Human +3% DEF/CRIT/RES và sửa ghi chú Umbrakin. Giữ đầy đủ 279 định danh, xử lý assertion đóng gói ở R01. Q01 quy định catalog hay YAML sở hữu từng trường. | WP05-QA-01, WP05-QA-02 |
| WP05-FR-02 | Chi phí, nhịp đánh và cooldown | Resolve tier Lv1–4 B10, Lv5 B13, cadence basic có sàn 0,60 s (G-11). Giá hybrid dùng BaseClassMaxMP trước race (#34), cost 0 bỏ qua consume. Một CombatClock cho short CD, long CD >15 s qua death, ICD và GCD. Focus chỉ snapshot CD mới khi commit đúng skill, chống double-dip G-06. | WP05-QA-03, WP05-QA-04 |
| WP05-FR-03 | Giao dịch cast | Windup token độc lập khóa sau Dodge. Dodge-cancel miễn skill cost, xóa hyper-armor, mini-CD 1,5 s. Stagger-fizzle 50% giá và 2,0 s CD. Shadow Step có 0,0 s i-frame và khóa 0,8 s sau Dodge thành công (G-08). Chỉ một settlement cho mỗi token. | WP05-QA-05, WP05-QA-06 |
| WP05-FR-04 | Bốn kit class | Đủ 4 basic Slot 1, 20 class skills ở slot 2–5/7 và Unwavering Resolve, Arcane Resonance, Deadeye Rhythm, Beacon of Grace. Executor và passive xử lý hit, proc và chi phí trên domain thuần Java, với fixture riêng cho từng ID/phase. | WP05-QA-07, WP05-QA-08 |
| WP05-FR-05 | Chủng tộc và solo | Đủ 7 racial Slot 6, 7 hook thuộc tính và 6 solo fallbacks trước M6 (G-09). Các số/trigger còn tranh luận lấy theo register. Solo không buff người ngoài party. | WP05-QA-09, WP05-QA-10 |
| WP05-FR-06 | Đường đánh PvE và cầu nối WP-04 | Player, mob và boss có đúng sink cho HP/Poise/CC. Phân biệt projectile, ground hit, DoT và trap. Mở rộng CombatHits, CombatLife, ShieldManager và PaperCombat.Extensions với contract tương thích caller cũ, kể cả durability và duel. Q19–21, Q24–25, Q27, Q29. | WP05-QA-11, WP05-QA-12 |
| WP05-FR-07 | Hotbar và phím F | Bảo vệ slot 1–7 (G-01), xác thực CharacterData + slot, cấp tutorial blade sau chọn race, sơ tán đồ thật và lọc death drops. Hủy drop/move/drag/swap/number-key/shift/chest/hopper/craft/bundle/armor stand/item frame. Slot 8–9 là utility. Một dispatcher F cho thao tác inventory và Dodge. | WP05-QA-13, WP05-QA-14 |
| WP05-FR-08 | Paper adapter và vòng đời | Dedup input cùng tick, resolve ray/projectile/AoE và mob sink trên main thread. CombatMailbox + SessionKey chặn callback cũ. Quản lý trap/mark/zone/buff/icon khi quit/death/respawn/disable; đóng admission trước shutdown. | WP05-QA-15, WP05-QA-16 |

### Phạm vi catalog

| Nhóm | ID theo thứ tự slot trong nhóm |
|---|---|
| Slot 1 (4 class) | basic_vanguard, basic_arcanist, basic_ranger, basic_warden |
| Vanguard | shield_bash, heavy_strike, iron_wall, counter_stance, unbreakable |
| Arcanist | arcane_bolt, flame_burst, frost_nova, arcane_shield, meteor_fall |
| Ranger | precise_shot, rapid_volley, hunter_trap, shadow_step, rain_of_arrows |
| Warden | healing_light, sacred_shield, purifying_wave, guardian_bond, divine_sanctuary |
| Slot 6 (7 race) | human_resolve, elven_focus, mountain_stance, dragon_roar, predator_instinct, veil_of_shadow, celestial_blessing |

Racial Slot 6 tương ứng Human Resolve, Elven Focus, Mountain Stance, Dragon Roar, Predator Instinct, Veil of Shadow và Celestial Blessing. ID chủng tộc tương ứng là human, high_elf, dwarf, drakari, beastfolk, umbrakin, seraphim. Sáu fallback gồm Healing Light tự hồi, Sacred Shield tự cấp khiên, Purifying Wave giải hiệu ứng và hồi cho mình kèm Holy AoE, Guardian Bond chuyển Solitary Vow, Divine Sanctuary giữ tác dụng lên mình và địch, Celestial Blessing tự nhận khiên. Tỷ lệ, bonus và các nhánh trigger có dị bản chờ Q06..Q18, Q25..Q27. Mốc 93 dòng CSV ở Lv5/25/50 cung cấp trường hợp tham chiếu; con số theo phase và điều kiện proc cần oracle riêng. [Ma trận định nghĩa và số theo cấp](WP05_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 3. Ranh giới bàn giao

| Phạm vi | Trạng thái | Trách nhiệm |
|---|---|---|
| WP-01 / WP-02 | LOCKED | SQLite schema v2, recovery/ledger v2, Minimal Fail-Closed, per-row, 0 updateBatch(), 0 setQueryTimeout(), executeSync() package-private và 0 prod callsites. CharacterData copy-on-write, SessionRegistry và StatManager Option A/calculateSnapshotOnly. |
| WP-04 | LOCKED | Calculator, CombatClock, Poise/CC, shield, Dodge và death flow; bảo toàn caller cũ và oracle đã ký. |
| WP-03 | DEFERRED | Batch update dữ liệu. |
| WP-06 | DEFERRED | ActionBar HUD, Normalized 20-Heart Vanilla Bridge và kiểm chứng Paper multi-client. |
| M3 / M6 | DEFERRED | Durability/trang bị RPG thật / PartyService và chia buff cho party thật. WP-05 chỉ dùng seam và fallback solo. |
| Vận hành | DEFERRED | Git và deploy live theo BASE-08 B. S5 cần ủy quyền đóng gói riêng. |

## 4. Điều kiện nghiệm thu

Tất cả lõi skills và phần combat domain mới có 0 import Bukkit/Paper. State kỹ năng tạm chỉ ở RAM. S5 kiểm **279/279 baseline + N/N mới**, 0 failure/error/skipped. Chi tiết từng Q ở [sổ Owner](WP05_06_OWNER_DECISION_REGISTER.md), mỗi FR có hai kịch bản ở [kế hoạch QA](WP05_05_TEST_AND_QA_PLAN.md).
