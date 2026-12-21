# M4 · Noctharis, Draconis và Aetherion

[Bản đồ xây dựng](MAP_BUILDER.html) · [Danh sách từng khu và bãi riêng](HUNTING_ATLAS.md) · [Drak’Gor](DRAKGOR.md)

## Mốc xây map

[Cách bàn giao bản sao và đối chiếu UUID từng tầng](MAP_HANDOFF.md)

Mỗi dòng là một world độc lập. Xây lối đến từng tầng từ Nexus. Cổng có nền vàng 3 × 3 dưới chân. Điểm đáp có đúng một khối vàng dưới chân. Để trống ít nhất hai khối theo chiều cao. Tọa độ trong bảng tính ở chân.

| World | Cổng Nexus | Điểm đáp | Cổng về Nexus |
|---|---|---|---|
| floor_05_noctharis | 12, 100, 50 | 0, 70, 0 | 0, 70, 84 |
| floor_06_draconis | 24, 100, 50 | 0, 80, 0 | 0, 80, 84 |
| floor_07_aetherion | 36, 100, 50 | 0, 108, 0 | 0, 108, 84 |

Đích chung khi trở về là (0, 100, 44) tại world_nexus. Trong mỗi thành, giữ cùng Y với điểm đáp. NPC nhiệm vụ tại (−32, Y, −18), thợ rèn tại (32, Y, −18), người trao chìa khóa tại (0, Y, 92). Chừa đường vòng qua cổng về. Không chuyển model qua tầng.

| Tầng | Tâm Guardian | Bán kính sân | Sàn trống tại tâm | Cao trống | Điểm đăng ký phía bắc |
|---|---|---:|---|---:|---|
| 4 · Primal Behemoth | 0, 66, 860 | 55 | 23 × 23 | 11 | 0, 66, 842 |
| 5 · Veiled Prophet | 0, 70, 860 | 55 | 15 × 15 | 13 | 0, 70, 846 |
| 6 · Crimson Dragon Lord | 0, 82, 880 | 65 | 55 × 55 | 20 | 0, 82, 846 |
| 7 · Celestial Sentinel | 0, 110, 900 | 75 | 57 × 57 | 26 | 0, 110, 865 |

Nền đặc, bằng phẳng, không dùng magma. Để riêng sân chờ 9 × 9 tại điểm đăng ký. Nhóm tối đa năm người, từng người có chìa khóa, chọn ô 8 hoặc 9 trống, giữ Shift và nhấp phải mặt trên khối. Đợi ngoài vị trí sinh boss trong 10 giây. Giữ trống cả khoảng trên đầu, kể cả mái vòm và đèn treo.

## Bản sắc và tiến độ

- **Duskveil Abbey** · Dùng tháp chuông giữa sương làm mốc. Chia đường vào giáo đường qua nghĩa địa và phố cổ. Qua cổng sau khi đạt cấp 30 và hoàn tất Drak’Gor. Thu Grave Metal và Soul Fragment. Hạ 16 quái nhiệm vụ, chứng minh T6, hạ 4 tinh anh và 1 mini boss. Nhận Soul Prism cùng ấn sau Veiled Prophet.
- **Scalewatch Bastion** · Cầu bazan nối sườn dung nham và vách băng. Chừa khoảng trời mở trên đỉnh bão. Qua cổng sau khi đạt cấp 37 và hoàn tất Noctharis. Thu Draconic Scale và Elemental Heart. Hạ 18 quái nhiệm vụ, chứng minh T7, hạ 5 tinh anh và 1 mini boss. Nhận Moon Fragment cùng ấn sau Crimson Dragon Lord.
- **Solis Sanctum** · Đảo sao và cầu ánh sáng dẫn vào vành hoàng đạo. Giữ sàn liền khối quanh điểm đáp. Qua cổng sau khi đạt cấp 45 và hoàn tất Draconis. Thu Astral Alloy và Divine Essence. Hạ 20 quái nhiệm vụ, chứng minh T7, hạ 5 tinh anh và 2 mini boss. Celestial Sentinel trao quyền nhận Celestial Sigil cùng ấn cuối. Không tạo tầng 8. Nội dung kết thúc tại Eternal Nexus chưa nghiệm thu.

Mỗi tầng cần 4 nguyên liệu chính và 2 phụ ở bước săn. Chỉ tính loài mục tiêu sau khi đã nhận bước tương ứng. Tầng 7 dùng đá T6 trong cấu hình thử theo nhiệm vụ và Lò Rèn. Tên upgrade_stone_t7 trong bảng chiến lợi phẩm gốc không có công thức tương ứng. Không mở T8.

## Đối chiếu sandbox

[Kiểm tra cổng, săn và thưởng](summit-paper.json) · [Kiểm tra boss](summit-bosses-paper.json). JAR `2c90433b11a1b5d912bea82d0f8724a1152815a32f685488a25db3207dc9d6f5`. 256/256 ca tập trung, 1.684/1.684 hồi quy.

- Offline kiểm chuỗi bảy tầng, biên nhận chế tạo và nâng cấp, từ chối sai đời, quyền sau restart và tất cả tổ hợp cờ cổng. Cấp độ và kết quả nâng cấp được chuẩn bị trong dữ liệu thử.
- Paper đã kiểm bốn UID world, điểm đáp thiếu nền, bị chắn và an toàn, chín NPC và hai lần đọc quyền mỗi tầng. 4.320 thực thể thật từ vị trí người xem mô phỏng. Mỗi khu 240 quái. Số tinh anh theo thứ tự trong bản đồ lần lượt là 10/10/9/10/18/12, 6/6/9/22/16/12 và 6/7/6/9/7/19.
- Lần thử đầu có dữ liệu sai ở cấp 50 còn 730 XP. Core từ chối giao dịch. Bản sao mới dùng API cộng XP lên cấp 50, còn 0 XP. Ba yêu cầu thưởng mô phỏng được gửi lại mỗi yêu cầu một lần. Đối chiếu đúng ba biên nhận mới, biến động vàng và ví, không cộng thêm XP.
- 12 mini boss và ba Guardian có 84 yêu cầu hoạt ảnh khớp thời lượng và tên clip. Mỗi Guardian kiểm năm cấu hình số thành viên, sát thương trực tiếp 290 qua Core và hai quân viện trợ cùng tầng. Không có client, chưa thử đi qua cổng hoặc đánh boss bằng người chơi thật, chưa chứng nhận tải.
- Các cờ cổng và khu săn mặc định tắt. Bản thử cần mở lần lượt các cổng và khu săn trước đó rồi bật `progression.nexus-<tên tầng>-gate` và `progression.<tên tầng>-hunts` với noctharis, draconis, aetherion. Không thay cấu hình production.

### Bổ sung điểm tập trung

[Kiểm chứng điểm đăng ký](rally-paper.json) · JAR `9be0b4d1e1f02ed409083835f57692203f49bb041d97b6eb5d164c654cc44c9d`. 257/257 ca tập trung và 1.685/1.685 hồi quy. Trên Paper, năm Husk đứng ở tâm làm vị trí sinh không hợp lệ ở tầng 6 và 7. Sau khi chuyển năm thực thể tới điểm tập trung, cả bốn Guardian tầng 4–7 đều xuất hiện đúng tâm và đúng model. Chưa thao tác đăng ký từ client. Các phép thử săn và nhận thưởng phía trên dùng JAR trước khi thêm điểm đăng ký.

RELEASE HOLD.
