# M3_06 · Sổ quyết định Owner

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

## 1. 9/9 APPROVED — option level
| Mã | Lựa chọn khóa | Nội dung |
|---|---|---|
| GIT-01 | B | Local-only; không push; packaging không phụ thuộc Git |
| M3-Q01 | A | Migration V3 độc lập, giữ V1/V2 |
| M3-Q02 | A | Bỏ hoàn toàn gameplay +0..+10; giữ dữ liệu legacy, Fusion 5:1 |
| M3-Q03 | B | Nâng Tier có xác suất thất bại và Pity |
| M3-Q04 | B | Chỉ chế tạo T1 bằng A+B, nâng từng bậc đến T7 |
| M3-Q05 | A | Weapon Power thay base cũ, không cộng kép |
| M3-Q06 | B | 3 dòng vũ khí mỗi class, 12 dòng tổng |
| M3-Q07 | B | Vũ khí, giáp, phụ kiện, Repair, Rune Infusion, Broken Socket và Set Bonus 2/4/6 |
| M3-Q08 | A | Code và 3D song song, placeholder trước, giữ asset LOCK |

## 2. Owner clarification (APPROVED)
Giết quái có tỷ lệ rơi đá; sử dụng đá cường hóa trực tiếp trang bị từ T1; mỗi thành công tăng một Tier tới T7; có tỷ lệ thất bại; bỏ hoàn toàn +10 gameplay. Không thay đổi 9 quyết định. Legacy column được giữ để bảo toàn dữ liệu, không phải tính năng.

## 3. Pending Parameter Register
| ID | Nội dung | Gate |
|---|---|---|
| P01 | Authority SQLite wallet vs physical materials; projection custody, Gold transaction port | S1 |
| P02 | Exact V3 schema/FK, legacy handling, durable death token và recovery intent | S1 |
| P03 | 12 weapon lines cụ thể, accessory slots, set membership, rune/socket schema, asset mapping taxonomy | S1 |
| P04 | Weapon unarmed/broken/invalid, snapshot/preview contract, durability loss và stat tables | S2 |
| P05 | Tier multipliers, balance thresholds, all equipment/rune/set values | S2/S3 |
| P06 | Sáu rows stone tier/cost/success, failure consequence, Pity threshold/reset, Gold | S3 |
| P07 | T1 recipes A+B, 14 material concepts, craft rarity/Mythic restriction, repair/rune/socket rules, fusion unlock | S3 |
| P08 | Mob drop rates/quantity and anti-farm production integration | M4 (fixture contract M3) |

## 4. Authorization (UNSIGNED)
| Quyền | Trạng thái |
|---|---|
| S1/S2/S3/S4 implementation | NOT GRANTED |
| Test execution | NOT GRANTED |
| Paper sandbox | NOT GRANTED |
| Packaging | NOT GRANTED |
| Git | NOT GRANTED / local-only |
| Deploy | DEFERRED BASE-08 B |

Chữ ký từng quyền, scope, ngày: __________. Không tự mở quyền từ option approval.
