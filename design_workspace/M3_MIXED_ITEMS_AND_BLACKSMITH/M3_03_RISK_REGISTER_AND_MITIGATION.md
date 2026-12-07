# M3_03 · Sổ rủi ro

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

| Risk | Mức | Rủi ro / biện pháp | QA |
|---|---|---|---|
| M3-R01 | P0 | Cộng kép power, tháo/hỏng lấy fallback, snapshot lệch; deny invalid và đồng bộ revision | 05/08 |
| M3-R02 | P0 | Vỡ 655 test; giữ nguyên fallback đúng context, test identities và migration cũ | 06/12 |
| M3-R03 | P0 | Asset mapping sai/đổi model LOCK hoặc class test lọt JAR; resolver tách lớp, WP05-S5-EX-01 | 11/12 |
| M3-R04 | P0 | Dup/lost item, stale Gold, RNG reroll, death replay; authority + ledger + projection reconciliation + durable death token | 02/06/07/09/10/11 |
| M3-R05 | P1 | V3 partial/legacy mất dữ liệu/ownership sai; atomic migration, CHECK/FK, fixture có dữ liệu | 01/02 |
| M3-R06 | P1 | Tier/Rarity/rune/set phồng stats, T1-only làm nguyên liệu tầng cao mất giá trị; quantitative balance và Owner policy | 03/04/09/10/12 |
| M3-R07 | P1 | Full scope Q06/Q07 bị thu hẹp hoặc +10 quay lại; đủ 12 lines, accessories, Rune, Broken Socket, Set 2/4/6, Repair, no skeleton acceptance | 03/08/10/11 |
| M3-R08 | P0 | Git/packaging/deploy trái phép, artifact drift; quyền riêng, local-only, pre/post hashes | 12 |

Mọi mitigation là thiết kế, chưa runtime verified. Nếu authority, death token hoặc schema chưa khóa thì S1 BLOCKED.
