# M3_01 · Phạm vi và yêu cầu chức năng

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

## 1. Gameplay chính thức
Giết quái → có xác suất rơi đá cường hóa → dùng đá tại Blacksmith → thành công tăng đúng một Tier (T1→T2→T3→T4→T5→T6→T7). Thất bại không tăng Tier; chính sách mất đá/giáng cấp, xác suất, Pity cụ thể còn PENDING_OWNER. T7 là cấp cường hóa tối đa. Tier chính là cấp cường hóa; không có gameplay, bonus, UI, VFX hoặc model theo +0..+10. Chế tạo chỉ T1 bằng hai nguyên liệu A+B; không chế tạo trực tiếp T2–T7. Một dòng đá phân 7 bậc; Fusion 5:1 giữ theo quyết định Q02 A. Loot thật thuộc M4; M3 dùng fixture/port cấp nguyên liệu và đá, không xây Mob System thứ hai.

## 2. Sáu FR và 12 QA
| FR | Phạm vi | QA |
|---|---|---|
| M3-FR-01 | Registry, 12 dòng vũ khí, giáp, phụ kiện, schema V3, ownership, slot, rune/socket/set metadata, ledger | QA-01/02 |
| M3-FR-02 | EquipmentStatProvider, Rarity/Tier, Rune/Set Bonus 2/4/6 thực tế, preview giả định | QA-03/04 |
| M3-FR-03 | Weapon Power thay base, 6 trạng thái, PDC, slot 1–7, snapshot thống nhất | QA-05/06 |
| M3-FR-04 | Durability, durable death idempotency, Repair | QA-07/08 |
| M3-FR-05 | Craft T1 A+B, probabilistic Tier Upgrade, Pity, Fusion, Rune/Socket operations, transaction recovery | QA-09/10 |
| M3-FR-06 | Blacksmith UI, phụ kiện, asset mapping, regression và packaging | QA-11/12 |

## 3. Phạm vi bảo vệ
Giữ 7 race, 4 class, 6 Rarity gốc, baseline Combat/Skill, V1/V2, WP05-S5-EX-01, BASE-08 B, ngân sách 0 VNĐ. Không tự thay model/rig/texture/animation đã LOCK. M3 không làm map, mob AI/spawn/loot production, auction/trade/guild hoặc renderer 3D hoàn chỉnh. Rune/Set không được nghiệm thu bằng skeleton. Giữ 14 concept nguyên liệu theo thế giới; vai trò ngoài công thức T1 cần Owner quyết định, không âm thầm xóa hoặc đổi Q04 B. 12 dòng vũ khí không đồng nghĩa với 588 model đã có; danh mục thực tế phải kiểm kê.
