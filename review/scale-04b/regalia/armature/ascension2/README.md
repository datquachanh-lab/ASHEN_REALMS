# Human Vanguard • Thay đổi ngoại hình giáp theo tier

Mẫu phát triển M3 cho Minecraft Java 1.21.4. Chưa phát hành. tiers.png là hình chính diện, pieces.png ghép các vùng của 28 lần mặc đơn lẻ trên skin R4. Mỗi ảnh t1.png đến t7.png có cả mặt trước và sau. run.png là dáng chạy T7. Tất cả là kết quả GPU ngoại tuyến.

| Tier | Dấu hiệu chính |
|---|---|
| T1 | Thép bạc, sao và sư tử vàng, vải xanh, đá giữa trán |
| T2 | Hai chấu bên vương miện, gờ vai xanh, khóa thắt lưng và nẹp gối |
| T3 | Sao nổi bốn tia, đá ở hai thái dương, chỉ vàng trên giáp đùi |
| T4 | Cánh vai, đá đính vai, nẹp sườn và cổ chân |
| T5 | Vành men xanh trên trán, đá cổ tay và viền xanh dưới ngôi sao |
| T6 | Vai nâng cao, nhiều chấu, hai lớp nẹp sườn và mũi giày xanh |
| T7 | Đỉnh miện lam, cánh vai cao, các đường vàng chữ V, giáp ống chân và đá mũi giày |

Gói .runtime_sandbox/m35_armature/ascension2/AshenRoyalRegalia.zip dùng SHA-256 94084c0d9e320241f10ec2fadccc6df1fe312cc0299d586a9b7e21e1b5958084, SHA-1 0d89809e6446bc5da7e154ff09d424e105ef43de. Tạo bằng ui/royal/armature/ascension.py --final --pack từ dual. Chỉ 12 atlas T2–T7 và giới hạn vùng vẽ trong fragment shader thay đổi. Bảo toàn vùng ảnh dự phòng, so khớp sau giải mã. Không sửa V5, skin, công thức hoặc quyền sở hữu.

PaperWeapons.verifiedLayer và wardrobe chọn theo tộc, class và tier của từng món khi đủ điều kiện. Giới tính dùng chung lớp giáp. everyoneReady yêu cầu tất cả người chơi đã nhận pack. Không suy ra từ file rằng nâng cấp giáp đã khả dụng cho mọi bậc trong Lò Rèn.

## Kiểm tra

tier_report.py --final xác minh JSON, so khớp atlas, kiểm từng món và 14 CSV. T1–T4 dùng kết quả từ gói đầu vì phép đối chiếu byte chỉ phát hiện khác biệt ở 3 atlas thân T5–T7. Dựng lại đầy đủ các bậc đã đổi. Mỗi món có thay đổi pixel qua cả sáu lần chuyển bậc. Mũ T4→T5 tăng từ 120 lên 1.246 pixel khác, giày T6→T7 từ 32 lên 1.568 trên cặp góc đứng. Xem tiers.json.

Bộ đủ bốn món có 0 pixel tay áo nền trong vùng đo trên 7 × 2 × 720 góc. Giới hạn như ../dual. Chưa kiểm F5 thực tế, trang bị trộn bậc, chuyển bậc qua Thợ Rèn hoặc các tộc và class còn lại trong mẫu này. Vai T7 còn cạnh phẳng ở một số góc sau. RELEASE HOLD.
Maven offline 1.496/1.496, không bỏ qua ca nào. JAR thử E3B6C3E4340FD86BCACF94F885E46700E7E45D6D0E9FEA2C529CE995DA294448. NativePackCheck xác minh 8 gói qua localhost, từ chối các bản thay một byte. Không chạy Paper hoặc client.
