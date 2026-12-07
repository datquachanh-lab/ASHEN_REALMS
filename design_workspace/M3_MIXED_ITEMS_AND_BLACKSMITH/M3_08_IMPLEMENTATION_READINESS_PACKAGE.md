# M3_08 · Implementation Readiness Package

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

## Status
PREPARED / NOT READY FOR EXECUTION — pending local source verification, S1 data contracts and explicit authorization. Đọc M3_00..07; M3_06 là nguồn lựa chọn Owner mới nhất.

## S1 proposed write boundary
New items domain classes Tier, Rarity, ItemTemplate, ItemInstance, ItemRegistry, EquipmentSlot, AssetDescriptor và records cần thiết cho full roster/rune/set; new database V3ItemsAndEquipmentMigration, ItemInstanceRepository, ItemTransactionLedger và wallet/death/pity metadata nếu contracts được duyệt; minimal registration trong DatabaseManager.defaultMigrations; new config/items.yml metadata/fixtures; new JUnit tests. Đây là danh sách dự kiến, chưa phải exact allowlist: Antigravity phải đối chiếu local và xuất từng path trước Owner authorization. Không combat/skill/hotbar/UI edits trong S1; không sửa V1/V2, existing test, pom, YAML cũ, asset LOCK, server/ hoặc test_runtime_server/. Không tự mở rộng.

## Schema/transaction/dependency
Áp dụng M3_02 §2–7 sau khi chốt P01–P03; dependency M3_04; QA M3_05. Chỉ @TempDir SQLite. P01 authority và shared Gold transaction, P02 legacy/death identity, P03 slot/roster/set/rune schema là blockers S1. Nếu không chứng minh được source ports hoặc stable identity, ghi OPEN và dừng. Không cần tỷ lệ drop production để mở S1 nhưng schema phải hỗ trợ stone tier và pity.

## Pending economy worksheet (PROPOSED ONLY)
| Transition | Stone tier | Stone cost | Success rate | Pity |
|---|---|---|---|---|
| T1→T2 | TBD | TBD | 90% đề xuất | TBD |
| T2→T3 | TBD | TBD | 80% đề xuất | TBD |
| T3→T4 | TBD | TBD | 70% đề xuất | TBD |
| T4→T5 | TBD | TBD | 60% đề xuất | TBD |
| T5→T6 | TBD | TBD | 45% đề xuất | TBD |
| T6→T7 | TBD | TBD | 30% đề xuất | TBD |
| T7 | Không | Không | Reject | Không |

Đây là các tỷ lệ từng được đề xuất trong chat, không được dùng làm production config. Đá Tier đích, mất đá-only/no downgrade/no destruction và guarantee lần thứ 5 sau 4 fail là phương án tham khảo chưa duyệt. Gold/repair/rune/set/recipe/drop cũng chưa khóa. Không thêm +10. T1-only craft giữ Q04 B; giải quyết 14 nguyên liệu trước S3.

## Baseline protection
- target/AshenRPG.jar: F2DC310AFD45A89BEC8B79C0F433C5A12B1352C8DD60590134244E9CA0BB3C40
- server/plugins/AshenRPG.jar: 00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2
- test_runtime_server/plugins/AshenRPG/ashen_realms.db: B83CB63A5FFD47013E9174184C6D1745B1776D57E84C5A59BF53E20B9124379C
Hashes reported, not independently verified. Capture actual git status, commit, hashes, exact 655 test identity multiset from baseline Surefire (not supplied here); preserve existing changes. WP05-S5-EX-01: only 3 inherited named ResourceRecoveryLog nested production seam classes, zero test-origin overlap. Test authorization must preserve target JAR; packaging replacement only authorized S4. No Git mutation or live deploy. Rollback restore only stage-owned changes and compatible isolated DB snapshot; never destructive reset/downgrade. Stop on drift, unexpected file, regression, schema failure or unresolved contract.

## Unsigned S1 authorization template
Owner/date: ______. Verified local HEAD: ______. Approved P01–P03 evidence: ______. Exact write allowlist: ______. Baseline manifest and protected hashes: ______. Test permission and isolated paths: ______. Rollback plan: ______. Scope S1 only; no S2/S3/S4, packaging, Paper, deploy, Git. NOT GRANTED.
