# WP04_06 · Sổ quyết định của Owner

**ASHEN REALMS: THE ETERNAL TOWER · WP-04 / M2.2a – Combat Foundation**  
**Revision 1.5 · 03/12/2026 · WP04-S5 COMPLETE**

## 1. Confirmed Owner Decisions · Quyết định đã có căn cứ

| Mã / căn cứ | Nội dung áp dụng | Trạng thái |
|---|---|---|
| WP02-D1 | WP-04 là M2.2a, nhận baseline WP-02. WP-03 phụ trách updateBatch, WP-05 phụ trách kit, WP-06 phụ trách HUD/bridge hiển thị và runtime. | APPROVED |
| Blueprint II.2–4 | Damage RPG độc lập Vanilla. Dodge tiêu STA, i-frame 0,40 s, có CD. Tử trận mất 10% XP đang giữ trong cấp, giữ cấp, Sanctuary tầng hiện tại và hook độ bền. | CONFIRMED |
| WP01-OPEN-02/03, WP01-Q3 Option A, recovery v2 | Minimal Fail-Closed, giữ ownership cho deferred close khi worker còn sống, update từng row, không setQueryTimeout(). Schema v2, ARCR/ARCS và ARCL/ARLS v2, CRC/identity/sequence giữ hợp đồng. | APPROVED |
| WP02-D3/D4, WP02-OPEN-01 và session hardening | CharacterData mutable + copy-on-write, stat listener caller-thread, Bukkit runTask + epoch/online, calculateSnapshotOnly cho offline. executeSync() package-private với 0 production callsites. | APPROVED / IMPLEMENTED |

[Sổ quyết định WP-02](../11_wp02_pre_m22_hardening/WP02_06_OWNER_DECISION_REGISTER.md) · [Audit và nguồn từng mã](WP04_00_LOCKED_DECISIONS_AND_DESIGN_AUDIT.md)

## 2. Owner Sign-Off · APPROVED ngày 03/12/2026

Owner ký trọn gói 12 quyết định và 11 mục phân xử dưới đây. Quyền thực thi đợt này giới hạn ở **WP04-S5**.

| Mã | Chọn | Quyết định đã ký | Trạng thái |
|---|---|---|---|
| BASE-01 | B | StatConfig dùng config/stats.yml: 8 stat nền 10, CRIT 5, MP/STA/POISE 50/100/50, HP theo OPT-01. ProgressionRuleConfig tiếp tục đọc base-stats.* của config.yml cho caller legacy. | APPROVED |
| BASE-02 | A | Tăng 2/cấp cho 8 stat, CRIT riêng 0,10 điểm %/cấp. VIT→HP 10, WIS→MP 4, AGI→STA 1, DEF→POISE 1,5. Thiếu key CRIT luôn fallback 0 kể cả common>0. | APPROVED |
| BASE-03 | A | Human +3% DEF/CRIT/RES. S1 nhận stat đã resolve. | APPROVED |
| BASE-04 | A | Bảng DEC-03 cho 4 class, Ranger CRIT +6 flat, percent 0. Kit thuộc WP-05. | APPROVED |
| BASE-05 | A | Tower PvE mặc định, pvp-enabled false, chỉ PvP có điều kiện qua duel/arena ở S4. | APPROVED |
| BASE-06 | A | Hồi 100% HP/MP/STA/POISE, grace 3 s, durability M3 NoOp, Sanctuary tại current_floor, fallback world_nexus. | APPROVED |
| BASE-07 | A | round(100 × L^1.65), Lv30 = 27.368, Lv49 = 61.493. Cap 50, XP dư tại cap bằng 0. | APPROVED |
| BASE-08 | B | Giữ môi trường test. Deploy live và git init chờ quyền vận hành riêng. | APPROVED |
| OWN-01 | B | Umbrakin Zero-RNG, Dodge giảm 10% STA từ 25 xuống 22,5. | APPROVED |
| OWN-02 | A | Combat V2, DR 65%/75%, sàn kết hợp 0,12, shield cap 45% MaxHP, CombatClock dùng nanoTime, Dodge và Poise/CC V2, Iron Wall 22 MP. Phân bổ theo S1/S2/S4/WP-05. | APPROVED |
| OPT-01 | B | HP nền trong cấu hình combat đóng gói bằng 150. | APPROVED |
| OPT-02 | A | Dragon Roar B=14, M=1,15 cho WP-05. | APPROVED |

### Oracle do Owner phân xử

