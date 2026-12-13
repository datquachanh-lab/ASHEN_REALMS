# Roadmap sau quyết định Vanilla-first

PROPOSED — Thứ tự dưới đây là các cổng bàn giao. Mỗi bước phụ thuộc cổng ngay trước; chỉ M3-RESET-00 được phép làm tài liệu. Chưa ấn định ngày phát hành.

| Mốc | Đầu vào → đầu ra | Điều kiện qua cổng |
|---|---|---|
| RESET-00 · Rebaseline | Quyết định Owner, hồ sơ M1–M3 và R5 → bộ sáu tài liệu | Owner chấp nhận phân loại, ranh giới và các câu hỏi tại mục 06. |
| Baseline sandbox | Core và dữ liệu kiểm thử riêng → login bằng client Vanilla, profile/stat/resource, combat/skill, item/blacksmith | Không cần Fabric, launcher riêng hay player disguise; kiểm lưu/đọc lại nhân vật, thoát/vào lại. Production giữ nguyên. |
| Lát cắt pack | Một vũ khí, khiên, bộ giáp đại diện và menu → pack/bảng mapping có version | Đối chiếu first/third-person và viewer thứ hai; thử nhận/từ chối/lỗi pack, tiêu hao, vứt đồ và slot trống. Trả về mapping/pack trước không ảnh hưởng inventory. |
| Gameplay và mỹ thuật | Lát cắt đã duyệt → một encounter có NPC, quái, boss/telegraph, skill và loot | Kiểm hitbox, đọc tín hiệu khi tắt bớt hiệu ứng, nhận diện class/tier, GUI scale và ảnh đối chiếu phong cách. Chỉ mở rộng catalog sau art sign-off. |
| Quy mô và phát hành thử | Kịch bản encounter đạt → hồ sơ tải, multiplayer, reconnect và rollback | So với baseline cùng máy và workload; Owner chốt số người, ngân sách tick/mạng, tỷ lệ tải pack thành công. Chỉ cân nhắc rollout khi có QA, backup và duyệt vận hành riêng. |

PROPOSED — Khi gặp regression, dừng tại cổng gây lỗi và quay về bộ mapping/pack đã duyệt trong sandbox. Lỗi persistence hoặc inventory giữ nguyên trạng thái chặn phát hành. Các mốc dựng thêm rig player, camera companion và 12 model cũ không nằm trên đường tới nghiệm thu Vanilla-first.

UNKNOWN — Chi phí chuyển từng tier, khả năng đạt tải mục tiêu và lịch hoàn thành phụ thuộc kết quả lát cắt; chưa có căn cứ cam kết thời gian hoặc engine.

## Account Authentication & Identity Foundation — trước phát hành công cộng
VERIFIED — Owner yêu cầu thêm hạng mục vào roadmap. PROPOSED — trước public rollout, Owner duyệt mô hình xác thực, liên kết tài khoản với character, chống mạo danh, recovery và quy tắc migration có rollback; nghiệm thu hai danh tính độc lập và trường hợp chiếm tên. QA offline localhost không nghiệm thu hạng mục này. Chưa triển khai.
