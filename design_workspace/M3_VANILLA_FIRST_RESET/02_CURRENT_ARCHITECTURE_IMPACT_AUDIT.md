# Audit ảnh hưởng theo thành phần

| Thành phần | Căn cứ hiện trạng | Xử lý cho baseline mới |
|---|---|---|
| AshenRPG Core, database, character, race/class | VERIFIED: src/main/resources/plugin.yml trỏ tới AshenRPG, khai báo API 1.21.4. Trong pom.xml và src/main không tìm thấy chuỗi BetterModel/toxicity. Có các package database, character, race, classes. | PROPOSED · KEEP. Giữ khóa dữ liệu, định danh nhân vật và lưu/đọc hồ sơ. UNKNOWN: kết nối động trong cấu hình production. |
| Stat/resource | VERIFIED: docs/MILESTONE_2_2_HANDOVER_NOTES.md mô tả stat modifiers, HP/MP/STA/POISE, sessionEpoch và cơ chế lưu hồi phục. | PROPOSED · KEEP. Presentation chỉ đọc trạng thái hiện hành. Không migration DB vì đổi ngoại hình. |
| Combat, skill | VERIFIED: src/main/java/com/ashenrealms/rpg có combat và skills; hồ sơ WP04/WP05 trong M2_2_GAME_DESIGN_COUNCIL ghi nhận các bước triển khai. | PROPOSED · KEEP phép tính và quyền quyết định server; ADAPT đầu ra hình ảnh của skill. |
| Item, blacksmith, GUI, HUD | VERIFIED: có items, crafting, gui, hud. Hồ sơ M3_FINAL_REGRESSION_REPORT ghi nhận 691/691 cho baseline đã kiểm khi đó. | PROPOSED · KEEP công thức/định danh; ADAPT icon, tooltip, menu, phản hồi thiếu pack. Kết quả cũ không nghiệm thu baseline mới. |
| Player disguise và attachment theo bone | VERIFIED: R5_1_DYNAMIC_ARMOR_ATTACHMENT_REPORT và hồ sơ R5-CAM mô tả nhánh render theo tracker/disguise. | PROPOSED · REPLACE yêu cầu hình thể player tùy biến bằng player gốc và equipment qua pack. FREEZE rig/attachment như hiện vật lịch sử. |
| Fabric companion, bridge/harness, self-view và camera R5 | VERIFIED: asset_workspace/m3_ux có r5_cam_02_prototype, r5_cam_02_p1 và r5_cam_02_p2; RUN02 ghi nhận sai lệch owner trong môi trường thử cũ. | PROPOSED · FREEZE toàn bộ đường thử này; tách ra khỏi điều kiện đăng nhập và QA chấp nhận player mới. |
| Pack thử nghiệm R3/R4 và R5 | VERIFIED: prototype_pack_r3, prototype_pack_r4 và báo cáo M3_UX_83 phân biệt item/giáp Vanilla với phụ kiện gắn rig. | PROPOSED · ADAPT từng tài sản qua bản dẫn xuất. UNKNOWN: tương thích của từng asset với pack đích. |
| Mob/NPC/boss nâng cao, backend hiển thị | UNKNOWN: audit này không có bằng chứng nghiệm thu backend cho baseline mới. | PROPOSED · DEFER lựa chọn engine. KEEP yêu cầu gameplay riêng cho mỗi loại thực thể. |
| Production và chuỗi plugin đang chạy | UNKNOWN: kiểm tra repository không xác định đầy đủ plugin đang nạp, hook ngoài repo hay người dùng phụ thuộc. | PROPOSED · UNKNOWN đến khi Owner duyệt inventory triển khai; không dùng audit tĩnh để gỡ plugin. |

VERIFIED — M1 có docs/MILESTONE_1_FINAL_AUDIT.md; M2.1 có hồ sơ formal closure. Ghi chú bàn giao M2.2 là tài liệu sớm hơn các báo cáo WP04/WP05/WP06. Phạm vi lần này là bảo toàn các mốc đó; không cấp lại trạng thái hoàn tất cho từng milestone.