| # | Chặng / mục | Chọn | Oracle | Trạng thái |
|---|---|---|---|---|
| 1 | S1 · tier Lv5 | B | Lv1–4 B=10, từ Lv5 sang tier B=13. Caller resolve B trước calculator. | APPROVED |
| 2 | S1 · Shield Bash | A | Dùng DEF cho sát thương HP. Caller resolve S. | APPROVED |
| 3 | S1 · biên Bukkit | A | Model growth thuần Java, giữ facade StatConfig.fromConfig. | APPROVED |
| 4 | S2 · Poise/absorb | B | Khiên phủ hết chỉ giảm Poise 50% một lần. Khiên vỡ giữa đòn lấy 100% Poise gốc trước hyper-armor. | APPROVED |
| 5 | S2 · CC/shield | A | Cửa sổ CC cố định 12 s từ lần đầu, reset sau 3 s miễn, CC bị từ chối không gia hạn. Cùng expiry dùng grant FIFO. Cắt grant mới ở cap 45%. | APPROVED |
| 6 | S3 · XP death | A | Trừ xp / 10L (chia nguyên), XP=15 còn 14. | APPROVED |
| 7 | S3 · đổi phiên | A | Operation đã nhận commit tuần tự trên DB worker. Chặn publish phiên cũ, đồng bộ unload, join mới refresh từ row đã commit. | APPROVED |
| 8 | S4 · overkill | A | ResourceManager.applyLossUpToCurrent xử lý HP/POISE bão hòa nguyên tử. STA/MP dùng consume all-or-nothing. | APPROVED |
| 9 | S4 · nguồn death | A | Adapter tối thiểu hợp nhất RPG lethal và PlayerDeathEvent qua cùng deathId/deathLock. | APPROVED |
| 10 | S4 · cause/world | B | Phạt PvE, môi trường, Wipe. Miễn duel, arena, safe zone. Thiếu world_nexus thì world spawn và WARNING. | APPROVED |
| 11 | S4 · timer trễ | B | Bỏ nhịp lỡ, tính hạn mới từ hiện tại. I-frame luôn 400 ms. | APPROVED |

### Chữ ký Owner ngày 03/12/2026

- [x] WP04-S1 — Đã nghiệm thu 231/231 PASS.
- [x] WP04-S2 — Đã triển khai theo chữ ký ngày 03/12/2026, OWN-02 A và oracle #4 B, #5 A. Hồi quy 246/246 PASS. [Báo cáo S2](WP04_S2_IMPLEMENTATION_REPORT.md)
- [x] WP04-S3 — Đã triển khai BASE-07 A và oracle #6 A, #7 A. Hồi quy 246 + 16 = 262/262 PASS. [Báo cáo S3](WP04_S3_IMPLEMENTATION_REPORT.md)
- [x] WP04-S4 — Hoàn tất trong phạm vi tự động, 262 + 17 = 279/279 PASS. [Báo cáo S4](WP04_S4_IMPLEMENTATION_REPORT.md)
- [x] WP04-S5 — Owner cấp quyền ngày 03/12/2026, đã chạy một lần `mvn clean package`, 279/279 PASS, exit 0. SHA-256 ứng viên `C1A360EAB7AEEB53D8030C48C971C50629128D7591FD4FBB7BB0572BFCFE850B`. [Báo cáo S5](WP04_S5_PACKAGING_REPORT.md)
- [x] Ký trọn gói 12 mã và 11 oracle. Mốc bàn giao đợt này là backup `post_wp04_s5`.

BASE-08 Option B tiếp tục có hiệu lực. S5 kết thúc ở JAR ứng viên và backup, chưa deploy live/test server, chưa boot Paper và chưa thao tác Git.

## 3. Revision History

| Revision | Ngày | Nội dung | Vai trò |
|---|---|---|---|
| 1.0 | 03/12/2026 | Lập register từ audit WP04_00, tách các lựa chọn theo chặng và lưu ô ký cho Owner. | Systems Architect / Technical Lead |
| 1.1 | 03/12/2026 | Ghi nhận Owner Sign-Off trọn gói cho S1–S4 và phạm vi thực thi S1. | Owner / Senior Java Game Systems Engineer |
| 1.2 | 03/12/2026 | Ghi nhận triển khai S2 và kết quả 231 test cũ + 15 test mới. QA-09/10 chờ adapter và lifecycle ở S4. | Senior Java Game Systems Engineer |
| 1.3 | 03/12/2026 | Chốt S3 sau kiểm thử XP và epoch trên SQLite tạm. QA-11 PASS, QA-12 chờ listener/scheduler S4. | Senior Java Backend & Concurrency Engineer |
| 1.4 | 03/12/2026 | Hoàn tất bridge S4, 14/14 nhóm QA tự động PASS. S5 chờ Owner cấp quyền đóng gói riêng. | Senior Paper/Bukkit & Java Systems Engineer |
| 1.5 | 03/12/2026 | Owner cấp quyền đóng gói S5. Clean package đạt 218 + 61 = 279/279 PASS, giữ BASE-08 B. | Senior Release & QA Verification Engineer |
