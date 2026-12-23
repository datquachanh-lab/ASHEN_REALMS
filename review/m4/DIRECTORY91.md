# Townwalk91 · Bảng người chơi M6

**PARTIAL · RELEASE HOLD** · [Bằng chứng](directory91.json) · [Mẫu tiêu đề và chân bảng](../../tools/m6/placeholder/tab-section.yml)

Trên bản sao localhost riêng, Core giữ nguyên JAR [Townwalk90](AUTH90.md). [PlaceholderAPI 2.12.3](https://github.com/PlaceholderAPI/PlaceholderAPI/releases/tag/2.12.3) và [TAB 6.3.0 dành riêng cho Paper 1.20.5–1.21.4](https://github.com/NEZNAMY/TAB/releases/tag/6.3.0) có SHA-256 khớp GitHub Releases. Không đưa JAR vào kho mã.

- **Offline** · Trình kiểm tra DirectoryProbe khớp 945 tổ hợp giữa nội dung Core và mẫu TAB. Bộ thử thay chuỗi cục bộ, chưa kiểm khách thực.
- **Paper 1.21.4-232** · PlaceholderAPI đăng ký ashen và nminimap. Bộ phân tích thật trả rỗng cho bảy trường khi không có người xem. TAB nhận đúng triển khai Paper 1.21.4 và chỉ bật header-footer. Không bật định dạng tên, đổi đội scoreboard hoặc thứ tự người chơi. Tắt sạch, 0 người, SQLite V4 toàn vẹn và không có hồ sơ.
- **Kiểm log bị từ chối** · Sandbox không truy cập được khóa Yggdrasil và danh sách mã độc từ check.placeholderapi.com. Tùy chọn detect_malicious_expansions vẫn bật. Không coi là đã kiểm an toàn. Không bỏ qua lỗi khi chạy lại.
- **NOT_RUN** · Đăng nhập thật, TAB chuyển từ chờ sang hồ sơ, thay đổi tổ đội, qua cổng, đăng xuất và khả năng hiển thị minimap trên client Vanilla. Khi đủ điều kiện kiểm, đối chiếu tên tầng, cấp, tộc, class, bang, số thành viên trước và sau mỗi thay đổi. Kiểm tên người chơi và scoreboard không bị ghi đè. Không áp dụng lên production.

## Tái kiểm bằng cache

Dùng thư mục riêng `.runtime_sandbox/m4_directory91_cache` với hai tệp chính thức đúng tên và hash trong JSON. Chỉ trên máy đã có đầu vào của [Auth89](AUTH89.md) và Core 90 đã kiểm chứng. Trong PowerShell, lệnh sau biên dịch cầu nối riêng, không biên dịch lại Core. Lưu hash của JAR vừa tạo vì thời gian đóng ZIP có thể khác.

```powershell
python -B tools/m6/placeholder/package_local.py --qa90 --papi .runtime_sandbox/m4_directory91_cache/PlaceholderAPI-2.12.3.jar
```

[Trình kiểm Paper](../../tools/m6/directory91.py) nhận `--bridge-sha` kèm hash đã ghi. Dùng `--diagnose` để đọc riêng bằng chứng của lượt bị từ chối. Tùy chọn này chỉ xuất PARTIAL khi đúng hai lỗi đã ghi. Dùng `--run` riêng trên thư mục mới khi được phép chạy Paper, không kết hợp với chẩn đoán.
