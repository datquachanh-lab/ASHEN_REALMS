# Ashen Realms · Hoàng Gia

Mở [Preview.html](Preview.html) từ thư mục đã tải về. Chọn lớp, tộc và giới tính, bấm từng biểu tượng rồi xoay góc nhìn. Khung minh họa dùng hình V5 hiện có. Đường hạt lấy từ CastCue.frame trong JAR HP. Chuyển động được phát chậm, lặp lại để so sánh. Từ HT, chớp tại mục tiêu minh họa thời điểm Core yêu cầu hiệu ứng trong cảnh thử.

![Vanguard](draw/demo-bar0.png)
![Arcanist](draw/demo-bar1.png)
![Ranger](draw/demo-bar2.png)
![Warden](draw/demo-bar3.png)

[Hồ sơ](draw/demo-profile.png) · [Sổ kỹ năng](draw/demo-3.png) · [Lò Rèn](draw/demo-smith-craft.png)

Các ảnh minh họa bố cục sử dụng số và biểu tượng mẫu. Trong game, ô 1 giữ vật phẩm thật của Core, ô 6 theo tộc, ô 7 là tuyệt kỹ. Ô 8–9 dành cho đồ thật. Số vàng, công thức và vật phẩm Lò Rèn theo dữ liệu khi mở. Người chơi rê vào vật phẩm để xem chi phí. Hồ sơ dùng số tài nguyên làm tròn và chỉ số hiệu lực. Khi thiếu tộc, giới tính, hoặc chuỗi dài quá vùng hiển thị, hồ sơ dùng giao diện cơ bản. Chân dung đại diện tộc và giới tính, không phản ánh trang bị đang mặc.

## IJ · Hồ sơ tên dài

[Compact](AshenRoyalCompact.zip) kế thừa Guide, thêm U+E390 với advance −0,5. Dùng JAR IJ và cấu hình tùy chọn `royal-ui.compact-url` trỏ đến ZIP trong sandbox, ưu tiên trước guide-url. SHA-1 `a087d3885561d10c9deecade50824850d969a849`. Bỏ khóa này để quay về lựa chọn trước ở phiên sau. Không ghi đè Guide.

Để dựng lại, chép build_compact.py và AshenRoyalGuide.zip vào thư mục mới rồi chạy script. Dùng LayoutProbe với classpath IJ và các đối số `AshenRoyalCompact.zip out journal panel`. [Mẫu 16 ký tự](../../review/scale-04b/ij-name.png) được tạo ngoại tuyến. [Plugin tooltip riêng](panel-view/) không bắt buộc để hiển thị tên.

## ID · Sổ tay chung cho sáu thẻ

[Tải Guide](AshenRoyalGuide.zip) · [Ảnh chụp trên Paper](../../SCALE_04B_PROGRESS.md). Dựng bằng JDK 21 và Python với `python ui/royal/build_panel.py` từ Journal. SHA-1 `a793ae15ce4aa772b82e9f1f4a52a09e4eea9a33`. Chỉ tám ảnh desk4–11 khác Fit.

Trong sandbox cùng máy, phục vụ đúng tệp này rồi đặt `royal-ui.guide-url` thành `http://127.0.0.1:25871/AshenRoyalGuide.zip`. Guide ưu tiên trước Fit, Panel và Journal. Bỏ khóa guide-url để dùng lại lựa chọn trước. Không trộn SHA-1 giữa các bản. Các giới hạn của Fit vẫn áp dụng. Cấu hình mặc định không tự gửi pack.

## IA · Mô tả biểu tượng tạm

Dùng lại AshenRoyalFit.zip với AshenRPG mới. Khi bảng Fit đang che túi, PaperSkills đặt HIDE_TOOLTIP lên biểu tượng kỹ năng tạm khớp binding sau refresh. Khi đóng, chỉ gỡ cờ đã đặt nếu biểu tượng còn khớp. Không phục hồi từ bản sao vật phẩm. Không sửa tooltip vật phẩm thật hoặc bản vẽ. Không cần plugin ngoài. Khi thiếu pack, giữ giao diện dự phòng.

