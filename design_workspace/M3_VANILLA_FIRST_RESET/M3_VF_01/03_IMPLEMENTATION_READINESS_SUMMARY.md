# VF-01 · Quyết định trình Owner

**BASELINE_READY_FOR_EXECUTION_REVIEW.** VERIFIED: có JAR Core khớp SHA-256 lịch sử, Java 21 và cặp bootstrap/runtime Paper 1.21.4. UNKNOWN: commit đã tạo binary chưa được ký nhận trong manifest. Owner có thể duyệt thử theo hash duy nhất ở [manifest](01_VANILLA_BASELINE_MANIFEST.md); nếu cần provenance tới commit thì dừng ở cổng này.

| Đề nghị Owner phê duyệt riêng | Giới hạn |
|---|---|
| PROPOSED · File và dependency | Tạo duy nhất sandbox mới và hai gameDir ở đích mục 02. Sao các file runtime đã ghim, cache Paper cần thiết và một plugin AshenRPG. Tạo server.properties, eula.txt sau xác nhận, cấu hình Core, DB/world tổng hợp, log/evidence theo [kế hoạch](02_SANDBOX_AND_ACCEPTANCE_PLAN.md). Không phụ thuộc pack. |
| PROPOSED · Quyền thao tác | Hai tài khoản thử hợp lệ; cấu hình hai installation Vanilla sandbox nếu cần, giữ nguyên lựa chọn mặc định. Duyệt loopback 25641 nếu rỗi, chấp thuận EULA, cấp fixture chỉ trong sandbox, đọc lại DB sau stop. |
| PROPOSED · Ngân sách | 0 build, 0 download, 1 chiến dịch chức năng 12 ca. Tối đa 2 lần khởi động Paper (lần đầu + restart) và 2 lần mở client (A/B, mỗi client một lần); relog trong cùng hai client. Không retry tự động hoặc chạy tải. |
| UNKNOWN · Cổng dừng | Chưa xác minh người dùng có hai tài khoản sẵn sàng, quyền chạy/cache đầy đủ, cổng rỗi tại thời điểm thực thi hay máy chuẩn cho tải. Các bậc 10/25/50/100 là kế hoạch sau này; bậc hai client ở đây chỉ đánh giá chức năng. |

VERIFIED — M3-RESET-00 đã được Owner duyệt. VF-01 hiện chỉ là kế hoạch. Không có kết quả runtime mới, không thay production, không tạo sandbox hoặc tài sản mỹ thuật. Owner giữ quyền duyệt hình ảnh cuối. P0-01 PARTIAL và S5 HOLD thuộc kiến trúc cũ. Dừng tại Owner Gate.

### Quyết định hiện hành — thay thế đề nghị tài khoản ở bảng trên
Phương án online hai tài khoản đã bị chặn. Đề xuất Owner duyệt riêng online-mode=false chỉ trên 127.0.0.1:25641, hai danh tính offline tổng hợp, hai gameDir và launcher tương thích có sẵn. Chấp thuận EULA là tuyên bố của Owner cho sandbox; chưa tạo eula.txt ở bước này. Không đề nghị thay đổi production. Kinh phí thực thi giữ nguyên: 0 build, 0 download, tối đa 2 lượt mở client, tối đa 2 lượt khởi động Paper gồm restart, đúng 12 ca. Trạng thái: PLAN_READY_FOR_OWNER_REVIEW, OFFLINE_RUNTIME_NOT_RUN. Các báo cáo 04–06 lưu kết quả preflight của phương án trước. Chỉ sau phê duyệt riêng mới được đổi server.properties hoặc khởi động. Dừng tại Owner Gate.
