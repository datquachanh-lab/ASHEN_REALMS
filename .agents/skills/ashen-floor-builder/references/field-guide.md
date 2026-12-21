# Sổ tay dựng tầng từ Valthera

Đường dẫn tính từ gốc dự án. Nếu thiếu tệp, tìm đúng worktree. Không chạy nhầm công cụ cũ lên save người dùng.

## Từ tài liệu đến thiết kế

- Trích một bản ghi floors khớp world trong review/m4/grade-book.json. Ghi tâm thành, cổng, NPC, điểm đầu cuối đường, đường bao khu, cấp thấp/cao, xác suất tinh anh, vùng trống cho loại lớn nhất, cao độ và bề rộng. Đếm lại và kiểm trùng model giữa các world. Không gán chỉ số tầng 1 cho các tầng khác.
- Đọc review/m4/VALTHERA_BUILD_BRIEF.md và review/m5/frame03/README.md làm ví dụ. Tầng 1 dùng khung 2.500 × 2.500, sáu bãi theo ba nhóm cấp 1–3, 4–6, 7–8, bốn sân mini, một sân Guardian. Chỉ số bãi trong spawns.tsv bắt đầu từ 0.
- Với mỗi nguồn ghi tên, URL, ngày xem, điều quan sát được, nguyên tắc chuyển thể, phần không lấy và phép kiểm. Ưu tiên bản đồ chính thức cho phân khu, bài cập nhật server cho lý do thay đổi luồng đi, ảnh công trình cho vật liệu. Xem [Wynncraft](https://map.wynncraft.com/) và liên kết Hypixel, Medieval Port trong review/m5/README.md. Ví dụ từ nghề đóng tàu, tạo cần cẩu làm dấu chỉ hướng từ cầu đến bến, kiểm đường chân trời từ hai phía. Tự dựng hình khối. Không nhập tài sản được bảo hộ của server khác chỉ vì có bản tải công khai.
- Ghi khác biệt theo tầng. Ví dụ Sylvaris phân luồng rễ và tán, kiểm khoảng không dưới cầu và đường quay về khi rơi. Aetherion kiểm điểm rơi, nhịp cầu và bóng đảo. Không dùng cùng một nền rồi đổi màu.

## Phân công 10 vai

1. Đồ thị đường, cổng, đường tắt và cấp độ.
2. Định dạng world, ghép mảnh, kiểm hash và đọc lại độc lập.
3. Ngôn ngữ hình khối, màu, nguồn và ánh sáng.
4. Đường và cầu.
5. Khu sản xuất gắn địa hình.
6. Điểm mốc nhận ra từ xa.
7. Sân chiến đấu và đường rút.
8. Thành, chợ và nhà dịch vụ.
9. Phản biện độc lập từ góc nhìn người mới, xét đường cụt và mốc bị che.
10. Phản biện độc lập sân đấu, tầm nhìn, hai cánh, mật độ, vùng kẹt.

Mỗi nhóm giao vùng bao, danh sách ô cấm, ảnh và ca lỗi. Một người ghép. Giao điểm hai đường phải tồn tại thật trên dữ liệu khối. Kiểm từ cả hai phía, kể cả các đoạn không nằm trên đường ngắn nhất.

## Thứ tự công cụ

Đọc tools/m5 trước khi điều chỉnh. valthera.py, south.py, schematic.py, anvil.py, anvil_verify.py, paper_frame.py và hunt_report.py có hằng số hoặc đường dẫn tầng 1. Không chạy trực tiếp cho tầng khác. Tách tham số world, chỉ số, palette, vùng, roster, lượng mẫu, điểm kiểm, thư mục và hash. Dùng đầu ra chưa tồn tại, Python không bật -O.

1. Kiểm dung lượng. Khung mẫu 737.500.000 vị trí cần khoảng 1,48 GB riêng cho mảng 16 bit. Ghi trục X,Y,Z gốc, mảng Y,Z,X. Kiểm tọa độ âm và mép chunk.
2. Xem roads.py, hunts.py, guilds.py và verge.py để phân tách đường, mốc, nội thất và cây. Dùng relief.py và Vista.java cho bản tổng, tầm mắt người chơi, ngày và đêm. Kiểm nhịp mái, bóng sâu, lối vào, ánh sáng, biến thể, tường phẳng và vật thể lơ lửng. Ghi ảnh nào chỉ là xấp xỉ.
3. schematic.py đọc ngược từng mảnh, floor_audit.py kiểm độ phủ, approaches.py kiểm đường từ bãi đến mốc và từ NPC vào nhà. anvil_verify.py so mọi trạng thái khối kể cả thuộc tính với mảng gốc. Dùng tools/m4/walk_roads.py và arena_check.py trên đúng world. Không nới bộ lọc để biến cảnh báo thành đạt.
4. Xem mục plugin trong review/m5/README.md. Chọn WorldEdit cho thử mảnh, FAWE thay WorldEdit nếu cần hàng đợi lớn. Kiểm phiên bản và phụ thuộc trước khi thêm VoxelSniper hay BlueMap. Không tự tải, mở cổng hoặc ghi đè save. Thử một mảnh tại đúng offset và đối chiếu sau undo, lưu và mở lại.
5. Nếu đã duyệt sandbox, cô lập world trống, không chép playerdata thật. Ghi hash region, Paper, Core và probe. Đo vùng an toàn, đường, mặt đáp, vùng quái thường lẫn tinh anh, khoảng sinh, mã model, cấp và dọn quái. Tách lượt gọi trực tiếp khỏi lượt ngẫu nhiên. Ghi vị trí người xem thật hay giả lập. Shutdown sạch, kiểm log và đọc lại region. Giữ log gốc và bảng trích.
6. Nếu Skydive khả dụng và được phép, kiểm từ vị trí spawn, từng ngã rẽ, giữa bãi và lối rút, lặp ban đêm. Nếu không có, ghi NOT_RUN. Đường tìm được bằng thuật toán không chứng minh điều hướng thực tế, khả năng chịu tải hoặc mỹ thuật client.

Bảng bàn giao mỗi ca nên có world, tọa độ, bản dựng, kỳ vọng, quan sát, nguồn, trạng thái và phần chưa kiểm. Đánh dấu lỗi mất đường, sai tầng hoặc chặn sân trước khi tăng trang trí.

## Bài học khi ghép Sylvaris

- Đối chiếu terrain_v4.json với grade-book trước tài liệu nền phẳng cũ. Kiểm tất cả model trong mob_models.sha256. Xem review/m5/sylvaris/frame04/README.md.
- Tính vùng cấm đặt công trình theo toàn bộ cross_sections, gồm khoảng chạy và khoảng trống cần cho boss. Đặt tượng lùi sau vùng đó. Kiểm ngược các điểm bắt buộc phải có vật liệu trang trí. Một khoảng trống hợp lệ vẫn có thể thiếu cả vòm như lần thử cổng Sylvaris.
- Đo từng cặp ô ở bốn mép ghép, phân biệt mặt nước với đáy. Giữ nền đường ưu tiên. Nếu có bờ thẳng đột ngột, chuyển cao độ bên ngoài rồi đo lại.
- So cả biome sau xuất, độc lập với phép so khối. Đếm từng section theo biome mong đợi. Kiểm phần thừa ngoài khung ở các chunk biên, tránh nước đổ vào khoảng rỗng.
- Dùng tools/m5/sylvan_verify.py làm ví dụ. Kiểm trước và sau khi Paper lưu, phân biệt tọa độ thử trực tiếp và lượt ngẫu nhiên. Kiểm lại góc nhìn ngày đêm khi dời mốc. Ghi rõ khi ảnh bị giới hạn bởi vùng render.
