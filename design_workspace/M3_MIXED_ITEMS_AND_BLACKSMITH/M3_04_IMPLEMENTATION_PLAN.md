# M3_04 · Lộ trình triển khai

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

| Stage | Scope | Entry gate | Exit |
|---|---|---|---|
| M3-S1 | V3, Registry, 12-line taxonomy, armor/accessory/rune/set metadata, wallet/ledger contracts | Q01/Q02/Q06/Q07 đã khóa; local source verification, exact schema/authority/slot/legacy contracts và allowlist; S1 authorization | QA-01/02, baseline 655 identities |
| M3-S2 | EquipmentStatProvider, weapon bridge, full rune/set contribution, PDC, durable death, hypothetical preview | S1 accepted; Q05/Q06/Q07/Q08, power/death/stat contracts; S2 authorization | QA-03..08 (repair restoration domain test; UI repair S3) |
| M3-S3 | Craft T1, 6 probabilistic transitions, pity/fusion, repair, rune/broken socket, Blacksmith UI, recovery | S2 accepted; Q02/Q03/Q04/Q07; approved economy and full gameplay tables; S3 authorization | QA-09..11 |
| M3-S4 | Regression, full balance, Paper sandbox QA, package, asset mapping readiness | S1–S3 accepted; separate sandbox and packaging authorization; no Git gate | QA-12 + actual client evidence, no unresolved critical gaps |

4/4 PLANNED / NOT EXECUTED. Implementation, test execution, sandbox, packaging, Git và deploy cần quyền tách biệt; GIT-01 B không chặn local closure. Không triển khai M4 loot thật trong M3; fixture cấp đá và material để test. Không yêu cầu renderer hoàn chỉnh để đóng backend, nhưng không tuyên bố 3D runtime PASS.
