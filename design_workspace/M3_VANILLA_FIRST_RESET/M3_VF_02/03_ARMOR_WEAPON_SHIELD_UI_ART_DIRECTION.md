# M3-VF-02A · Chuyển thể mỹ thuật trong giới hạn Vanilla

**Chuẩn:** `VERIFIED` = concept/asset/hồ sơ đã quan sát; `PROPOSED` = phương án cần Owner duyệt; `UNKNOWN` = chưa kiểm chứng. Nguồn Owner của Human Vanguard là `asset_workspace/m3_ux/staging/VREF-ARM-3D/Bảng thiết kế giáp Vanguard Human.png`. Master GUI mới đã khóa là `ASHEN_ART_MASTER_001` tại `%USERPROFILE%\Downloads\ASHEN_ART_MASTER_001.webp` (đã mở trực tiếp, chưa sao chép vào workspace); `staging/VREF-UI-MAIN/Hồ Sơ Chiến Binh Voxel Huyền Bí-1.png` khung tím chỉ còn là tham chiếu lịch sử. Giữ nguyên mọi ảnh/asset gốc; không tạo concept mới.

## Human Male và bốn slot T1

**VERIFIED:** concept T1 đọc được bằng thép sáng, vải navy/lam, viền vàng đồng, lớp da nâu, mũ mở mặt và silhouette Vanguard. Preview biped R4 `asset_workspace/m3_ux/r4/renders/worn_armor/human_vanguard_t1_vanilla_worn_preview.png` cho thấy một cách diễn giải 2D trên dáng player; đó là ảnh render, chưa chứng minh kết quả live. `r5/bbmodel/armor/human_male_vanguard_t1.bbmodel` giữ geometry/UV/animation BetterModel làm tham chiếu hình dáng, không dùng làm player model của Vanilla.

| Slot | Inventory / dropped / cầm tay | Khi mặc trên player Vanilla | Giới hạn cần duyệt |
|---|---|---|---|
| Helmet | **VERIFIED:** R4 có JSON item model khối và icon/UV. **PROPOSED:** giữ mặt mở và trán/vành lam-vàng ở icon/cầm. | **PROPOSED:** dùng worn texture 2D tương ứng; thử khả năng head-slot 3D riêng nhưng chưa tuyên bố đạt. | **UNKNOWN:** mũ 3D có clip tóc/skin Classic hoặc Slim, hay che tầm nhìn first-person. |
| Chestplate | **VERIFIED:** R4 có model item/UV, màu thép-navy-vàng. | **PROPOSED:** texture `humanoid` 64×32 trên torso/arms của player mặc định. | Vai nổi, huy hiệu khối và cape từ model gốc không được giữ như geometry 3D. |
| Leggings | **VERIFIED:** R4 có model item/UV riêng. | **PROPOSED:** texture `humanoid_leggings` 64×32 cho chân. | Váy/tà áo 3D, mép lớp và bóng đổ chỉ có thể gợi bằng pixel, không mở rộng silhouette vật lý. |
| Boots | **VERIFIED:** R4 có model item/UV riêng. | **PROPOSED:** texture `humanoid` 64×32 phần chân/giày. | Không có mũi giày/giáp ống chân 3D tùy chỉnh khi mặc. |

**PROPOSED:** giữ Human Vanguard xanh hoàng gia–vàng–bạc, thép sáng và vật liệu phân lớp theo master và concept T1, pixel rõ ở khoảng cách gameplay; không nhuộm giáp/kiếm nâu theo màu khung UI, không giản lược thành mảng màu thô. Không sao chép nguyên pose/race rig sang player. Skin người chơi và hình thể Classic/Slim vẫn do client Vanilla quản lý. Race Human chỉ được thể hiện bằng hồ sơ, tên, biểu tượng/trang bị đã duyệt; bản `Human-Male.webp` là race reference chứ không phải skin ép buộc. Bảo toàn asset gốc cho khi sau này có công nghệ hiển thị khác, nhưng không đưa BetterModel Player Disguise, Fabric, animated bone armor, camera hay skill rig vào lát cắt.

## Kiếm và khiên

**VERIFIED:** nguồn `staging/VREF-WPN-3D/human_vanguard.png` và R4 `human_vanguard_t1` mô tả một kiếm thép với chuôi lam, viền vàng, silhouette broadsword. `M3_UX_60` đã kiểm preview R3; R4 có icon, UV và ảnh góc `first-person` trong `r4/renders/weapons/human_vanguard_t1/`. **PROPOSED:** dùng model item R4 cho inventory, tay chính/tay phụ, vật phẩm rơi; giữ điểm nhìn thông thoáng, hướng cầm/hitbox và tỉ lệ giống concept. Mọi transform cụ thể phải thử ở 1.21.4, hai tay và hai góc nhìn trước khi Owner duyệt cuối.