## HZ · Fit cho cửa sổ thấp

[Ảnh F2 và giới hạn](../../SCALE_04B_PROGRESS.md) · [AshenRoyalFit.zip](AshenRoyalFit.zip). Bản Fit lưu tại commit 5644abb cùng mã dựng tương ứng. Hash SHA-1 thử nghiệm là `b54edd98e30e07cf6b7050a2ebc4aa0194b43b73`. Trong sandbox cùng máy, đặt `royal-ui.fit-url` thành `http://127.0.0.1:25871/AshenRoyalFit.zip` khi đang phục vụ file này. Thứ tự cấu hình là fit-url, panel-url, journal-url. Xóa khóa ưu tiên để trở lại cấu hình cũ. Mỗi URL dùng hash tương ứng, không trộn file. Điều kiện về R4, shader và pack máy chủ của HY vẫn áp dụng.

Chạy LayoutProbe với classpath của plugin HZ và các dependency có sẵn, truyền `AshenRoyalFit.zip output journal panel`. Tham số cuối bật kiểm tra vùng nút, nền túi và biên cho 135 kích thước GUI. Đây là phép kiểm ảnh và tọa độ từ font. Nó không đo tooltip do client dựng sau lớp nền. **Còn lỗi** khi con trỏ đi qua vị trí cũ của kỹ năng trong túi, bảng mô tả vẫn xuất hiện.

## HY · Panel cho Java 1.21.4

[Ảnh và bằng chứng](../../SCALE_04B_PROGRESS.md) · [AshenRoyalPanel.zip](AshenRoyalPanel.zip)

Dùng plugin HY và một pack tùy chọn. Để dựng lại bản HY từ Journal, dùng script và PanelArt.java tại commit `281b669`. Kiểm SHA-1 trùng `365cbfeb9e10cae3019990fe5132b2a784a0b547` trước khi phục vụ. Thử nghiệm cùng máy dùng URL bên dưới với resource-pack trống, require-resource-pack=false và R4 local tắt.

```yaml
royal-ui:
  panel-url: "http://127.0.0.1:25871/AshenRoyalPanel.zip"
```

panel-url ưu tiên hơn journal-url. Chỉ sau SUCCESSFULLY_LOADED đúng ID mới bật bố cục Panel. Khi thiếu pack, người chơi vẫn dùng GUI cơ bản có túi đồ Vanilla. Xóa khóa panel-url và nối lại với cấu hình Journal cũ để quay về HV.

Pack thay vertex shader rendertype_text dùng chung. Hai mã màu RGB FDF1C7 và FBF2C6 trong phép chiếu GUI đánh dấu lớp hồ sơ và lò rèn. Tránh dùng lại hai màu này cho chữ khác vì có thể kích hoạt cùng biến đổi. Cần kiểm lại nếu thay phiên bản Minecraft, đổi scale hay dùng pack khác có shader riêng. Không sửa slot, không giả gói inventory. Khu vực hướng dẫn là ảnh tĩnh, giao dịch vẫn dùng ô thao tác cũ.

## HV · Journal cho Minecraft 1.21.4

[Ảnh thật và phạm vi kiểm chứng](../../SCALE_04B_PROGRESS.md) · [AshenRoyalJournal.zip](AshenRoyalJournal.zip)

Mặc định không gửi pack. Sandbox HV phục vụ ZIP qua HTTP cục bộ, để trống `resource-pack=`, đặt `require-resource-pack=false`, tắt `r4-local.enabled` và dùng cấu hình AshenRPG sau.

```yaml
royal-ui:
  journal-url: "http://127.0.0.1:25871/AshenRoyalJournal.zip"
```

Địa chỉ này chỉ dùng khi client cùng máy. Plugin nhận HTTPS hoặc HTTP tại 127.0.0.1, bỏ qua nếu server đã có pack hoặc bật R4 local. Plugin đề nghị tải ở tick tiếp theo sau join và chỉ chuyển menu sau SUCCESSFULLY_LOADED của pack đã nhận diện. Bỏ khóa journal-url để ngừng đề nghị ở phiên mới.

