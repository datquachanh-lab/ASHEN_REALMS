# Sentinel · M3 · Nâng từng món

Mở index.html sau khi giải nén. Chọn tộc, nhân vật, lớp và bậc. Kéo xuống để xem T6 → T7 từ trước và sau. Mỗi hàng bắt đầu với bộ T6, sau đó nâng lần lượt mũ, áo, quần và giày. Mỗi cột giữ những món đã nâng ở cột trước.

## Kiểm tra ngoại tuyến

- 196 bộ dùng chung cho hai giới, 392 atlas. Giữ nguyên T1, vùng UV dự phòng, hình khối và hướng bề mặt của bản houses. Từ T2 thêm nẹp và khảm ở phía sau. Mũ Ranger có chi tiết phía trước. Nẹp vai sớm T2–T3 chuyển sang vai nổi ở các bậc cao.
- mixed/mixed.csv ghi 7 tộc × 4 lớp × 2 mẫu (nam Classic, nữ Slim) × 2 góc × 24 lần đổi từng ô. Đo số pixel RGB khác nhau ở cùng tư thế. mixed/verification.json ghi nhận 710 cặp giống hệt trước chỉnh và 0 sau chỉnh. Ít nhất 20 pixel thay đổi. Chỉ số này không chứng minh người xem phân biệt được mọi bậc ở khoảng cách chơi.
- views.csv ghi 3.920 lượt dựng GPU trên 2 giới × 2 dáng tay × 5 tư thế × 196 bộ. Không phát hiện tay áo lộ trong vùng đo. Kiểm tra Node chọn đúng ảnh ở 392 lựa chọn, 126 bảng ảnh.
- Rà mã BlacksmithGui → PaperWeapons.finishArmor → recalc → queueVisual → renderArmor → verifiedLayer. Mỗi ô lấy tier riêng của instance khi xác minh được quyền sở hữu, revision và trạng thái pack của tất cả người xem. Chưa chạy giao dịch trực tiếp trên bản này.
- Maven offline RegaliaWardrobeTest và RegaliaSkinTest đạt 4/4. NativePackCheck đối chiếu byte tại localhost và từ chối bản sửa trên 10 gói. Chưa chạy lại toàn bộ regression cho bản mới.
- Chưa xác minh F5, nhiều người, hiệu năng, thay tier và kết nối lại trong game. RELEASE HOLD.

## Bản thử .runtime_sandbox/m35_armature/inlay2

- AshenRoyalRegalia.zip SHA-256 6aa1de2e7266c60472c5498cf783f795b63a5a29b77a82e7d2c1630f25a2b2d5
- SHA-1 8cc86a994a57606812835ae7316ae42a3759fba4
- plugin/target/AshenRPG.jar SHA-256 F64A7636A46FC08E28184BFB0EC10AE823D44549B43F474923E9CC2B245B7206

ZIP xem ảnh không chứa plugin hoặc Resource Pack.