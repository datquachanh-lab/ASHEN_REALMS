# M3-RESET-00 — Hồ sơ trình Owner

**REBASELINE_READY_FOR_OWNER_REVIEW**

VERIFIED — Owner đã chọn client Vanilla và Resource Pack, giữ gameplay server-authoritative, hình thể player gốc và phong cách High Fantasy – Soulslike. Audit thấy các miền gameplay trong Core; hồ sơ R5 tập trung vào rig, disguise và đường hiển thị cho owner. P0-01 = PARTIAL — LEGACY ARCHITECTURE. S5 = HOLD — LEGACY ARCHITECTURE.

PROPOSED — Giữ toàn bộ nền M1–M2.2 và phần item/crafting hiện có. Đưa model, UI và hiệu ứng sau lớp ánh xạ hình ảnh có version. Đóng băng đường thử player disguise; giữ BetterModel ở production đến quyết định vận hành riêng. Chưa chọn công nghệ mới cho NPC/quái/boss.

| Quyết định còn cần Owner | Đề xuất trình duyệt |
|---|---|
| Phạm vi lát cắt | PROPOSED: dùng mốc Paper/Minecraft 1.21.4 đã có hồ sơ; một bộ trang bị đại diện, một menu và một encounter. Duyệt sandbox riêng trước implementation. |
| Khi pack bị từ chối hoặc tải lỗi | PROPOSED: tiếp tục chơi với vật phẩm và nhãn Vanilla, hiển thị hướng dẫn nhận lại pack. |
| Mức tùy biến và art sign-off | PROPOSED: ưu tiên màu, silhouette trang bị và huy hiệu. Chốt danh sách đặc điểm race/tier bắt buộc phải nhận diện và người duyệt ảnh hai góc nhìn. |
| Ngân sách và nghiệm thu | UNKNOWN: số người đồng thời, máy chuẩn, ngân sách tick/mạng, kích cỡ pack và thời gian join chấp nhận được. Owner chốt trước kiểm thử tải. |
| Vận hành | PROPOSED: duyệt riêng mọi thử nghiệm runtime, phạm vi chuyển rollout và rollback. Chưa có phê duyệt gỡ plugin hay sửa production. |

PROPOSED — Đọc [audit tác động](02_CURRENT_ARCHITECTURE_IMPACT_AUDIT.md) để duyệt dependency, [sổ tài sản](03_ASSET_PRESERVATION_REGISTER.md) để duyệt phạm vi bảo toàn, [kiến trúc](04_VANILLA_FIRST_ARCHITECTURE.md) và [roadmap](05_REVISED_PROJECT_ROADMAP.md) để duyệt cổng đầu tiên. [Sổ quyết định](01_OWNER_DECISION_REGISTER.md) lưu các ràng buộc đã chốt.

VERIFIED — Phạm vi bàn giao là tài liệu. UNKNOWN — Tương thích production, chất lượng art trên client Vanilla và tải thực tế chưa được kiểm chứng cho kiến trúc mới. Dừng tại Owner Gate.
