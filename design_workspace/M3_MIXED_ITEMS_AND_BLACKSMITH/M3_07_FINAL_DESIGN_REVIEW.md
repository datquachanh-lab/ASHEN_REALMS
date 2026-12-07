# M3_07 · Final Design Review

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

## Verdict
OWNER OPTIONS LOCKED — DESIGN CONTRACTS PROPOSED — IMPLEMENTATION SIGN-OFF WITHHELD. M3_00 giữ nguyên historical audit; Rev1.3 đồng bộ toàn bộ M3_01..08 thay overlay Rev1.2. Không tuyên bố source local verified.

| Fix | Đặc tả | Trạng thái |
|---|---|---|
| M3-FIX-01 | SQLite authority đề xuất; atomic logical debit/outcome, projection reconciliation tại mọi crash boundary | PROPOSED / P01 OPEN |
| M3-FIX-02 | Durable death token, capture loadout, ledger+mutation cùng transaction | PROPOSED / P02 OPEN |
| M3-FIX-03 | 6 trạng thái, deny invalid trước side effects, snapshot nhất quán | PROPOSED / P04 OPEN |
| M3-FIX-04 | Hypothetical immutable preview dùng cùng calculator | PROPOSED / local API verification OPEN |
| M3-FIX-05 | Rarity gốc, T1-only, tier probabilistic, full roster/rune/set, economic and numeric QA | PROPOSED / P03/P05–08 OPEN |
| M3-FIX-06 | Full scope Q06/Q07 từ S1, packaging independent of Git, quyền riêng | RESOLVED IN DOCUMENT DESIGN |

## Owner clarification
Tier là cấp cường hóa duy nhất. Không có +0..+10 UI, bonus, model hay nâng cấp. Bảo toàn instance_id khi nâng. Đá rơi từ quái có xác suất, production M4; không tự tạo tỷ lệ mới. Rarity độc lập. Pity/Fusion 5:1 được giữ theo 9 lựa chọn. Failure policy và numeric tables chưa được ký. Không đổi model LOCK.

## Final gates
S1 chỉ ready sau local audit và P01–P03 được giải quyết/phê duyệt, exact allowlist và regression manifest. S2/S3 có pending parameters riêng không tự khóa. S4 không cần push. Không cần tái thiết kế Core hay mở lại 9 lựa chọn.
