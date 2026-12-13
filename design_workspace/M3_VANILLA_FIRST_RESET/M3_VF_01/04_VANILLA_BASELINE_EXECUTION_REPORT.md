# VF-01 — Báo cáo thực thi
VANILLA_BASELINE_BLOCKED tại preflight. Chưa có xác nhận riêng về EULA và hai tài khoản Java thử. Chưa tạo eula.txt; online-mode=true.

Sandbox mới .runtime_sandbox/m3_vf_01 có server, clients/A, clients/B và evidence. Kiểm tra cây đích không thấy reparse point. Chỉ sao bootstrap, versions, libraries, cache và plugin AshenRPG từ nguồn cục bộ. SHA-256 AshenRPG nguồn/đích khớp 974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154. Hai hash Paper khớp manifest build 232; receipt trong evidence/preflight-hashes.json. Java đã cài 21.0.13.1. Không có listener tại 25641 khi kiểm tra; server.properties ghim loopback, max-players=2 và không cấp pack.

JAR Vanilla 1.21.4 khớp SHA-1 trong version JSON. Index 19 có mặt, mọi đường dẫn asset object được kiểm đều tồn tại. Tính đủ toàn bộ thư viện launcher và khả năng khởi động chưa được xác nhận. World và DB mới chưa được sinh. Chưa có fixture gameplay hoặc lượt đối soát.

Ngân sách dùng: 0 build, 0 download, 0/2 Paper, 0/2 client. Không có tiến trình thử cần đóng, log/ảnh runtime hoặc dữ liệu người chơi. Provenance commit→binary UNKNOWN.

## OFFLINE_LOCALHOST — lượt được duyệt mới nhất
OFFLINE_LOCALHOST — VANILLA_BASELINE_BLOCKED
Preflight TLauncher: minecraft.gamedir hiện trỏ tới .minecraft dùng chung. Version JSON Release 1.21.4 yêu cầu asset index 19, SHA-1 E3CA20E7291F10BCA592C6C1C18D99F601926179. assets/indexes/19.json tại cache đang chọn có SHA-1 11711B9F2B18A27B802585F88CD8536EC1E9345E. Cùng kích thước 464918 byte. Có đủ 4041 đường dẫn/kích thước object theo index đang chọn; điều này chưa xác nhận nội dung theo index chuẩn. JAR client khớp SHA-1 trong version JSON. Ba bản index có hash chuẩn tồn tại ở các cache sandbox cũ, gồm env_01/launcher/assets/indexes/19.json; chưa xác nhận toàn bộ object set cho nguồn thay thế. Dừng theo điều kiện hash không khớp, không thay cache chung hay chạy launcher có thể tự tải.
Hash AshenRPG nguồn/đích đều 974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154. Paper bootstrap 5EE4F542F628A14C644410B08C94EA42E772EF4D29FE92973636B6813D4EAFFC và runtime 9CD431F4B77D66A3BD565C01720DAE617843684A363C4D9AD2EAB590F8450819 khớp manifest. Java 21.0.13.1 đã kiểm ở preflight. Sandbox không phát hiện reparse point; plugins chỉ có AshenRPG.jar, clients/A và B riêng. Không thấy listener 25641. Cấu hình đĩa vẫn online-mode=true vì dừng trước staging Offline Mode; chưa tạo eula.txt. Owner đã xác nhận EULA trước đó. Không mở client hoặc Paper; không có bind thực, UUID quan sát, transaction, log, ảnh, DB hay đối soát persistence.
0 build, 0 download, 0/2 lượt Paper, 0/2 lượt mở client; không có tiến trình chiến dịch cần đóng.

## OFFLINE_LOCALHOST — chiến dịch sau CACHE-01 (kết quả hiện hành)
Phase A: nguồn/đích Core và hai JAR Paper khớp bốn hash đã ghi ở trên; Java 21.0.13.1 x86_64. Cây sandbox không có reparse point, không có world/DB cũ, chỉ AshenRPG.jar trong plugins. Không thấy TCP endpoint 25641 hay JVM có command line trỏ sandbox. clients/A, clients/B trống; client_cache/assets đã đạt ở CACHE-01.
Phase B: TLauncher cục bộ có original-TLauncher-2.9382.jar; phiên bản thực chạy: NOT_RUN. ArgumentParser hỗ trợ directory/settings, javaargs và margs. workingDirectory được mô tả chỉ có hiệu lực trước khi launcher được cài. MinecraftLauncher lấy tài khoản từ ProfileManager.getSelectedAccount, đi qua downloadResources, có đường gọi Downloader.startDownloadAndWait; tham số assets_root dùng globalAssetsDir. Chỉ định gameDir hoặc margs chưa chứng minh được đường chuẩn bị resource trước khi game nhận tham số. Chưa có cấu hình được xác minh vừa chọn hai profile thử độc lập, cache chung riêng của sandbox, classpath và hai bộ natives x64 cô lập, vừa tránh ghi cache/cấu hình chung và không tải. Không kết luận rằng launcher chắc chắn sẽ tải.
CLIENT_LAUNCH_BLOCKED. Phase C–E chưa thực hiện. Đường dự kiến .runtime_sandbox/m3_vf_01/{server,clients/A,clients/B,client_cache/assets}; không có đường dẫn runtime thực, UUID, listener, log hoặc ảnh gameplay. Chưa đối soát inventory/gold/profile/SQLite hoặc restart. Không tạo eula.txt, server.properties vẫn online-mode=true; production không đổi. Không có tiến trình chiến dịch cần đóng. 0 build/download, Paper 0/2, client 0/2.

VF-01B/C — OFFLINE_LOCALHOST: phương án Owner mở client thay thế gate kiểm launcher tĩnh. Trạng thái hiện hành của lượt B/C: 12 ca NOT_RUN, chờ ít nhất một client hợp lệ. Paper cộng dồn 1/3, client 0/2. Xem 09_VANILLA_GAMEPLAY_AND_PERSISTENCE_REPORT.md.

OFFLINE_LOCALHOST — Kết quả hiện hành sau Computer Use: TLauncher 2.9382 chỉ cho thấy Directory trong Settings chung; chưa xác nhận cấu hình launch A cô lập. Launcher đã đóng trước Save/Play. 01 BLOCKED, 02–12 NOT_RUN. VANILLA_BASELINE_BLOCKED. Paper 1/3, client 0/2. Chi tiết trong báo cáo 09.

OFFLINE_LOCALHOST — kết quả mới nhất: client A 1.21.4 hiện (modded), log nạp org.tlauncher.tweaker.Tweaker. 01 BLOCKED, 02–12 NOT_RUN. Paper 1/3, client 1/2. Xem báo cáo 09.
