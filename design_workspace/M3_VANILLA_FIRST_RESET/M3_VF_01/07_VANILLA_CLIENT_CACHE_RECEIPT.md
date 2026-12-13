# VF-01-CACHE-01 · OFFLINE_LOCALHOST

**CLIENT_CACHE_BLOCKED** — trạng thái launcher dùng đúng cache ở cả hai phiên: UNKNOWN.

Index nguồn: `asset_workspace/m3_ux/r5_cam_02_p2/env_01/launcher/assets/indexes/19.json`. SHA-1 chuẩn và thực tế: `E3CA20E7291F10BCA592C6C1C18D99F601926179`. Đối chiếu từng tên logic qua kích thước và SHA-1 nội dung của object, tái sử dụng kết quả chỉ khi cả digest và kích thước trùng nhau.

| Chỉ tiêu | Số lượng |
|---|---:|
| Tên asset trong index | 4041 |
| VERIFIED | 4041 |
| MISSING | 0 |
| HASH_MISMATCH | 0 |
| Object phân biệt theo hash/kích thước | 4041 |
| Bản sao object đã đọc lại, đúng size và SHA-1 | 4041 |

| Nguồn đã cung cấp object | Object phân biệt |
|---|---:|
| asset_workspace\m3_ux\r5_cam_02_p2\env_01\launcher | 4041 |

Đích dự kiến: `.runtime_sandbox/m3_vf_01/client_cache/assets`. Trạng thái staging: đã sao file độc lập, kiểm lại index và toàn bộ object tại đích. Không dùng link hay sửa cache chung.

| Tham số | Client A / Client B và trạng thái |
|---|---|
| gameDir | `clients/A` và `clients/B` dưới sandbox. Hai thư mục hiện hữu: True. |
| assetsDir / assetIndex | Cùng trỏ tới đích assets ở trên, index 19. Metadata Release khai báo biến assets_root: True. Chưa chứng minh launcher thực sự truyền đường dẫn này. |
| libraries / classpath | Dùng lại kết quả preflight 84 artifact Windows trong cache chung đúng SHA-1. Chưa stage libraries hoặc chứng minh classpath riêng mà hai phiên sẽ dùng. |
| natives | Cache nguồn có 7 DLL trong versions/1.21.4/natives. Metadata có biến natives_directory: True. Đích dự kiến clients/A/natives và clients/B/natives; chưa chứng minh tập DLL thực nạp, đường dẫn hoặc cơ chế giải nén độc lập. |

TLauncher hiện cấu hình gameDir chung theo preflight. Version JSON mô tả tham số của game; chưa có cấu hình launcher riêng được xác minh cho A/B liên kết gameDir, assetsDir, classpath và natives mà giữ nguyên cấu hình chung. Cache asset có thể đánh giá độc lập với blocker này. Chưa mở launcher, client hoặc Paper; 0 build, 0 download. online-mode=true giữ nguyên. Dừng tại Owner Gate.

## OFFLINE_LOCALHOST — Phase B / CLIENT_LAUNCH_BLOCKED
TLauncher cục bộ có original-TLauncher-2.9382.jar; phiên bản thực chạy: NOT_RUN. ArgumentParser hỗ trợ directory/settings, javaargs và margs. workingDirectory được mô tả chỉ có hiệu lực trước khi launcher được cài. MinecraftLauncher lấy tài khoản từ ProfileManager.getSelectedAccount, đi qua downloadResources, có đường gọi Downloader.startDownloadAndWait; tham số assets_root dùng globalAssetsDir. Chỉ định gameDir hoặc margs chưa chứng minh được đường chuẩn bị resource trước khi game nhận tham số. Chưa có cấu hình được xác minh vừa chọn hai profile thử độc lập, cache chung riêng của sandbox, classpath và hai bộ natives x64 cô lập, vừa tránh ghi cache/cấu hình chung và không tải. Không kết luận rằng launcher chắc chắn sẽ tải.
JAR Vanilla SHA-1 A7E5A6024BFD3CD614625AA05629ADF760020304 khớp metadata. Tái dùng receipt 4041/4041 và 84 library Windows tại nguồn. Không stage thêm file client.
