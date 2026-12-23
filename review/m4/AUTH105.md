# Summit105 · Tài khoản và thông báo tiếng Việt

**Sandbox localhost · RELEASE HOLD.** [Bằng chứng Paper](auth105-paper.json) · [23 câu tiếng Việt](../../tools/m6/auth105-vn.yml) · [Bảng phiên bản và SHA-256](auth105-plugins.json)

## Từ màn hình vào game

Dùng bộ dịch tiếng Việt đi kèm AuthMe, thay 23 câu thường gặp. Lời nhắc dùng hình thoi vàng, lỗi có dấu chấm than, xác nhận có dấu kiểm. Mỗi câu có nhãn chữ để phân biệt cả khi màu không rõ. Lệnh mẫu chỉ có chỗ điền, không ghi mật khẩu. Đăng ký thành công và đăng nhập thành công có hai thông báo riêng.

Gói cục bộ `.runtime_sandbox/Summit105-private.zip` giữ 741 tệp của [Summit104](../m5/SUMMIT104.md) nguyên byte. Thêm messages_vn.yml và config.yml tối thiểu cho AuthMe, đặt `settings.messagesLanguage` thành `vn` và `settings.perPlayerLocale` thành `false`. Đây là lựa chọn cho máy thử tiếng Việt. Sau cả ba lần dừng, toàn bộ giá trị cấu hình AuthMe khớp với cấu hình sinh từ Summit104 ngoài hai trường này. Không sao chép tài khoản hoặc thông tin kết nối.

## Đo trên Paper

[Trình kiểm tra](../../tools/m6/auth105.py) dùng Paper 1.21.4 build 232, Core 103, bảy plugin và [công cụ đo tạm](../../tools/m6/Auth105Probe.java) trong lượt đầu. AuthMe Messages.retrieve trả đúng 23/23 chuỗi cho từng người nhận mô phỏng vi_VN và en_US, gồm mã màu và dấu xuống dòng. Không gửi tin nhắn đến người chơi. Sau khi gỡ công cụ, mở lại cùng sandbox hai lượt fresh và restart. Cả ba lần dừng mã 0. Giữ nguyên 9 ID thế giới, SQLite V4 toàn vẹn, 0 tài khoản và 0 hồ sơ.

Đọc lại bằng `python -B tools/m6/auth105.py --report-only` với cache thử và cổng 25755 trống. Chỉ dùng `--run` với thư mục m4_auth105 chưa tồn tại.

## Giới hạn

Đã kiểm plugin.yml của sáu tệp Paper và Spigot 1.21 từ [6.0.0](https://github.com/AuthMe/AuthMeReloaded/releases/tag/6.0.0), [6.0.1](https://github.com/AuthMe/AuthMeReloaded/releases/tag/6.0.1) và [6.1.0](https://github.com/AuthMe/AuthMeReloaded/releases/tag/6.1.0). Tất cả khai báo API 1.21.11. Giữ JAR Spigot Legacy 6.1.0 trong sandbox, ngoài dải hỗ trợ 1.16–1.19 đã công bố. Không sửa metadata. Chưa có kết luận cho các dòng khác.

GeoIP chưa bật, máy thử ngoại tuyến không lấy được khóa Yggdrasil, còn 15 cảnh báo mốc minimap mỗi lượt. Đăng ký, đăng nhập, khôi phục phiên, hiển thị phông chữ trên client và xác thực công khai đều chưa kiểm ở mốc này.
