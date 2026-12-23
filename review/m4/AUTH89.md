# Townwalk89 · Xác thực trước khi mở hồ sơ

**RELEASE HOLD.** Lượt này chỉ xác minh kiểm thử offline và thứ tự khởi động Paper. Chưa có phiên đăng nhập thực tế.

## Phạm vi

Core khai báo AuthMe là phụ thuộc tùy chọn. Khi phát hiện AuthMe, Core chờ LoginEvent hoặc RestoreSessionEvent không bị hủy, sau đó hỏi [API AuthMe](https://github.com/AuthMe/AuthMeReloaded/wiki/Hooking-into-AuthMe) trên luồng chính. Tín hiệu đơn lẻ hoặc trạng thái API đơn lẻ đều chưa đủ. Khóa theo đối tượng kết nối, không dùng lại quyết định cũ cho UUID đăng nhập lại. Đăng ký tài khoản riêng chưa mở được hồ sơ.

- Hồ sơ, mở phiên Core, đăng ký ngoại hình, xử lý lớp giáp lúc vào và đề nghị gói Royal UI cùng chờ xác minh. Có kiểm tra trước khi xử lý lệnh và gợi ý của /ashen, /trade, /ah.
- LogoutEvent, API mất xác thực sau khi mở hoặc plugin AuthMe bị tắt sẽ thu hồi phiên. Core yêu cầu kết nối lại. Khi AuthMe không cài và không bắt buộc, giữ luồng cũ.
- Riêng bản sao QA có `authme-required: true` ở cấp gốc của cấu hình AshenRPG. Nếu thiếu nhà cung cấp khi yêu cầu, chặn phiên. Tùy chọn này không tự bật ở các server khác. Không dùng cấu hình QA làm cấu hình công khai.

## Bằng chứng

[Offline](auth89-offline.json) · 62/62 tập trung và 2.097/2.097 hồi quy, 303 XML. So khớp 729 đầu vào, plugin.yml và 7 lớp thay đổi với JAR. Năm ca LoginGateTest kiểm logic phiên độc lập, chưa phát event người chơi trong Paper.

[Paper](auth89-paper.json) · [Công cụ](../../tools/m6/auth89.py) tạo sandbox mới trên Summit82, không dùng DB AuthMe hay nhân vật cũ. Lần đầu không cài AuthMe. Lần sau dùng các JAR [Compass88](COMPASS88.md) và gói minimap. Log guarded theo thứ tự AuthMe bật → Core lấy API và đăng ký sự kiện → Core bật. Hai lần thoát 0, tám world ngoài Nexus cùng UID, SQLite V4 toàn vẹn, không có hồ sơ. Khóa Yggdrasil không truy cập được ở chế độ cô lập, GeoIP chưa bật.

## Chưa xác minh

AuthMe Legacy chạy ngoài dải phiên bản công bố. Chưa xác minh đăng ký rồi đăng nhập, thứ tự khôi phục phiên so với PlayerJoinEvent, phiên đang chết, đăng xuất lúc tải hồ sơ, thay tài khoản, plugin bị vô hiệu hóa khi có người online, gợi ý lệnh, hay bảo vệ kho và mọi tương tác trước xác thực trên client. Nếu tín hiệu đến trước khi đăng ký kết nối hoặc không tới, hồ sơ vẫn đóng. Cần đo chi phí kiểm tra API mỗi tick khi có tải. Không suy ra an toàn production từ kiểm thử khởi động.
