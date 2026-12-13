# VF-01 — Ma trận nghiệm thu

Server và cả hai client chưa khởi động. Mọi ca đều chưa có log, ảnh, đối soát inventory hoặc persistence.

| Ca | Expected | Actual | Status |
|---|---|---|---|
| 01 Login Vanilla | A và B vào bằng Release nguyên bản, không có pack; thấy đúng world, không báo thiếu mod/channel. | Tiền điều kiện: hai client có phương thức mở hợp lệ. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | BLOCKED |
| 02 Character | Vào lần đầu, theo onboarding; mở /ashen profile, so hai UUID và hồ sơ riêng. Chọn lại đúng hồ sơ qua relog. UNKNOWN: chưa có bằng chứng hỗ trợ nhiều character slot/UUID; không chấm PASS cho màn hình chọn nhiều slot. | Tiền điều kiện: hai UUID đã join. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 03 Race/class | Mở /ashen race và /ashen class theo điều kiện unlock thật; ghi lựa chọn hợp lệ, profile phản ánh đúng, chọn trái điều kiện bị từ chối. | Tiền điều kiện: hai profile đã khởi tạo. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 04 Stat/resource | Ghi HP/MP/STA/POISE và stat trước/sau hành động hợp lệ; so mức tiêu hao, hồi và giới hạn với config. | Tiền điều kiện: profile và stat đã nạp. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 05 Combat/skill | A đánh mob ở managed world, dùng basic và một skill đã mở qua hotbar; kiểm sát thương, phí, cooldown và từ chối cast sớm. B quan sát. | Tiền điều kiện: managed world, mob và skill đã mở. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 06 Inventory/equipment | Đeo/tháo, đổi kiếm/khiên, chuyển tay, chọn ô trống, vứt/nhặt; so slot/số lượng hai góc nhìn và dữ liệu server, không manual sync. | Tiền điều kiện: kiếm/khiên trong inventory thử. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 07 Item/crafting/blacksmith | /ashen blacksmith: thử thiếu nguyên liệu rồi đủ cho một công thức T1. Đối soát gold/vật liệu, đúng một output thành công, không trừ ở lần bị từ chối. | Tiền điều kiện: vật liệu và gold theo công thức. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 08 GUI/tooltip | Dùng GUI race/class/profile/blacksmith theo luồng đã mở; tên, giá, tooltip và nút vẫn hiểu được với font/texture gốc. Ghi ảnh và chỉ rõ giao diện nào là text thay vì menu. | Tiền điều kiện: profile và GUI đã mở khóa. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 09 Death/respawn | Ghi HP, vật phẩm, trải nghiệm trước death; respawn và đối chiếu chính sách death thực sự bật trong world. Không giả định giữ nguyên inventory nếu quy tắc cho rơi đồ. | Tiền điều kiện: world và policy death đã nạp. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 10 Disconnect/reconnect | A thoát/vào lại khi B ở lại; cùng UUID/profile/equipment, tài nguyên hợp lệ theo quy tắc hồi, không tạo nhân vật thứ hai hoặc cấp lại item. | Tiền điều kiện: A/B đang online. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 11 Hai người tương tác | A thả một item có số lượng biết trước, B nhặt; đối chiếu hai túi và entity rơi, tổng lượng bảo toàn. Hai profile vẫn độc lập. | Tiền điều kiện: hai inventory độc lập. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |
| 12 Shutdown/restart | Làm bước 4; so character, race/class, progression, trang bị và giao dịch của cả hai với snapshot sau khi lưu. Không lỗi khóa DB, rollback giao dịch ngoài dự kiến hoặc mất dữ liệu. | Tiền điều kiện: đã lưu dữ liệu và stop sạch. OFFLINE_LOCALHOST: CACHE-01 đã giải quyết index; Phase B chưa chứng minh cấu hình launcher cô lập. | NOT_RUN |

OFFLINE_LOCALHOST — Server/client chưa mở. 1 BLOCKED, 11 NOT_RUN; không có log hoặc ảnh runtime.


VF-01B/C — OFFLINE_LOCALHOST: phương án Owner mở client thay thế gate kiểm launcher tĩnh. Trạng thái hiện hành của lượt B/C: 12 ca NOT_RUN, chờ ít nhất một client hợp lệ. Paper cộng dồn 1/3, client 0/2. Xem 09_VANILLA_GAMEPLAY_AND_PERSISTENCE_REPORT.md.

OFFLINE_LOCALHOST — Kết quả hiện hành sau Computer Use: TLauncher 2.9382 chỉ cho thấy Directory trong Settings chung; chưa xác nhận cấu hình launch A cô lập. Launcher đã đóng trước Save/Play. 01 BLOCKED, 02–12 NOT_RUN. VANILLA_BASELINE_BLOCKED. Paper 1/3, client 0/2. Chi tiết trong báo cáo 09.

OFFLINE_LOCALHOST — cập nhật hiện hành: 01 BLOCKED vì client A 1.21.4 nạp TLauncher Tweaker và menu ghi (modded); 02–12 NOT_RUN. Không có kết nối, UUID hay bằng chứng gameplay. Paper 1/3, client 1/2.
