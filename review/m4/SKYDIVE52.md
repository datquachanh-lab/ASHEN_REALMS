# Skydive · Townwalk52 · NOT_RUN

Chỉ vào khi Paper 52 đã sẵn sàng tại `127.0.0.1:25755`. Hai client thử 1.21.4 dùng cache. Bản sao Townwalk46 sau giao dịch chợ đưa A và B về quảng trường Nexus. Nếu sai nhân vật, vị trí hoặc ví, dừng. Không dùng lệnh quản trị.

1. **Tổ đội.** A gõ `/ashen party create`, `/ashen party invite Scale04B`. B gõ `/ashen party accept Scale04A`. B thoát rồi vào lại trong một phút, gõ `/ashen party list`, `/ashen party rejoin`. Kiểm hai bên 2/5, A có sao, HUD đúng tên. B thử lại lệnh một lần, đội vẫn 2/5. B dùng `/ashen party leave` rồi `/ashen party rejoin`, phải bị từ chối.
2. **Bang hội.** A gõ `/ashen guild create Dawnwatch`, đợi thành công rồi `/ashen guild invite Scale04B`. B gõ `/ashen guild accept`, đợi vào bang rồi `/ashen guild chat Chao Dawnwatch`. A phải thấy tin và `/ashen guild list` có hai tên, A là bang chủ.
3. **Trao đổi.** Đứng cách nhau dưới 8 khối. A có 150 vàng và 8 đá T3, B có 0 vàng và 2 đá. A dùng `/trade Scale04B gold 30 stone_t3 1`. Chỉ khi cùng mã và đúng chiều A đưa 30 vàng nhận 1 đá, mỗi bên xác nhận đúng một lần trong 30 giây. Nếu hết hạn hay kết quả không rõ, dừng, không gửi lại. Hai bên dùng `/trade history`. Kỳ vọng A 120 vàng và 9 đá, B 30 vàng và 1 đá.

Chụp F2 kết quả mỗi phần, ghi giờ, mã giao dịch và lỗi nếu có. Cả hai Disconnect. Codex kiểm [bản lưu](../../tools/m4/check_social52.py) sau khi Paper dừng sạch. Chỉ đánh giá tổ đội và tin nhắn từ bằng chứng client kết hợp log.
