# Summit132 · Gói chung cho người chơi ở máy khác

**Phạm vi** · F1-03, Minecraft Java 1.21.4. Phần máy chủ và đóng gói. Chưa phát qua mạng thật, chưa kiểm client, chưa triển khai lên máy chơi qua VPN. RELEASE HOLD.

## Vì sao cần thay đổi

Người chơi ở máy khác không thể lấy pack từ địa chỉ loopback của máy chủ. Bộ này cho phép quản trị viên phân phối một ZIP tĩnh qua HTTPS. Không cần mở máy chủ HTTP mới, chuyển tiếp cổng hay thay đổi xác thực. Bộ R4 gán skin động vẫn giới hạn trong sandbox cục bộ. Không dùng gói chung để đổi UUID.

## Vận hành khi được duyệt

1. Dùng Core Summit132, ValtheraVisuals 0.5 và cùng 162 model đã kiểm. Chạy [công cụ](../../tools/m6/expedition132.py) với ba tham số theo thứ tự `AshenRoyalRegalia.zip`, `BetterModel/build.zip`, đường dẫn mới cho `AshenExpedition132.zip`. Dùng Python 3.11+ và bản zlib cho ra đúng dấu kiểm. Nếu sai hash, dừng và kiểm đầu vào hoặc phiên bản nén. Không thay dấu kiểm để bỏ qua sai khác.
2. Đối chiếu [manifest](expedition132-pack.json) trước khi cấp phát. Chỉ phân phối khi có quyền. ZIP chứa tài sản giao diện, giáp, vũ khí, bản đồ và mô hình quái. Không lưu ZIP, URL thật, dữ liệu tài khoản hay thế giới lên GitHub.
3. Khi có nơi lưu được duyệt, cấu hình `royal-ui.expedition-url` trong `plugins/AshenRPG/config.yml` trỏ thẳng đến tệp HTTPS tĩnh. Ví dụ bên dưới dùng tên miền dành cho thử nghiệm, không phải máy tải. Không đặt thông tin đăng nhập, tham số truy vấn hoặc fragment trong URL. Giữ `r4-local.enabled: false` và để trống `resource-pack` của server.properties. Nếu có cấu hình royal-ui, thêm khóa con vào đó.

```yaml
royal-ui:
  expedition-url: "https://pack.example.invalid/AshenExpedition132.zip"
```

4. Khởi động sạch. Sau khi vượt bước đăng nhập, người chơi nhận lời mời tùy chọn cho một gói. Để bật mô hình quái, tất cả người đang xem trong cùng thế giới cần tải thành công. Nếu có người chưa nhận, hệ thống dùng Husk cho cả thế giới. Trạng thái gói không xác nhận quyền sở hữu trang bị. Khi vào lại, người chơi có phiên mới.
5. Quay lại chế độ cũ bằng cách bỏ khóa expedition-url rồi khởi động lại. Hai gói cục bộ chỉ khả dụng khi đúng điều kiện sandbox cũ. Không thay tệp dữ liệu nhân vật, world hay gamerule.

## Giới hạn kiểm chứng

- [Kiểm thử offline](expedition132-offline.json) kiểm cả lỗi tải, từ chối, kết quả muộn sau thất bại và kết nối mới. Dữ liệu gói được đối chiếu riêng, gồm 6.743 mục overlay. SHA-1 dùng cho lời mời của Minecraft, SHA-256 dùng cho bản phân phối.
- [Paper](expedition132-paper.json) thử với cấu hình tạm trên bản sao trắng. Lượt đầu chỉ nghe cổng game localhost, không có HTTP nội bộ. Đã khôi phục cấu hình và bỏ plugin đo trước lượt restart kiểm cơ chế hai gói. SQLite V4 không có hồ sơ. Lỗi khóa online do môi trường cô lập và cảnh báo marker trước khi nạp world được giữ trong hồ sơ.
- **NOT_RUN** · Máy tải thật, tải qua VPN, chấp nhận/từ chối bằng client, lớp phủ F5, hình quái, mốc minimap và hiển thị sau vào lại. Khi thử thực tế, cần kiểm cả trường hợp một người từ chối, hai người cùng nhận và một người rời thế giới. Chưa chốt F1-02, F1-03 hay F1-05 trên client.
