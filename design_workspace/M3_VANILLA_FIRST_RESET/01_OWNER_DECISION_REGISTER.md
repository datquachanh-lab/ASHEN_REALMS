# M3-RESET-00 · Sổ quyết định của Owner

| Trạng thái | Quyết định có hiệu lực cho baseline kế tiếp |
|---|---|
| VERIFIED — Owner duyệt | Vanilla-first MMORPG. Người chơi dùng Minecraft Vanilla và Resource Pack. Không bắt buộc mod, modpack hay launcher riêng. Ưu tiên khả năng tiếp cận, ổn định, gameplay và khả năng phục vụ nhiều người chơi. |
| VERIFIED — Owner duyệt | Dùng hình thể player nguyên bản. BetterModel Player Disguise được rút khỏi danh sách dependency bắt buộc của kiến trúc nhân vật. Giữ bản cài production tại chỗ trong giai đoạn lập kế hoạch. |
| VERIFIED — Owner duyệt | Bảo toàn phong cách High Fantasy – Soulslike, nền M1–M2.2, dữ liệu, combat/skill, mỹ thuật và bằng chứng R5. Tách quyết định gameplay khỏi cách thể hiện nhân vật. |
| VERIFIED — Owner giới hạn | P0-01 = PARTIAL và S5 = HOLD thuộc kiến trúc cũ. Dừng instrumentation và mitigation cũ. Không thiết kế tiếp 12 model. Phạm vi hiện tại chỉ gồm sáu tài liệu. |
| PROPOSED — chờ duyệt | Thử một lát cắt Vanilla trên bản sao cô lập ở milestone sau. Owner quyết định riêng chính sách pack, phạm vi tùy biến, tiêu chí tải và quyền thử nghiệm. |

**VERIFIED** trong bộ tài liệu này có nghĩa là quyết định của Owner hoặc điều quan sát được trong hồ sơ/source chỉ rõ. **PROPOSED** là thiết kế hay cổng nghiệm thu chưa thực thi. **UNKNOWN** là phần chưa đủ bằng chứng. Các trạng thái KEEP/ADAPT/FREEZE/REPLACE/DEFER trong audit là quyết định xử lý được đề xuất cho baseline mới.

## Quyết định có hiệu lực sau M3-RESET-00

VERIFIED — Owner duyệt M3-RESET-00. Bảng sau cập nhật các mục chờ duyệt phía trên.

| ID | Quyết định của Owner |
|---|---|
| VF-01 | Paper 1.21.4, Java 21, lát cắt nhỏ với hai client Vanilla. |
| VF-02 | Resource Pack tùy chọn; gameplay và UI có fallback cơ bản. |
| VF-03 | Giữ High Fantasy – Soulslike và toàn bộ tài sản; Owner duyệt hình ảnh cuối. |
| VF-04 | Bậc tải đề xuất 2/10/25/50/100 người; chốt máy chuẩn và ngân sách tài nguyên trước thử tải. |
| VF-05 | Sandbox cô lập. Production giữ nguyên. |

VERIFIED — Chỉ duyệt chuẩn bị [hồ sơ VF-01](M3_VF_01/03_IMPLEMENTATION_READINESS_SUMMARY.md). Quyền thực thi và ngân sách runtime vẫn chờ Owner.

## Quyết định chính thức VF-01 — OFFLINE_LOCALHOST
VERIFIED — Owner chọn online-mode=false làm hướng kiến trúc Vanilla-first Paper 1.21.4/Java 21, hỗ trợ launcher tương thích kể cả TLauncher, pack tùy chọn. Giữ Core M1–M2.2 và mỹ thuật High Fantasy – Soulslike, dừng Player Disguise. Quyền thay đổi runtime lượt này chỉ áp dụng cho sandbox VF-01 sau khi Phase A/B đạt. Production giữ nguyên.
