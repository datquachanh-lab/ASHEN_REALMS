# M3.5 · Regalia · Bản thử ngoại hình localhost

**Offline đạt. F5 đạt cho Human nam Vanguard trên một client có pack. Chưa kiểm người xem thứ hai. RELEASE HOLD.**

## Xem trước

[Mở xưởng thử giáp](../../../ui/royal/Regalia.html) hoặc mở tệp Regalia.html trong ZIP sau khi giải nén. [Xem ảnh Human Vanguard](preview.png). Xưởng chạy offline bằng trình duyệt. Có thể đổi tộc, giới tính, dáng tay, class và bậc, bật hoặc tắt từng món. Mặt trước và mặt sau lấy trực tiếp từ dữ liệu UV. Chưa mô phỏng khối nghiêng và chuyển động.

Kiểm bằng Chrome headless với `python -B ui/royal/verify_regalia_preview.py` trên HTML đã tạo. Kiểm 196 bộ giáp, 112 biến thể khi tắt giáp và 5 trạng thái bật từng món so với tắt hết bằng cách lấy dấu vân tay điểm ảnh. Không xác nhận kết quả F5 bằng phép đo này.

## Cách bật trong bản sao thử nghiệm

Chỉ dành cho Paper 1.21.4, Java 21 trên máy thử offline đã cô lập, bind 127.0.0.1, không có server resource pack khác. Không cài trên production. Khi Paper đang tắt, dùng hai tệp của gói thử trong bản sao riêng. Không ghi đè tệp gốc.

- `plugins/AshenRPG.jar`
- `plugins/AshenRPG/AshenRoyalRegalia.zip` · SHA-1 `b471da89c0ad4f8841c0372cfb0cf191c6b3fdcf`

Trong sandbox đủ điều kiện, việc đặt ZIP đúng hash ở đường dẫn này kích hoạt thử nghiệm ngay cả khi khóa cũ `r4-local.enabled` đang tắt. Tắt cả hai bằng `r4-local.regalia: false` và `r4-local.enabled: false`. Cổng phục vụ pack cục bộ lấy từ `r4-local.port`, mặc định 25644. Nếu thiếu pack hoặc cổng bận, kiểm log R4. Không đổi firewall.

## Phạm vi ngoại hình

- Hai pack tùy chọn gồm giao diện và lớp giáp Regalia, cùng gói skin R4 do server sinh cho nhóm đang online. Cần chấp nhận cả hai và bật lớp áo ngoài của skin để thấy phù hiệu class. Skin phụ thuộc tộc và giới tính đã lưu. Class đổi họa tiết ngực. Không đổi UUID hoặc dùng disguise. R4 dùng ô skin mặc định, hai ngoại hình khác nhau cùng ô sẽ trở về mặc định. Chưa giải quyết collision hay kiểm tải.
- Mặc giáp Sentinel thật đúng vị trí rồi xác nhận Core lần đầu với `/ashen equip helmet`, `/ashen equip chestplate`, `/ashen equip leggings`, `/ashen equip boots`. Không tự đăng ký trang bị mới hay cấp bonus khi chỉ xem mẫu. Khi trạng thái đã xác minh, mỗi slot dùng tier riêng. Khi một người chưa nạp Regalia, lớp mặc chung về sắt để tránh mất hình giáp ở người xem. Không áp dụng cho giáp sắt thường.
- Giao diện Foundry giữ nguyên. 196 bộ UV biped gồm 7 tộc × 4 class × 7 tier, hai lớp humanoid và humanoid_leggings. Ảnh regalia_uv.png là mặt UV phẳng Human T1/T4/T7 theo thứ tự Vanguard, Ranger, Arcanist, Warden. Không có hình học vai nổi, cánh hay áo choàng 3D. Nhẫn và dây chuyền vẫn là vật phẩm trong túi.
- Thuộc tính EQUIPPABLE.assetId nằm trên stack thật. Có xử lý gỡ lớp khi về kho, thoát, tắt plugin bình thường và khi vào lại với lớp cũ. Chỉ chạm ô có dấu nhận diện Sentinel. Bỏ qua đối soát do thay đổi riêng lớp hình, so sánh trên bản sao của hai stack. Đã kiểm tháo và mặc lại trong túi đồ trên Paper. Chưa đảm bảo làm sạch stack đã rơi, nằm trong rương hoặc sau crash. Rollback bằng cách bỏ bản sao thử, bảo toàn sandbox gốc.

