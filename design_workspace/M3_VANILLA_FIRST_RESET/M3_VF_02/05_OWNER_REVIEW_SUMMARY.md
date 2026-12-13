# M3-VF-02A · Hồ sơ trình Project Owner

## Quyết định và ranh giới

**VERIFIED — quyết định Owner mới:** M3-VF-01 = **CLOSED WITH EXCEPTIONS**; Server Smoke `PASS`; TLauncher một client `PARTIAL — OWNER ACCEPTED`; kiểm thử lịch sử hai client `OWNER ACCEPTED` như bối cảnh, không biến ca VF-01 chưa chạy thành PASS; Strict Vanilla `BLOCKED — DEFERRED`; tutorial sword persistence `UNKNOWN`. Gameplay, Core equipment persistence và multiplayer còn thiếu bằng chứng chuyển sang QA tích hợp sau. Không mở TL02 hoặc audit launcher. P0-01 `PARTIAL — LEGACY`, S5 `HOLD — LEGACY`, production `LOCKED`.

**VERIFIED — hồ sơ thiết kế hiện tại:** năm tài liệu VF-02A chỉ chọn Human Male, giáp Human Vanguard T1, kiếm Human Vanguard T1, khiên Vanilla làm đối chứng đề xuất và bảng hồ sơ. Owner M3-VF-02A.1 khóa `ASHEN_ART_MASTER_001` (`%USERPROFILE%\Downloads\ASHEN_ART_MASTER_001.webp`, đã mở trực tiếp, chưa sao chép vào workspace) là chuẩn mỹ thuật cao nhất cho thiết kế mới; ảnh khung tím `VREF-UI-MAIN` và hồ sơ UX-D02 giữ nguyên làm tham chiếu lịch sử. Master là concept, không phải GUI Minecraft hay bằng chứng gameplay/Vanilla; chữ, số, trang bị minh họa không áp đặt dữ liệu Core. R4 có model/texture item và worn texture ở pack format 46 nhưng chỉ là technical candidate, final art approval chưa chốt. Không có asset khiên ASHEN cầm tay được chứng minh trong tập nguồn liên quan. Thẩm định độc lập GPT-6.2 Cao của hồ sơ VF-02A trước đây không thay thế review ảnh master mới; custom worn per-item và optional-pack fallback vẫn `HOLD`.

## Đường triển khai đề xuất

**PROPOSED:** giữ gameplay server-authoritative trên Paper 1.21.4/Java 21. Mapping gameplay ID sang visual ID có version **chưa được Owner duyệt**; item icon/hand dùng định nghĩa item model của 1.21.4 với nhánh Vanilla fallback khi không có pack. Giáp mặc giữ player biped nguyên bản và dùng worn texture 2D nếu có cách bảo đảm người từ chối pack vẫn thấy armor; không tự chọn override toàn bộ vật liệu Vanilla. Khiên Vanilla chỉ là đối chứng đề xuất; blocking trong VF-02A chưa được kiểm thử và art khiên ASHEN chờ nguồn/duyệt. Hồ sơ nhân vật chỉ dùng dữ liệu Core thật trong GUI/text, đối chiếu giấy cổ, khung nâu chạm khắc, viền vàng cổ, mực `#49352D`, icon/chữ Việt và bố cục `ASHEN_ART_MASTER_001`; giữ HP đỏ/MP xanh/STA lục/Poise tím. Giáp Human Vanguard giữ xanh hoàng gia–vàng–bạc, không đổi nâu theo UI. Không tự vẽ lại layout hoặc giảm thành mảng màu thô. Không dùng BetterModel Player Disguise, Fabric, client mod, packet rewrite, equipment hiding hoặc inventory sync thủ công.

## Cổng quyết định Owner

| ID | Owner cần quyết định | Vì sao chưa tự chốt |
|---|---|---|
| VF02A-01 | Xác nhận hình Human Vanguard T1 trong R4 là candidate art cho slice và có được gán cho gameplay `armor_ashen_*`/`wpn_vanguard_longsword` hay không; cho biết bản visual nào là chuẩn cuối. | Core ID/source `model-key` khác visual ID R4; concept gốc được khóa nhưng R4 final acceptance còn pending. |
| VF02A-02 | Chọn nguồn khiên ASHEN hoặc chấp thuận khiên Vanilla như hình tạm thời của slice. | Chỉ thấy icon **kỹ năng** mang tên shield; chưa thấy model/UV/texture khiên cầm tay đã duyệt. |
| VF02A-03 | Quyết định giáp mặc: (A) giữ worn Vanilla cho tới khi có giải pháp per-item + optional pack được chứng minh, hoặc (B) cho phép một override theo material Vanilla trong sandbox với danh sách mọi item bị ảnh hưởng và tiêu chí collision; phương án khác cần review riêng. | `equippable.asset_id` tùy chỉnh trên cùng stack không có bảo đảm hiển thị ở client từ chối pack; override material chung không phân biệt item Core. Không được phát hành nhánh làm người xem thấy giáp vô hình. |
| VF02A-04 — **OPEN_DECISION duy nhất về giới hạn GUI** | Nếu inventory GUI/font glyph không tái hiện được master, Owner cần duyệt **một** phương án chuyển thể bố cục `ASHEN_ART_MASTER_001` cùng mức fidelity/GUI scale bắt buộc, trước mọi thay đổi. | Chưa có bằng chứng GUI Vanilla giữ được portrait trái, thông tin trên, dải hướng dẫn, bốn thanh và hai bảng chỉ số dưới; không được tự đơn giản hóa. |
| VF02A-05 | Duyệt riêng phạm vi implementation và ngân sách QA sau khi 01–04 rõ: artifact pack, adapter visual, sandbox, hai client Vanilla thật, trạng thái pack accepted/declined/failed và ký duyệt ảnh cuối. | Phiên này chỉ có quyền thiết kế; chưa có static build/pack validation, art sign-off hay runtime VF-02A. |

**UNKNOWN:** Core binary đang chạy có set item model/asset ID chính xác thế nào cho mọi item, cơ chế fallback armor trên client 1.21.4 khi asset thiếu, collision với pack khác, hiệu quả font tiếng Việt và GUI scale, hình ở người xem thứ hai, và fidelity của R4 khi mặc thật. Các mục này thuộc cổng sau; không suy từ preview Blender hay QA cũ.

## Kết luận

**RESOURCE_PACK_DESIGN_READY_FOR_OWNER_REVIEW** — hồ sơ đã đồng bộ chuẩn ảnh mới để Owner xem các quyết định còn mở. **ART_MASTER = OWNER_APPROVED — LOCKED; IMPLEMENTATION = HOLD; STATIC_VALIDATION = NOT_RUN; R4 FINAL ART APPROVAL = PENDING_OWNER; RUNTIME = NOT_AUTHORIZED; P0-01 = PARTIAL — LEGACY; S5 = HOLD — LEGACY.** Không tạo pack, sửa source/asset, build, tải, mở Paper/client, thay production, sửa vendor, commit/push hoặc mở T1–T7/12 model khác. Dừng tại Owner Gate.