Journal dùng SHA-1 `af41e5277075ecf6c105fdcd4125456d880c9d30`. Script build_journal.py tạo bản riêng từ Forge, thay bốn mảnh nền. Ô sách Journal là 4, Forge vẫn là 13 (đếm từ 0). Với Journal truyền thêm đối số thứ ba `journal` cho LayoutProbe. Các mốc dưới đây mô tả những phiên bản trước.

## HT · Xem từng lần trúng

Chọn **Arcanist → Thiên thạch → Trúng · 34** để dừng ở 1,70 giây. Dùng thanh kéo để xem trước và sau mốc. Đổi sang **Không có mục tiêu** để so sánh. Với năm tên của Ranger, chọn mốc **5 đòn · 6**. Mở đầu và chớp trúng được phát riêng. Chọn tốc độ ×1 hoặc ×0,5. Khi hệ thống yêu cầu giảm chuyển động, bấm Phát tiếp để bắt đầu.

[Ảnh bản xem trước](draw/demo-ht-contact.png) · [Trình xuất](ContactSamples.java) · [Dữ liệu kiểm tra](../../review/scale-04b/ht.json)

Mỗi kỹ năng chạy riêng qua BridgeFixture cấp 1, đồng hồ 20 tick/giây trong 10 giây. Quái mô phỏng có 10.000 HP, đứng cách 2 khối và không đánh trả. Mẫu không có lượt trừ HP chưa đủ để kết luận chiêu không gây sát thương ở tình huống khác. Chọn cấp 17 hoặc 46 chỉ thay bảng giá. Dấu sao năm tia kéo dài 5 tick để dễ xem. Màu và độ dài của chớp minh họa chưa đo trong Minecraft.

## HS · Tín hiệu trúng đòn

Đòn đánh tức thời có thể chạm trước khi bắt đầu vẽ đường hạt. Đạn bay và Thiên Thạch có thể đến sau khi đường hạt đã tắt. Tín hiệu trúng đi theo từng lượt dùng chiêu, độc lập với đường hạt. Năm tên vẫn xử lý năm kết quả sát thương. Chớp chỉ dành cho người ra chiêu.

[8 ca kiểm tra](../../src/test/java/com/ashenrealms/rpg/skills/ConfirmedContactTest.java) xác nhận thời điểm yêu cầu chớp trong bộ nhớ. Hình ảnh trong game chưa kiểm chứng.

## HR · Chi phí theo cấp

Trong Hiệu ứng, chọn kỹ năng rồi đổi **Cấp mẫu** giữa 1, 17 và 46. Mỗi con số trên dòng chi phí được xuất từ JAR HR bằng JournalSamples.java, dùng cấu hình có trong JAR. Ô 1 thể hiện nhịp đánh theo AGI của nhân vật mẫu không trang bị. Bảng giá gốc vẫn ở dưới để so sánh. Mục Hồ sơ dùng mẫu hình riêng, không liên kết với cấp thử trong Hiệu ứng.

Trong plugin, sổ lấy giá tại thời điểm mở. Nếu AGI chưa sẵn sàng, sổ chỉ hiện nhịp cơ bản. Có thể mở lại sau khi thay đổi cấp hoặc trang bị. Elven Focus bắt đầu hồi khi dùng hiệu ứng hoặc khi hết hạn. Phí thi triển chưa bao gồm hoàn trả từ các hiệu ứng khi trúng đích.

[Ma trận offline](../../review/scale-04b/hr.json) · [Mã kiểm tra](../../src/test/java/com/ashenrealms/rpg/skills/JournalCastMatrixTest.java)

## HQ · Biểu tượng trong menu thử nghiệm

![Biểu tượng trong ZIP HQ](draw/demo-hq-symbols.png)