## Kiểm tra

`offline.json` lấy từ XML của lượt tập trung và hồi quy. `python -B ui/royal/verify_regalia.py` kiểm pack, đối chiếu mẫu với bốn ô giáp, 7 tier phân biệt cho từng nhóm và toàn bộ nội dung Foundry gốc. Đã kiểm 112 tổ hợp skin có class qua Java. Một lần biên dịch trung gian lỗi tên getter Paper, đã sửa thành getNewItemStack trước khi chạy lại trong thư mục sạch.

## Paper và client 1.21.4 · 17/12/2026

[Nhật ký đối chiếu và SHA-256](runtime.json). offline.json giữ trạng thái trước phiên Paper. Dùng bản sao m35_lion_view từ m3_kp_upgrade. Client đầu hết heap 1 GiB, phiên độc lập với 2304 MiB đã nạp cả hai pack. Ảnh F2 nguyên bản chụp trong mưa ban đêm.

| Scale04A | Trước | Sau | Kiểm trong túi |
|---|---|---|---|
| Tháo hết | [Skin](skin-front.png) | [Sư tử dọc](skin-back.png) | [4 ô trống](inventory-off.png) |
| Mặc lại | [Giáp](equipped-front.png) | [Khiên sư tử](equipped-back.png) | [Lúc vào](inventory.png) |

Paper ghi nhận asset_id Sentinel trên mũ T2 và thân, chân, giày T1. Lúc tháo cả bốn, không còn mã giáp Sentinel. Sau mặc lại, cả bốn mã trở lại đúng ô. Họa tiết vương miện và áo trên skin nền vẫn còn khi không có giáp. Sau thoát và shutdown mã 0, bảy bảng trong runtime.json khớp toàn bộ hàng với nguồn. Chín instance khớp vị trí, số lượng, chủ, đời, độ bền và revision giữa SQLite và playerdata theo các trường tương ứng.

Chưa kiểm trực tiếp chọn mới tộc, giới tính, class, nâng tier, bonus, reconnect, từ chối pack, người xem thứ hai hoặc thả và nhặt. Không mở M4.

## Kiểm riêng JAR khi lựa chọn thay đổi

[RegaliaSelectionCheck.java](RegaliaSelectionCheck.java) chạy độc lập với JDK 21, JAR có SHA-256 trong offline.json và dependency JAR từ java.class.path của Surefire. Lượt đầu thiếu org.bukkit.Material trước khi vào ma trận. Sau khi nạp dependency đã có, kết quả là `PASS base=252 class=1008 conflict_and_restore=1008`.

- 18 ô UUID × 7 tộc × 2 giới tính. Chưa chọn giới tính thì không xuất skin. Khi có giới tính, PNG đúng nguồn theo dáng tay.
- Thêm 4 class cho mỗi trường hợp. Gói đổi SHA-1 theo class, ảnh đúng đường dẫn và khác bản nền. Khi xung đột, chỉ bỏ ô tranh chấp. Khi hai người cùng mẫu có thể dùng chung ô. Khi hai người thử phụ rời đi, gói trở lại đúng SHA-1 cũ.
- Kiểm IdentitySnapshot.appearance, R4Roster.resolve và R4Pack.publish thật. Công cụ mô phỏng đoạn chuyển View sang Look. GuiManager và CharacterIdentityService được đối chiếu bằng mã nguồn. Chưa đo thao tác chọn qua GUI, lịch gửi gói hay việc client thứ hai tải lại. Đây là kiểm tra offline, không chứng minh tải đồng thời.
