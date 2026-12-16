# AshenPanelView · Thử nghiệm riêng cho Paper 1.21.4 build 232

Phạm vi là Hồ sơ và Lò Rèn khi AshenGuiHolder xác nhận bảng đang che lưới với pack Panel. Không nhúng plugin vào Core. Chỉ dùng bản sao localhost với AshenRPG IF, IJ, IP, IS, IU hoặc IW với bản plugin tương ứng và không có plugin bên thứ ba thay synchronizer. Không áp dụng cho production.

## Kiểm tra offline

Với JDK 21 và Python 3, chạy từ gốc repo, truyền thư mục Paper đã dừng và một đường dẫn đầu ra mới ngoài server.

```
python -B ui/royal/panel-view/check.py PATH_TO_SERVER NEW_OUTPUT_PATH
```

Công cụ xác minh hash của Paper đã vá và AshenRPG IF. Nó dùng thư viện cục bộ, khởi tạo registry Minecraft trong JVM riêng và chạy PanelCheck với assertions. Không mở server hoặc chỉnh thư mục plugin. JAR đầu ra dùng namespace Mojang. Hash của các lần đóng gói có thể khác do thời gian ghi ZIP.

## Cơ chế và giới hạn

- Sau sự kiện mở một tick, xác minh lại người chơi, holder, pack, kích thước và 36 vị trí gắn với túi. Chỉ thay synchronizer của menu đó. Không thay bộ đồng bộ mặc định của người chơi. Bỏ qua bố cục khác.
- Trong lần gửi đầy đủ và khi ô đổi, chỉ gắn HIDE_TOOLTIP trên bản sao hiển thị của vật phẩm phía dưới. Giữ con trỏ, công thức phía trên, tay phụ, dữ liệu và vật phẩm đã ẩn từ trước. Không đổi số lượng, mã vật phẩm, PDC hoặc ghi túi.
- Khi đóng, trả lại synchronizer mặc định và gửi lại trạng thái hiện tại của menu cá nhân ở tick kế nếu đúng phiên và chưa mở bảng khác. Không phục hồi từ ảnh lưu. Khi gỡ dùng shutdown sạch, loại plugin khỏi bản thử rồi khởi động lại.
- Kiểm tra offline dùng ItemStack Minecraft thật và đầu nhận ghi nhớ. Không xác minh sự kiện Bukkit, ánh xạ CraftContainer, đồng bộ ngay tick đầu, độ trễ mạng hay client hiển thị.

## Còn phải thử

Trên bản sao mới, so sánh trước và sau khi mở từng bảng, chuyển bảng nhanh, khi giao vật phẩm, khi đóng bằng Esc, đổi pack, thoát và đăng nhập lại. Rê chuột lên cả ô mũ và công thức. Tooltip thật phải biến mất trên phần che và trở lại trong E, tooltip công thức luôn còn. Kiểm PDC, số lượng, số dư và ledger. Kiểm giao diện dự phòng không pack. Dừng khi xuất hiện vật phẩm ảo hoặc dữ liệu khác dự kiến.
