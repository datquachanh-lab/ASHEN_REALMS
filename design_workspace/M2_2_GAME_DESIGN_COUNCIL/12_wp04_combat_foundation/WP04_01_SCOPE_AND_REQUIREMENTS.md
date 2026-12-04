# WP04_01 · Phạm vi và yêu cầu

**ASHEN REALMS: THE ETERNAL TOWER · WP-04 / M2.2a – Combat Foundation**  
**Revision 1.0 · 03/12/2026 · PLAN & DESIGN ONLY**  

## 1. Danh tính và phụ thuộc

`WP02-D1` đã duyệt **WP-04 = M2.2a – Combat Foundation**. Mục tiêu là xử lý một hit RPG, né, mất Poise, hết khiên, tăng XP và tử trận trên cùng một bộ quy tắc. Mốc hồi quy kế thừa là 218 test đã đạt ở WP01-S5. Lượt live QA-03/08 của WP-02 đã đóng ở rev 1.4. Chưa có kết quả thực thi cho WP-04. [Sổ WP-02 §1](../11_wp02_pre_m22_hardening/WP02_06_OWNER_DECISION_REGISTER.md) · [QA WP-02](../11_wp02_pre_m22_hardening/WP02_05_TEST_AND_QA_PLAN.md)

```text
WP-01 ──→ WP-02 ──→ WP-04 ──→ WP-05 ──→ WP-06
  └─────→ WP-03                         ↑
           WP-02 và WP-04 cũng cấp hợp đồng cho WP-06
```

WP-03 tối ưu flush theo batch và độc lập với lịch WP-04. WP-04 giữ đường ghi từng hàng hiện tại. [Work Package Register](../11_wp02_pre_m22_hardening/WP02_01_SCOPE_AND_REQUIREMENTS.md)

## 2. In-Scope

| Yêu cầu | Đầu ra có thể nghiệm thu | Chặng chính | Ca QA chính |
|---|---|---|---|
| WP04-FR-01 | StatConfig tách CRIT khỏi growth của 8 stat. Có chính sách rõ cho key thiếu, cấu hình tùy chỉnh cũ, constructor cũ và clamp. | WP04-S1 | WP04-QA-01, WP04-QA-02 |
| WP04-FR-02 | DamageCalculator nhận đầu vào đã resolve, tính hit vật lý/phép/TRUE độc lập Vanilla. Phân biệt hit bị chặn, hit hợp lệ tối thiểu và damage còn lại sau khiên. | WP04-S1, nối adapter tại WP04-S4 | WP04-QA-03, WP04-QA-04 |
| WP04-FR-03 | CombatClock tiêm nguồn nanoTime. Hạn CD, i-frame, tag, CC và hiệu ứng dùng cùng miền thời gian đơn điệu. | WP04-S1 | WP04-QA-05, WP04-QA-06 |
| WP04-FR-04 | DodgeListener xét input trên main thread, trừ STA đúng một lần, áp CD và i-frame 0,40 s theo phiên. Chỉ né hit thuộc diện được né. | WP04-S4 | WP04-QA-07, WP04-QA-08 |
| WP04-FR-05 | PoiseManager quản lý stagger/hyper-armor, CcDrTracker quản lý HARD_CC + ROOT, ShieldManager quản lý pool RAM và thứ tự hấp thụ. | WP04-S2 | WP04-QA-09, WP04-QA-10 |
| WP04-FR-06 | CharacterManager cộng XP, lên cấp và ghi phạt XP bằng copy-on-write trên worker. Trả kết quả commit và bảo vệ phiên khi quit/reconnect. | WP04-S3 | WP04-QA-11, WP04-QA-12 |
| WP04-FR-07 | DeathPenaltyListener hợp nhất nguồn lethal, phạt 10% XP trong cấp một lần, giữ cấp/tầng, hồi sinh Sanctuary của tầng hiện tại. Hook và fallback theo phiếu Owner. | WP04-S4 | WP04-QA-13, WP04-QA-14 |

## 3. Out-of-Scope

| Chủ sở hữu | Ranh giới |
|---|---|
| WP-01 / WP-03 | Database shutdown/recovery và schema đã khóa. `CharacterRepository.updateBatch` thuộc WP-03. |
| WP-05 | 27 skills, 4 class passives, kit, bảng class/race, hotbar/PDC slots 1–7, SkillManager/Executor và CooldownManager của skills. WP-04 cung cấp clock, optional hook và kết quả hit. |
| WP-06 | ActionBar HUD, Normalized 20-Heart Vanilla Bridge, đồng bộ hiển thị và kiểm chứng combat nhiều người trên Paper. WP-04 chịu trách nhiệm một nguồn damage và một route death trong miền đã bật. |
| M3 / M5 | Durability RPG và FloorManager/Sanctuary hoàn chỉnh. WP-04 chỉ định giao diện và fallback được duyệt. |
| Vận hành | Deploy live, Git và thay đổi DB runtime. S5 là cổng đóng gói tương lai với quyền riêng. |

## 4. Các điều kiện đã khóa và các cổng ký

Blueprint khóa khung damage RPG, Dodge tiêu STA và 0,40 s i-frame, phạt 10% XP hiện có khi chết, giữ cấp và Sanctuary tầng hiện tại. WP-01 khóa Schema v2, ARCR/ARCS, ARCL/ARLS, Minimal Fail-Closed, per-row update và WP01-Q3 Option A. WP-02 khóa executeSync package-private, 0 production callsite, copy-on-write, session epoch và listener stat chạy trên caller thread. [Blueprint II.2–4](../../../MASTER_BLUEPRINT.md) · [WP-01](../09_wp01_database_shutdown/WP01_DATABASE_SHUTDOWN_SPECIFICATION.md)

| Khi mở | PENDING_OWNER phải có kết quả cho phạm vi chặng |
|---|---|
| WP04-S1 | BASE-01/02, OPT-01, phần công thức/clock của OWN-02. Ký fallback, tier Lv5 và Shield Bash hoặc duyệt phương án nhận B/S từ caller và ghi nơi xử lý sau. |
| WP04-S2 | Phần phòng thủ của OWN-02, stacking Poise, reset CC, thứ tự khiên bằng hạn. |
| WP04-S3 | BASE-07, rounding phạt, bảng/curve, cap, XP dư, quy tắc commit qua đổi phiên. |
| WP04-S4 | OWN-01, BASE-05/06, phần Dodge của OWN-02, overkill, nguồn death trước WP-06, môi trường và fallback. BASE-03/04, OPT-02 chỉ cần ký lúc áp dữ liệu kit. |
| WP04-S5 | Owner cấp quyền đóng gói cho chặng này. BASE-08 phần Git/deploy live có phiếu độc lập. |

Mọi trị số V2 ngoài Blueprint ở các tài liệu 02–05 là fixture hoặc tham số **PENDING_OWNER** cho đến khi ghi nhận chữ ký. [Các phương án và ô ký](WP04_06_OWNER_DECISION_REGISTER.md) · [Audit nguồn và khác biệt](WP04_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)