**VERIFIED:** chưa có model/texture khiên ASHEN cầm tay được xác minh trong tập asset liên quan; các tên `shield_bash`, `sacred_shield`, `arcane_shield` là icon kỹ năng. **PROPOSED:** dùng khiên Vanilla làm đối chứng/fallback trong lát cắt. Không áp icon kỹ năng lên khiên hay dựng hoa văn mới từ ảnh concept. **UNKNOWN:** hình khiên ASHEN, huy hiệu, mặt trước/sau và version Owner duyệt. Muốn có skin ASHEN cần Owner cung cấp nguồn hoặc duyệt bản chuyển thể riêng; gameplay `minecraft:shield` và blocking không chờ skin.

**Ma trận nhìn về sau (PROPOSED):** inventory icon; item trong main hand/offhand; first-person thường và khi block; third-person trước/sau; viewer thứ hai có/không có pack; item rơi; đổi hotbar, đổi tay, nhặt/thả; clipping với helmet/chestplate. Ghi đồng thời server stack ID/count/durability và ảnh đúng frame. Sai hướng cầm là lỗi render, không sửa attack speed, damage hoặc blocking để bù.

## Bảng hồ sơ nhân vật

**VERIFIED — khóa Owner M3-VF-02A.1:** `ASHEN_ART_MASTER_001` là concept High Fantasy Voxel chi tiết cao: nền giấy cổ, khung nâu chạm khắc, viền vàng cổ, mực nâu `#49352D`, icon rõ và chữ Việt dễ đọc. Bố cục bắt buộc để đối chiếu: portrait bên trái; thông tin ở trên; dải hướng dẫn; bốn thanh HP đỏ/MP xanh/STA lục/Poise tím; hai bảng chỉ số bên dưới. Vật liệu phân lớp; giáp và kiếm Human Vanguard xanh hoàng gia–vàng–bạc, không nhuộm nâu theo UI. `VREF-UI-MAIN` khung tím và hồ sơ UX-D02 giữ làm lịch sử. Ảnh master là concept, không phải GUI runtime, asset Vanilla hay bằng chứng Core có mọi trường minh họa; tên `Test1`, các con số, trang bị và icon trong ảnh không tự thành yêu cầu gameplay.

**PROPOSED — ánh xạ nội dung:**

| Mảng concept | Nguồn dữ liệu khả dụng | Cách hiển thị có thể đánh giá sau duyệt |
|---|---|---|
| Name, race, class, level, XP, floor, gold | Core profile/SQLite và `/ashen profile` text đã thấy trong TL01 | Tên/title/lore trong inventory GUI hoặc text fallback; `class` chưa chọn phải ghi đúng `Chưa chọn`. |
| HP, MP, STA, Poise | Core resource foundation; TL01 hiển thị giá trị dạng text | Text số là bắt buộc; thanh/icon chỉ là trang trí đồng bộ từ cùng snapshot, không thay giá trị chuẩn. |
| STR, INT, VIT, AGI, DEX, WIS, DEF, CRIT, RES | Những trường có trong profile TL01; mỗi trường phải so với hợp đồng Core ở giai đoạn implementation | Dùng đúng tên/đơn vị Core; không thêm ASPD, Crit Damage hoặc stat mock. |
| Equipment | Core EquipmentManager/slot state khi có item thực; TL01 chỉ chứng minh khiên Vanilla ở offhand | Slot tương tác bằng inventory GUI thật; ảnh full-panel không phải inventory click target tự động. |
| Portrait Human Male | Master `ASHEN_ART_MASTER_001`; ảnh VREF-UI-MAIN và R4 portrait tĩnh là nguồn lịch sử/candidate | Giữ vị trí portrait trái theo master; chỉ dùng asset nếu có quyền và chuyển thể pixel hợp lệ, không giả lập model player sống trong GUI bằng rig client. Trang bị trên portrait là minh họa, không phải trạng thái inventory. |

**UNKNOWN:** inventory GUI + font glyph có thể hiện đủ bố cục, chất liệu, icon và chữ Việt của master ở GUI scale 2/3/4 và các kích thước cửa sổ hay không. Không cắt hay thay layout trước khi Owner xem overlay vùng, thứ tự đọc bằng bàn phím, icon/tooltip và đối chiếu master. Nếu không đạt, trình Owner đúng một phương án chuyển thể theo `OPEN_DECISION` VF02A-04; bản hiện tại không tự phê duyệt thay đổi bố cục hay hạ độ chi tiết.
