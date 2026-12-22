# Summit80 · Dữ liệu chín thế giới cho sandbox riêng

Gói này dành cho một máy chủ QA mới, chưa có người chơi. Không giải nén đè lên máy chủ hiện có. Không nạp đồng thời với các bản đồ cùng UUID. Các world giữ UUID của Summit05 để Core nhận đúng tầng. Phiên QA71 vẫn tách riêng.

## Kết quả ngày 23/12/2026

| Kiểm tra | Kết quả |
|---|---|
| [Địa hình Summit05](summit05/manifest.json) | 260/260 region khớp SHA-256 từng tệp |
| [Metadata Paper](summit05/paper.json) | 9 UUID riêng, đúng tên, DataVersion 4189, Normal, sinh quái tự nhiên tắt, không có thẻ Player trong Data |
| Bố cục | 7/7 cấu hình V4 khớp tên tầng |
| Khối tại đích | 16 cổng và 9 điểm đáp đúng nền vàng, đủ khoảng trống. Năm cột tại Z 12 của Nexus có nền gạch đá và hai ô khí |
| Đóng gói | Đọc lại 288/288 tệp. Hai lượt có cùng SHA-256. Thử ghi đè bị từ chối, hash cũ nguyên vẹn |
| Paper, client, giao dịch thực | NOT_RUN trên gói mới |

Tệp riêng `.runtime_sandbox/Summit80-private-data.zip` dài 124.918.732 byte, SHA-256 `4075f6e331c5da274ea3fd0457ff9297522a6c776fc5606675f9d1e7db8193a2`. Giữ ở máy phát triển. Không công bố metadata, seed, JAR hoặc ZIP này lên GitHub.

## Dựng lại ở chế độ offline

Dùng Python có PyYAML, chạy tại thư mục dự án. [Công cụ](../../tools/m5/stage_summit80.py) dùng [JAR Townwalk80](../m4/smith-hint80.json) tại `.runtime_sandbox/m4_townwalk80/target/AshenRPG.jar`, cùng restart.log và chín cặp uid.dat, level.dat của `.runtime_sandbox/m4_summit05` đã tắt. GitHub riêng lẻ chưa đủ để tạo lại cùng UUID. Thiếu các tệp cục bộ thì dừng. Không tự tạo UID hay dùng level.dat từ một thế giới khác.

- `python -B tools/m5/stage_summit80.py` dựng lại trong thư mục tạm, kiểm tra và in hash.
- `python -B tools/m5/stage_summit80.py --write` chỉ tạo ZIP nếu tên đích còn trống.

Cấu hình lấy mặc định trong JAR và bật huấn luyện, chuỗi cổng, bãi săn, nhiệm vụ tộc và bảng người chơi. Hội đồng dùng chu kỳ sandbox-80, ngưỡng 2, bật danh vọng và Tro Tàn. Chia XP theo phạm vi. Tắt yêu cầu đóng góp chủ động, quà rèn hướng dẫn, hồi phục thụ động và R4 local. Các kết cục tùy chọn khác giữ mặc định. Không dùng số liệu từ gói này để chứng nhận các chế độ tắt.

## Giới hạn

Chỉ gồm địa hình, metadata, Core, bố cục, config.yml và điểm huấn luyện trong combat.yml. Không có SQLite, playerdata, lịch sử giao dịch, cấu hình bảo mật, giấy chấp thuận EULA, Paper, thư viện, BetterModel, ValtheraVisuals hoặc resource pack. Một phiên mới cần môi trường Paper 1.21.4 build 232 cô lập đã chuẩn bị riêng, world chính world_nexus. Kiểm tra nạp bản đồ, quái, hình ảnh và di chuyển thực tế còn chờ. Không dùng cho production.
