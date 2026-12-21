# Ashen Realms · Sổ dựng bảy tầng

[Mở bản tra cao độ](GRADE_BOOK.html) · [Xem đường săn theo cấp](DAWNWATCH_ROUTES.html) · [Lối ra Dawnwatch](DAWNWATCH.md)

Giải nén trước khi dùng. Mở GRADE_BOOK.html bằng trình duyệt. Chọn tầng, sau đó chọn mốc trên bản đồ hoặc nhập X, Z và nhấn **Tra ô**. Dùng **Phóng gần** để xem đường quanh mốc. Mỗi tầng có một CSV riêng. Tệp portal-columns.csv ghi cả Nexus và Eternal Nexus.

## Chỗ sinh quái

Mở từng bãi trong bản tra để xem kích thước đề xuất. Chừa nhiều khoảng nền vuông, phẳng và thoáng cách tâm 18–44 khối. Cây, dây leo, đèn và cỏ trong khoảng trống đều có thể chặn sinh quái. Ưu tiên mặt đặc, tránh magma. Không cần san phẳng toàn bãi.

Ở rìa bãi, nền và khoảng trống phải đỡ cả thân quái khi xoay. Ví dụ bề rộng 9 cần chừa 4 khối mỗi bên quanh ô chân, kể cả ngoài đa giác. Gói đã tính phần rìa cho người đứng giữa bãi. Nếu dựng vách, đặt trụ cầu hoặc đào mương sát biên, kiểm lại các vị trí bên cạnh.

Trong **spawn-sites.csv**, mỗi hàng ứng với một loài trong một bãi. `width` và `depth` là cạnh nền vuông. `air` là số khối trống từ chân lên. `fits` đếm vị trí phù hợp khi đứng ở giữa ô tâm trong mô hình thiết kế. `example_x/y/z` là một ví dụ đặt chân quái. Đây không phải điểm sinh cố định hay xác suất. Quái tinh anh có thể cần mặt nền khác quái thường.

| Tầng | Bãi cần cao thoáng 4 khối |
|---|---|
| Valthera | Không có, giữ 3 khối |
| Sylvaris | 1, 3, 4, 5 |
| Khazrund | 1, 4 |
| Drak’Gor | 4, 5, 6 |
| Noctharis | 1, 2, 3, 4, 6 |
| Draconis | 3, 5, 6 |
| Aetherion | 4, 5, 6 |

## Dựng theo thứ tự

1. Tạo từng world độc lập. Đặt đúng điểm đáp và cổng về trước. Người chơi sang tầng khác qua Nexus.
2. Ưu tiên đường từ thành ra bãi 1–2, rồi bãi 3–4 và bãi 5–6. Luôn giữ thông lối về. Đường săn có bề rộng dự trù ít nhất chín khối ở các đoạn thẳng. Bãi cùng dải cấp là hai lựa chọn.
3. Chừa nền riêng cho bốn mini boss và Guardian mỗi tầng. Tâm chờ của mini boss nằm trong sân. Không đặt NPC an toàn ở đó.
4. Đặt đúng một khối crying_obsidian tại ô đánh dấu đăng ký Guardian trên mỗi tầng. Giữ khoảng trống cho thân boss và cả hai viện binh.
5. Dựng cảnh quan bên ngoài phần đã đánh dấu theo chủ đề của tầng. Tránh cột, tường, lá và đèn chắn lối. Đo lại trên bản sao sau khi dựng.

## Đường tới NPC

Chọn tên NPC ở cuối danh sách mốc để xem lối đi từ thành. Bảng npc-routes.csv ghi X/Z từng lần rẽ và Y chân của đích. Đây là mốc cấu hình. Core có thể chọn chỗ trống gần đó để đặt NPC.

- Valthera đi qua (103, 196), (103, 220) đến Vance tại (95, 66, 220). Tại thợ rèn Gareth có đe ở mốc (115, 66, 172) trên bản thử. Có thể tiếp cận ô (114, 66, 172). Chưa đo tương tác.
- Tầng 2–7 đi qua (8, 60), (8, 92), rồi về (0, 92) để gặp người giữ chìa khóa. Lối này tránh cổng Nexus tại (0, 84). Drak’Gor cần thêm 537 cột đỡ cho đường NPC trên địa hình hẻm núi.

## Cách đọc CSV

Mỗi hàng là một dải liên tục tại Z cố định. Tính cả x_start và x_end. Ví dụ Valthera tại X 95, Z 175 có chân ở Y 66, nền vàng tại Y 65.

- **feet_y** là Y chân. **top_block_y** là Y của khối nền, thấp hơn một đơn vị.
- **air_from** đến **air_to** là khoảng trống đề xuất, tính cả hai đầu. Đường thường chừa ít nhất ba khối. Cổng cần AIR ở hai khối đầu. Khi gộp với bảng cổng, lấy khoảng trống lớn hơn.
- **support = 1** đánh dấu phần ngoài nền dự kiến, cần bắc cầu, mở bờ hoặc xây bệ. Số 0 vẫn phải kiểm độ chắc và độ cao của nền thật.
- **gold_block = 1** đặt vàng ở cao độ nền. Bảng cổng bao gồm 16 cổng 3 × 3 và 9 điểm đáp một ô. Bảy bảng tầng lặp lại 70 cột thuộc cùng các vị trí, không cộng hai lần.
- **crying_obsidian = 1** đánh dấu đúng tâm đăng ký. Nếu cả hai cờ vật liệu bằng 0, chọn khối nền đặc phù hợp mỹ thuật và kiểm lại va chạm.
- Trong JSON, mỗi phần tử cross_sections gồm Z, X đầu, X cuối, Y chân, số khối trống, cờ. Cờ cộng dồn 1 cho nền đỡ, 2 cho vàng, 4 cho crying_obsidian.

| Tầng | Y chân tại thành | Y chân tại điểm đăng ký | Cột cần đỡ |
|---|---:|---:|---:|
| Valthera | 66 | 74 | 2.260 |
| Sylvaris | 70 | 72 | 0 |
| Khazrund | 62 | 62 | 0 |
| Drak’Gor | 66 | 66 | 8.919 |
| Noctharis | 70 | 70 | 0 |
| Draconis | 80 | 82 | 0 |
| Aetherion | 108 | 110 | 33.697 |

## Phạm vi kiểm chứng

Thiết kế đề xuất dùng mặt nền theo cao độ thành ở các bãi thường và dốc chuyển một khối sau mỗi bốn khối ngang theo bán kính sân. Có thể điều chỉnh dáng núi, cầu và phố miễn giữ mốc, độ thông thoáng và đường tiếp cận. Không tự san phẳng map theo CSV. Các ô không có trong bảng để người dựng quyết định.

Mô phỏng trên lưới thiết kế gồm 1.182.281 cột, 39.688 dải. Có đường qua các mốc của 455 tuyến săn và bảy lối về, đủ chỗ đặt 28 mini boss, bảy Guardian và hai viện binh mỗi Guardian theo kích thước đã ghi. Kiểm bốn hướng, chênh tối đa một khối mỗi bước, không dùng nhảy xa hoặc bơi.

Đây là dữ liệu thiết kế. Bản thử phẳng vẫn thiếu nền hoặc có vật cản tại nhiều vị trí. Chưa nghiệm thu địa hình thật hay thao tác người chơi. Không cài gói này vào plugin. RELEASE HOLD.
