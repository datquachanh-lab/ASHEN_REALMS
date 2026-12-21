---
name: ashen-floor-builder
description: Design, build or audit an Ashen Realms Minecraft tower floor from its M4 world brief, including public map research, terrain, original landmarks, farming progression, schematic and Anvil QA. Use for floor maps, not standalone armor, mobs or combat balancing.
---

# Dựng một tầng Ashen Realms

Làm việc tại gốc worktree chứa review/m4/grade-book.json. Đọc [quy trình và minh chứng](references/field-guide.md) trước khi chọn công cụ hoặc mở sandbox.

1. Chốt số tầng, tên world, phiên bản Minecraft và mục tiêu thiết kế, dựng hay kiểm. Đối chiếu bản địa hình V4 do Owner cấp, review/m4/README.md, grade-book và cấu hình Core hiện hành. Ghi mâu thuẫn trước khi đặt khối. Tách world từng tầng, chuyển bằng cổng, chỉ dùng đúng roster và model tầng đó.
2. Lập bảng nguồn, trích nguyên tắc bố cục và ghi thay đổi cụ thể. Chọn một hình khối chủ đạo, vật liệu, đường chân trời, dấu hiệu dẫn đường và một hoạt động kinh tế hợp với địa hình tầng này. Không bê cảng hoặc cây từ Valthera sang tầng khác theo mặc định.
3. Khi dựng map theo yêu cầu nhóm 10 agent của Owner, chia vai theo hướng dẫn. Giao ranh giới file và vùng tọa độ riêng. Nếu giới hạn đồng thời thấp, chạy theo đợt. Giữ hai lượt phản biện độc lập sau khi ghép.
4. Khoá điểm đến và vùng trống theo dữ liệu. Dựng mặt cắt đại diện gồm một dịch vụ, một nhánh đường, một bãi có mốc nhìn thấy từ lối vào. Kiểm từ tầm mắt trước khi mở rộng. Giữ tiến trình từ gần thành tới bãi sâu. Mỗi mini boss có sân riêng theo cơ chế, Guardian có đường tập kết, vào và rút.
5. Tạo bản mới trong thư mục riêng. Dựng địa hình, đường và cầu trước, đặt kiến trúc rồi mới rải cây, đá, ánh sáng. Rà đường xuyên vùng, đáy sông, chân công trình, đường nối giữa mảnh. Dùng mẫu Valthera để hiểu quy trình, thay phần phụ thuộc tầng trước khi chạy.
6. Kiểm dữ liệu khối, chuyển đổi và đường đi offline. Chỉ dùng Paper hoặc client khi có quyền cho phạm vi tương ứng. Sau lưu phải đọc lại region thật. Phân biệt render, kiểm tĩnh, Paper với người xem mô phỏng, người chơi thật và thử tải.
7. Bàn giao bản đồ tổng, góc nhìn ngày đêm, tọa độ, ZIP kèm hash, số liệu theo bãi, hạn chế và đường dẫn bằng chứng. Không tự duyệt mỹ thuật hoặc gỡ RELEASE HOLD.
