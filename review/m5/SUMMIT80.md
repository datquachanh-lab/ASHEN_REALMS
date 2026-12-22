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
| Paper | Đạt khởi động, phục vụ hai ZIP và khởi động lại trên localhost |
| Client, giao dịch thực | NOT_RUN trên gói mới |

Tệp riêng `.runtime_sandbox/Summit80-private-data.zip` dài 124.918.732 byte, SHA-256 `4075f6e331c5da274ea3fd0457ff9297522a6c776fc5606675f9d1e7db8193a2`. Giữ ở máy phát triển. Không công bố metadata, seed, JAR hoặc ZIP này lên GitHub.

## Dựng lại ở chế độ offline

Dùng Python có PyYAML, chạy tại thư mục dự án. [Công cụ](../../tools/m5/stage_summit80.py) dùng [JAR Townwalk80](../m4/smith-hint80.json) tại `.runtime_sandbox/m4_townwalk80/target/AshenRPG.jar`, cùng restart.log và chín cặp uid.dat, level.dat của `.runtime_sandbox/m4_summit05` đã tắt. GitHub riêng lẻ chưa đủ để tạo lại cùng UUID. Thiếu các tệp cục bộ thì dừng. Không tự tạo UID hay dùng level.dat từ một thế giới khác.

- `python -B tools/m5/stage_summit80.py` dựng lại trong thư mục tạm, kiểm tra và in hash.
- `python -B tools/m5/stage_summit80.py --write` chỉ tạo ZIP nếu tên đích còn trống.

Cấu hình lấy mặc định trong JAR và bật huấn luyện, chuỗi cổng, bãi săn, nhiệm vụ tộc và bảng người chơi. Hội đồng dùng chu kỳ sandbox-80, ngưỡng 2, bật danh vọng và Tro Tàn. Chia XP theo phạm vi. Tắt yêu cầu đóng góp chủ động, quà rèn hướng dẫn, hồi phục thụ động và R4 local. Các kết cục tùy chọn khác giữ mặc định. Không dùng số liệu từ gói này để chứng nhận các chế độ tắt.

## Ngoại hình tùy chọn

Gói riêng `.runtime_sandbox/Summit80-private-visuals.zip` có SHA-256 `ec30e398dae1e549e71fc90f6884d230d235d07e295b61bc297d08a7bcb029f8`. Giữ cục bộ vì chứa plugin, thư viện và cache máy chủ. [Bảng đối chiếu](summit80-visuals.json) ghi cả hash của gói dữ liệu đi kèm. Hai gói không ghi đè tệp của nhau.

Chạy `python -B tools/m5/stage_visuals80.py` từ gốc dự án để kiểm tra và dựng thử trong thư mục tạm. Thêm `--write` để giữ ZIP nếu chưa có. Cần gói dữ liệu Summit80 và cache packstack đã khóa. Công cụ từ chối khi đầu vào thay đổi. Không dùng ValtheraVisuals 0.1 vì thiếu TowerPack.

Trên bản sao QA mới, giải nén cả hai gói vào cùng thư mục gốc trước lần khởi động đầu tiên. Chỉ dùng trên máy thử ngoại tuyến đã cô lập với địa chỉ 127.0.0.1. Đặt tùy chọn JVM `-Dvalthera.pack.local=true` trước `-jar` để bật phục vụ gói quái nội bộ. Không đặt thêm resource pack ở cấp máy chủ. Chỉ dùng gói dữ liệu nếu muốn bỏ phần ngoại hình. Không đổi cấu hình của máy chủ đang chạy.

Mỗi tầng có 23 BBMODEL Bedrock 4.10 khớp hash trong Core. Đã lần theo từng nhánh chọn model tới texture và kiểm các mặt khối có tên texture hợp lệ. Với định dạng 46, 6.845 đường dẫn của BetterModel và 6.311 đường dẫn của Royal Regalia không giao nhau. Phép kiểm này không chứng minh Paper sẽ tạo lại cùng ZIP khi khởi động, client nhận cả hai gói hoặc model hiển thị đúng lúc quái chuyển động.

## Paper localhost

[Kết quả đã đối chiếu](summit80-paper.json) trên bản sao riêng của môi trường M4, Java 21, Paper 1.21.4 build 232. Chỉ có ba plugin, không có client, bot hay plugin kiểm thử. Dùng cả hai ZIP. Lần đầu Paper báo sẵn sàng sau 34,982 giây, lần sau 21,743 giây. Cả hai kết thúc bằng lệnh stop với mã thoát 0.

Core xác nhận tám thế giới ngoài Nexus chính. Cả tám UUID trong hai log khớp tệp nguồn. Nexus chính có trong nhật ký lưu thế giới. Sau restart, cả chín uid.dat vẫn khớp từng byte. SQLite mới có bốn mốc migration đến V4, integrity_check đạt cả hai lượt, bảng players trống.

Máy chủ xác nhận 161 model và nạp 28 skin. Kiểm tra GET qua hai cổng HTTP của chính tiến trình Paper trả đúng SHA-256 cho Royal Regalia (74.865.829 byte) và BetterModel (6.794.569 byte) ở mỗi lượt. Điều này chỉ chứng minh dữ liệu máy chủ cung cấp. Chưa đo client nhận pack, hiển thị, chiến đấu hoặc tải nhiều người.

Mỗi lượt có hai cảnh báo phân giải tên máy chuyển về localhost và lỗi lấy khóa Yggdrasil khi chặn truy cập ngoài. Chưa kiểm xác thực trực tuyến. Không có lỗi ERROR hoặc FATAL khác trong hai log.

Đối chiếu lại không mở Paper bằng `python -B tools/m5/smoke_summit80.py --run 1 --report-only` trên máy QA có Python và psutil. Bằng chứng riêng nằm trong `.runtime_sandbox/m4_summit80_smoke1`. Công cụ đã bổ sung kiểm log console và đối chiếu UUID sau hai lượt, rồi chạy lại riêng phần đọc báo cáo. Không thay plugin.

## Giới hạn của gói dữ liệu khi dùng riêng

Chỉ gồm địa hình, metadata, Core, bố cục, config.yml và điểm huấn luyện trong combat.yml. Không có SQLite, playerdata, lịch sử giao dịch, cấu hình bảo mật, giấy chấp thuận EULA, Paper, thư viện, BetterModel, ValtheraVisuals hoặc resource pack. Một phiên mới cần môi trường Paper 1.21.4 build 232 cô lập đã chuẩn bị riêng, world chính world_nexus. Kiểm tra nạp bản đồ, quái, hình ảnh và di chuyển thực tế còn chờ. Không dùng cho production.
