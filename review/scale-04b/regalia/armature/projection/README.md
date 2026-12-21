# Human Vanguard T1 · Giáp ở góc nhìn sát nhân vật

[Hình toàn thân](projection-t1-world.png) · [Cận trước khi sửa](inventory-close-0.31-0.png) · [Cận sau khi sửa](projection-close-0.31-0.png) · [Số đo](measurements.json)

Ảnh cận chỉ vẽ giáp, bỏ da để thấy lỗi cắt hình. Màu nền ở khoảng mặt là có chủ ý. Đây là ảnh GPU ngoài game.

## Lỗi và thay đổi

Ở khoảng cách 0,31 khối nhìn thẳng, FOV 70°, khung vuông, bản trước thiếu 27.555 điểm ảnh trong 64.420 điểm ảnh giáp tham chiếu. Mặt trước dùng để phát tia đi qua mặt phẳng cắt gần. Nội suy theo phối cảnh cũng làm sai hệ trục khi cạnh gần và cạnh xa có độ sâu chênh lớn. Bản thử giới hạn độ sâu mặt phát tia theo phép chiếu và dùng nội suy tuyến tính trên màn hình riêng cho tọa độ dựng trục. Tâm khớp và vị trí voxel không thay đổi. Cùng phép đo còn thiếu 1 điểm, thừa 8 điểm và 1 điểm sai độ sâu vượt ngưỡng.

## Đối chiếu

depth.py giải nén thể tích từ gói trước. DepthCheck.java dựng các khối lập phương trực tiếp trên GPU rồi so với shader phát tia bằng cùng phép chiếu. 11 khoảng cách từ 0,14 đến 4 khối, 8 góc xoay, FOV dọc 70° và 100°, phép chiếu vuông và 16:9. Buffer đo 320 × 320 cho cả hai tỷ lệ, không phải ảnh chụp màn hình 16:9. Tư thế đứng thẳng, chỉ vẽ giáp. Độ sâu được quy đổi về khoảng cách dọc trục camera. Chỉ tính sai độ sâu trên pixel xuất hiện ở cả hai ảnh và lệch trên 0,002 khối.

| Trên 352 khung | Trước | Sau |
|---|---:|---:|
| Giáp biến mất toàn bộ | 8 | 0 |
| Thiếu trên 15.940.451 điểm tham chiếu | 1.263.715 | 2.689 |
| Thừa | 4.564 | 1.341 |
| Sai độ sâu vượt ngưỡng | 861.812 | 5.212 |

GuardCheck và depth_report.py cho thấy 198 khung đối chứng không đổi cả màu lẫn độ sâu, gồm các mẫu Vanilla, T2, T1 cũ và T1 mới trong túi đồ. 6 khung phối cảnh T1 thay đổi như dự kiến. Không suy ra đã hết mọi lỗi xuyên hoặc che khuất. Còn cần xem trực tiếp khi F5, đi sát tường, xoay, cúi và mở E. Chưa có kết quả Paper, chưa duyệt mở rộng sang tộc khác.

Gói thử cục bộ tại .runtime_sandbox/m35_armature/projection/AshenRoyalRegalia.zip, SHA-256 16435741f585249b24603f937971f54054174761eee78da121d948c0154353cc. Chỉ hai shader khác bản inventory. Không đổi gameplay, SQLite hay tệp nghệ thuật gốc. RELEASE HOLD.

Maven offline đạt 1.496/1.496, không bỏ qua ca nào. JAR SHA-256 AA3A3B7DDC74FCAA43B6283DD00BAD2308ED72D90F42C51C70CF1608E1B5E408. NativePackCheck đối chiếu sáu ZIP qua localhost và từ chối các bản thay đổi một byte. Bản sao .runtime_sandbox/m35_vanguard_near/server đã khớp dữ liệu m3_kp_session qua fixture_check.verify. Skin Kai của plugin trùng PNG tham chiếu. Chưa khởi động.

## Đoạn xem chuyển động

[Video 12 giây](vanguard-review.mp4) · [Sáu khung hình giải mã từ video](film-review.png)

Reel.java đọc skin do R4Pack phát cho nhân vật thử và hai lớp giáp trong ZIP ở m35_vanguard_near. PoseRead.java lấy 360 mẫu chuyển động đầu vào dựng sẵn qua mã khớp Minecraft 1.21.4. Hai góc cách nhau 180 độ được vẽ cùng thời điểm, shader bản projection. Đã kiểm cả hai góc không có khung trống hay chạm biên. Video 1280 × 720, 30 ảnh/giây, SHA-256 F1D0269B62F6AA72F40A996B08745C8F97351BD413B0248E8D06DC883BEB1607. Không mô phỏng vận tốc mạng, va chạm sàn, vật lý vải, vũ khí hoặc chuyển động của camera F5 thật. Phần vạt sau còn cứng khi nhìn nghiêng. Không tính thay cho nghiệm thu trong game.
