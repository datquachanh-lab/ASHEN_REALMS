# Summit128 · Ví Lò Rèn và bãi tuyết

Tích hợp thay đổi từ playtest Tầng 1 vào nhánh có [bảng săn](HUNT126.md) và [bản vá NMinimap](FRAME127.md). Phạm vi là Core và bộ thử riêng. Chưa thay Core, Visuals v6, pack phát tay hoặc dữ liệu trên máy playtest.

## Cách dùng

- Mở `/ashen blacksmith`, vào **Nâng**, chưa chọn trang bị và rê lên nút nâng. Bảng liệt kê đá T1–T7, sau đó là số nguyên liệu theo mã tầng đang có. Ví rỗng và lỗi đọc ví có thông báo riêng. `/ashen hunt wallet` vẫn dùng được.
- Chọn trang bị để xem giá cụ thể. Dữ liệu tổng quan chỉ dùng để hiển thị. Lần đọc gắn với đời nhân vật, phiên, cửa sổ và lựa chọn. Đổi tab hoặc chọn món sẽ loại kết quả cũ. Việc chi tiền vẫn do giao dịch kiểm tra.
- Tab **Nâng** và **Sửa** gợi ý từng lệnh xác nhận nếu giáp Ashen đang mặc khác mã instance đã đăng ký. Không tự trang bị. Chọn món hỏng ô rune trong tab Sửa sẽ thấy hướng dẫn đến tab **Rune**.
- Khi xét chỗ đứng của quái, cả khâu chọn cột và kiểm tra diện tích đều cho phép tuyết phủ một hoặc hai lớp ở chân. Khoảng phía trên phải trống, nền magma vẫn bị loại.

## Bằng chứng

[482 kiểm thử tập trung và 2.184 hồi quy](forge128-offline.json) đều đạt. Đã so khớp 775 đầu vào. [Bộ đo](../../tools/m6/Forge128Probe.java) dựng ba trạng thái ví bằng dữ liệu mẫu, đọc lại lore sau tuần tự hóa ItemStack trên Paper. Kiểm vị trí trong bản sao Valthera với không khí, tuyết 1–8 lớp, tuyết trên đầu và magma, khôi phục khối ngay sau phép đo.

[Biên bản Paper](forge128-paper.json) · Không có tài khoản thật. Chưa kiểm ví qua thao tác người chơi, giáp trên người, spawn tự nhiên ở bãi tuyết, hình bản đồ và F1-05 trên client. Không dùng kết quả này thay nghiệm thu các ca đó. RELEASE HOLD.