Bản HQ dùng [AshenRoyalForge.zip](AshenRoyalForge.zip) độc lập, format 46, ID `05c85fe9-2681-4694-b790-32a9ae499fde`, SHA-1 `acd534aab715db203e342fec560a8ba3028eede7`. Chỉ cần một gói tùy chọn. Bản này chứa đủ 265 tệp HP giữ nguyên nội dung, thêm 75 tệp cho 18 mẫu trang bị, 6 rune và vàng. Giữ gói HP bên dưới để đối chiếu. Không dùng ID của HQ để phát ZIP HP.

Trong JAR HQ, nút công thức, trang bị trong danh sách Lò Rèn, rune và số dư mới dùng các model này khi client báo tải thành công đúng ID. Nhiều bậc của cùng một mẫu dùng chung biểu tượng, tên và lore vẫn thể hiện bậc. Nút xác nhận giữ vật liệu gốc. Ô trang bị thật và vật phẩm được giao không dùng biểu tượng menu. Người chỉ tải HP vẫn dùng khung cũ. Tên mẫu chưa có hình riêng dùng vật liệu mặc định. Nếu client báo mất gói đang dùng, menu có thể đóng để tránh giữ tiêu đề hoặc icon thiếu tài nguyên. Mở lại để dùng giao diện còn khả dụng.

Dựng riêng gói mở rộng với `python build_forge.py` trong thư mục này từ ZIP HP nguyên bản. Với CP chứa JAR HQ và thư viện hồi quy, dùng quy trình LayoutProbe bên dưới, biên dịch cùng ForgeProbe.java rồi chạy `com.ashenrealms.rpg.gui.ForgeProbe AshenRoyal.zip AshenRoyalForge.zip smith.csv` trong thư mục tạm có đủ ba đầu vào. [Ảnh đối chiếu](draw/demo-hq-craft.png) dùng thứ tự CSV, phần trong suốt là vùng để Minecraft vẽ bên dưới, chưa thể hiện nền ô, nút xác nhận hoặc hiệu ứng chọn. [Kết quả](../../review/scale-04b/hq.json) chỉ áp dụng offline. Chưa xác minh client nhận pack, render trong game hoặc sự kiện gỡ pack thực.

## Lò rèn · Duyệt ngoại tuyến

![Mười tám công thức](draw/demo-smith-craft.png)

Chọn thẻ, sau đó chọn món, đá hoặc rune. Đổi mức hao mòn trên thanh trượt Sửa chữa. Bảng minh họa 18 mẫu T1, sáu bước nâng, phí sửa, sáu rune và ghép đá. Thẻ chỉ số dùng số gốc của mẫu. Trong game, so sánh đổi bậc cần tải trang bị có hiệu lực và các hiệu chỉnh của nhân vật. Không mô phỏng giao dịch, số dư, RNG hay Pity cá nhân. Giá và tỉ lệ là cấu hình HP đang thử. 25 hình mới trong smith.png dùng ImageGen. Lượt HP chỉ dùng trong HTML. HQ đã tích hợp riêng cho menu thử nghiệm.

**Chênh lệch dữ liệu P07.** Cả BlacksmithGui.renderCraftTab và DualMaterialCraftingEngine đều đọc công thức. Các mẫu sau có cặp gợi ý khác. Số trong bảng là hậu tố của mat_floor_, không phải số tầng.

| Mẫu | items.yml | recipes.yml được dùng |
|---|---|---|
| Ashen Staff | 01 + 05 | 01 + 02 |
| Ashen Longbow | 01 + 04 | 01 + 02 |
| Ashen Tower Mace | 01 + 06 | 01 + 02 |
| Sentinel Chestplate | 02 + 04 | 01 + 02 |
| Sentinel Leggings | 03 + 05 | 01 + 02 |
| Sentinel Boots | 01 + 03 | 01 + 02 |

Từ thư mục gốc chạy `node ui/royal/check_preview.cjs` để kiểm tra logic bằng DOM mô phỏng. Dùng `python ui/royal/verify_smith.py <JAR-HP> [JAR-client-1.21.4]` với PyYAML để kiểm dữ liệu và các model dự phòng. Hai lệnh đọc tệp cục bộ. Chưa kiểm bằng client.

## Đối chiếu bố cục từ gói HP

