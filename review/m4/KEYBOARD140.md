# Summit140 · Bảng mảnh theo nhân vật

## Cách dùng

1. Trên tầng đang săn, mở `/ashen hunt keys`. Mỗi dòng B1–B4 phân biệt mảnh gọi mini-boss và phần chìa Guardian. Rê chuột lên từng ô để xem mã hàng và số dư trong ví cá nhân. Hàng đang ký gửi và kho bang không tính vào ví.
2. Khi có đủ ba mảnh chưa ghép, nhấp **Ghép B** để mở sân tương ứng cho nhân vật. Hòm chỉ hiện nút **Mở 1** khi có hàng. Nút trong chat mang số tầng, tránh dùng nhầm ở tầng khác. Mọi thao tác vẫn kiểm lại số dư khi ghi.
3. Xem dòng **Guardian** để biết chính xác phần nào còn thiếu. Khi đủ bốn loại, nút **Ghép chìa** xuất hiện. Sau khi đã ghép, bảng tra thêm điều kiện nhiệm vụ bằng cùng phép kiểm dùng cho đăng ký. Lúc vào sân hệ thống kiểm lại toàn bộ thành viên. Lỗi tra cứu không được coi là đủ điều kiện.
4. Ở Nexus, mở `/ah find`, chọn tầng, hoặc gõ `/ah find t1` đến `/ah find t7`. Các nút tìm hàng theo tầng dẫn tới danh sách đúng mã, kể cả khi quyền đã mở. Quay lại qua **Mảnh T…**. Dùng **Ví & bán** nếu muốn ký gửi.
5. Ví dụ, người chơi có 20 phần B1, 1 phần B3 và một phần B4 của tầng khác vẫn thiếu B2 và B4 ở tầng hiện tại. Bấm **Chìa thiếu 1** trên từng dòng để tra giá. So tổng giá và số lượng vì phải mua nguyên lô.

Không đổi tỷ lệ, chi phí, độ khó, bản đồ, schema hay điều kiện đăng ký. [Quy tắc mảnh](FRAGMENTS138.md) · [Kiểm quyền theo sân](LAIR139.md).

## Bằng chứng

- [Offline](keyboard140-offline.json) đạt 177/177 ca tập trung và 2.235/2.235 hồi quy, không bỏ qua. Đã kiểm biên thiếu mảnh, ràng buộc lệnh theo tầng, nút thao tác, trường hợp chưa xác minh nhiệm vụ và gợi ý lệnh.
- [Paper localhost](keyboard140-paper.json) dùng bảy người bán và một người mua tổng hợp. Đăng đồng thời 63 lô một món mỗi lô, giá một vàng. Công cụ đọc nút sau khi chuyển thành JSON Adventure rồi giải mã, lấy mã hàng truy vấn danh sách thật và so cả định danh lô. Sau đó gọi riêng dịch vụ mua. Khi mở lại SQLite, mỗi người bán có 9 vàng, người mua còn 0 vàng và giữ 63 món khác mã. Không còn lô đang bán. Xác minh chỉ đọc sau khi dừng cho thấy 189 biên nhận hoàn tất, chia đều cho đăng bán, mua và bán.
- Đã khởi động lại Paper không kèm công cụ đo và đối chiếu 9 UID world. Lỗi tải khóa Yggdrasil trong môi trường cô lập vẫn tồn tại. Không kiểm đăng nhập, nhấp chat trên client, xác thực công cộng hoặc tải thật. Không thay dữ liệu người chơi. RELEASE HOLD.
- SHA-256 AshenRPG.jar `c738485753daf6413ea177ac931d569afbde9d94828fc2b0d0d03dbc04439189`.
