# VF-01B/C — Gameplay và persistence

## VF-01B/C · OFFLINE_LOCALHOST · Chờ Owner mở client

Owner duyệt tổng 3 lượt Paper, 2 lượt client. Hash Core và hai JAR Paper khớp manifest; chỉ có AshenRPG.jar. World vf01_world còn level.dat. SQLite mở read-only: schema v3, 0 hồ sơ. Cấu hình bind 127.0.0.1:25641, offline, max 2 người, query/RCON tắt, không pack. Kiểm tra hiện tại: 0 listener tại 25641 và 0 tiến trình Java có entry Vanilla client. Chưa khởi động Paper B/C. Chỉ bắt đầu sau khi xác nhận ít nhất một client hợp lệ ở menu.

Ngân sách cộng dồn hiện tại: Paper 1/3 (smoke), client 0/2, build/download 0. Launcher thực dùng, UUID, inventory và đối soát persistence B/C chưa có. Bằng chứng trước phiên: 08_VANILLA_SERVER_SMOKE_REPORT.md và .runtime_sandbox/m3_vf_01/evidence/OFFLINE_LOCALHOST-server-smoke-console.txt. Không có log gameplay. Giữ flags smoke -Xms512M -Xmx2G, HTTP/HTTPS proxy loopback port 9, Paper.DisableClassPrioritization=true và --nogui khi chạy. Không dùng lệnh version.

01–12: NOT_RUN trong B/C. Chưa có kết luận runtime gameplay.

## OFFLINE_LOCALHOST — kết quả Computer Use
**VANILLA_BASELINE_BLOCKED** tại chuẩn bị client A. Đã mở giao diện TLauncher 2.9382 và xem Settings → Minecraft settings. Màn hình chính đang chọn Latest release 26.4. Directory và Program arguments xuất hiện trong bảng cài đặt có nút Save, không thấy phạm vi riêng cho một lần mở hoặc profile A. Không chứng minh được gameDir A, assetsDir cache đã kiểm và đường dẫn natives riêng với các điều khiển này mà không lưu cấu hình chung. Không nhập tài khoản, không đổi phiên bản, không bấm Save hoặc Enter the game. Đã đóng cửa sổ launcher. Không phân tích ngược hoặc thử launcher khác.

| Ca | Kết quả lượt tự động |
|---|---|
| 01 Login | BLOCKED — chưa có client Vanilla hợp lệ |
| 02 Character/Profile | NOT_RUN |
| 03 Race/Class | NOT_RUN |
| 04 Stat/Resource | NOT_RUN |
| 05 Combat/Skill | NOT_RUN |
| 06 Inventory/Equipment | NOT_RUN |
| 07 Item/Crafting/Blacksmith | NOT_RUN |
| 08 GUI/Tooltip | NOT_RUN |
| 09 Death/Respawn | NOT_RUN |
| 10 Disconnect/Reconnect | NOT_RUN |
| 11 Two-player interaction | NOT_RUN |
| 12 Restart/Persistence | NOT_RUN |

Không có log/ảnh gameplay hay UUID. Inventory, gold, crafting và persistence chưa có dữ liệu đối soát. Smoke trước đó đã stop sạch (08); lượt B/C không mở Paper/client, không có tiến trình thử cần stop. Cộng dồn Paper 1/3, client game 0/2, build 0; không yêu cầu tải artifact. Chưa đo traffic nền của launcher. Production không thay đổi. Dừng tại Owner Gate.

## OFFLINE_LOCALHOST — kết quả cuối sau kiểm tra trực tiếp Minecraft
VANILLA_BASELINE_BLOCKED. Client A mở một lần từ TLauncher 2.9382, gameDir sandbox clients/A; menu hiện Minecraft 1.21.4 (modded). Log clients/A/logs/latest.log dòng 1–3 xác nhận org.tlauncher.tweaker.Tweaker được nạp. Đây là bằng chứng client chưa đáp ứng điều kiện Vanilla không mod của chiến dịch. Không kết nối server hoặc chấm PASS từ menu. 01 BLOCKED; 02–12 NOT_RUN. Không có UUID, inventory, profile, gold hoặc dữ liệu persistence mới để đối soát.

Lỗi chụp cửa sổ trước đó đã khắc phục bằng hành động Raise trên đúng cửa sổ. Client A thoát bằng Quit Game, launcher đã khôi phục Directory %APPDATA%\.minecraft và tên ban đầu AshenTester1, rồi đóng. Trước lượt này, giao diện launcher đang chọn Release 1.21.4, vốn đã xuất hiện sau tương tác người dùng trong lượt trước; không tự khôi phục lựa chọn version của người dùng. Paper không được mở trong lượt B/C. Cộng dồn Paper 1/3, client 1/2, build 0. Điều kiện để tiếp tục là một client Vanilla 1.21.4 thực sự không nạp tweaker trong ngân sách còn lại; chưa có phương thức đó được xác minh. Production không thay đổi.