Bản HTML chứa sẵn hình và dữ liệu. Mở tệp trực tiếp rồi chọn Hồ sơ, Sổ kỹ năng, Lò rèn hoặc Hiệu ứng. Lò rèn có sáu thẻ tra cứu. HTML minh họa thao tác, phần HQ bên dưới ghi phạm vi tích hợp. Hình bên dưới ghép từ chuỗi tiêu đề do chính JAR HP tạo với dữ liệu tổng hợp.

![Bảy cặp chân dung V5](draw/demo-layout-portraits.png)

[Human nam, Vanguard](draw/demo-layout-profile0.png) · [Human nữ, chưa chọn lớp](draw/demo-layout-profile9.png)

LayoutProbe.java chạy độc lập với JDK 21. Đưa JAR HP và các thư viện trên classpath hồi quy vào biến CP, thêm thư mục hiện hành trước CP lúc chạy. Từ thư mục ui/royal trong PowerShell, dùng thư mục tạm mới cho lớp và ảnh.

```powershell
$out = Join-Path $env:TEMP ([guid]::NewGuid().ToString())
New-Item -ItemType Directory -Path $out
javac -proc:none -d $out -cp $env:CP LayoutProbe.java
java "-Djava.awt.headless=true" -cp "$out;$env:CP" com.ashenrealms.rpg.gui.LayoutProbe AshenRoyal.zip $out
```

Đã kiểm tra 2.144 mã glyph và khoảng dịch, 5 mặt nạ ô thao tác, 70 hồ sơ (7 tộc × 2 giới tính × 5 trạng thái lớp), 14 lần chuyển về GUI cơ bản khi tên dài 16 ký tự. Ảnh ghép theo lớp trùng từng pixel với ảnh dựng trực tiếp trong phép thử Java2D. Chỉ số dùng chung là dữ liệu minh họa. Node kiểm logic chọn 224 trạng thái trang và 392 lựa chọn kỹ năng với DOM mô phỏng. Chưa kiểm z-order, GUI scale hoặc shader trên Minecraft.

## Gói tùy chọn cho Java 1.21.4

Chạy python build.py với JDK 21, Tahoma và Times New Roman trên Windows từ checkout có đủ 14 ảnh V5. ForgeArt.java dựng sprite, glyph và các khung từ panel.png và atlas.png. Hai nguồn mỹ thuật này được tạo mới với ImageGen. Preview.html chứa mẫu quỹ đạo đã trích riêng từ JAR HP. Sau khi đổi kỹ năng cần lấy mẫu lại.

- AshenRoyal.zip · format 46 · SHA-1 580a7a65ea36d66fed96af22c94152f0db40a7f9
- ID dùng cho bản này `6573a410-1d05-4b86-872f-42cdb7e29082`. Khi kiểm sandbox, server cần gửi đúng ID và pack tùy chọn. Chỉ bật tiêu đề font sau SUCCESSFULLY_LOADED của phiên đó. Cài ZIP phía client riêng lẻ không bật được tiêu đề. Chưa cấu hình phát pack.
- Gói đổi khung hotbar chung và chọn biểu tượng cho 27 model theo chuỗi custom_model_data riêng. Cần kiểm xung đột nếu có pack khác thay cùng sprite hoặc model. Không đổi PDC, đồng hồ hồi chiêu, giao dịch hoặc identity.
- Chờ kiểm trong client về căn nhãn, lớp vẽ trên item, dấu tiếng Việt, màn hình thấp, GUI scale, tương phản hồi chiêu, từ chối pack, ngắt kết nối và chi phí hạt. Chỉ caster thấy hiệu ứng bổ sung. Mỗi lần phát có tối đa 12 hoặc 30 hạt bụi trong 2 hoặc 8 tick. Mỗi lượt dùng chiêu có tối đa một chớp 5 hạt tại mục tiêu đầu tiên thực sự mất HP. Người dùng phải thấy mục tiêu trong tầm 32 khối, có đường nhìn và mục tiêu không tàng hình. Nếu bỏ qua chớp này, các đợt sau không phát bù.

RELEASE HOLD.
