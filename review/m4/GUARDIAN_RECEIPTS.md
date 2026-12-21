# M4 · Xem lại phần thưởng Guardian

## Trạng thái hiện hành · m4_trialseal

Chỉ `ValtheraLoot.guardian(Victory)` ghi thưởng mới cho Guardian. Tại Valthera, `settle(Kill)` và biến thể truyền bộ sinh số ngẫu nhiên chỉ đọc biên nhận cá nhân đã giao và khớp toàn bộ dữ kiện. Thiếu biên nhận, sai đời hoặc khác dữ kiện đều dừng. Các tầng 2–7 tiếp tục từ chối đường gọi này. Hai hàm `settleHunt` từ chối Guardian cả khi đã có biên nhận. Người chơi tra cứu bằng `/ashen quest boss`.

JAR `27EA3000ACE44BEB020C3C34ABE7FDF6AE1E923E6D240514DEF3119E0A469F6A` chỉ đổi lớp ValtheraLoot so với m4_triallock. [ValtheraLootTest](../../src/test/java/com/ashenrealms/rpg/world/valthera/ValtheraLootTest.java) dùng trang nhiệm vụ tổng hợp trong SQLite tạm để chuẩn bị chìa khóa. Các ca trả thưởng đi qua GuardianTrial. ValtheraJournalTest vẫn kiểm chuỗi nhiệm vụ thật qua dịch vụ, dùng riêng một biên nhận V1 tổng hợp để kiểm lịch sử. Đạt 290/290 tập trung và 1.890/1.890 hồi quy, không bỏ qua ca nào.

[Bằng chứng Paper](trialseal-paper.json) · [Probe](probe/TriallockProbe.java) · [Kiểm tra dữ liệu](../../tools/m4/audit_triallock.py) với `--trialseal`. Hai log tại `.runtime_sandbox/m4_trialseal/play`. Trước trận, gọi API cũ tại tầng 1 sinh đúng một lỗi có chủ đích `SQLException: Missing kill`. Sau restart, đọc lại đúng biên nhận `0efe9eda-2915-3d58-9b86-fec5889f22d8` với 22 vàng và 0 XP ở cấp 50. Không ghi thêm. Hai phiên từ chối 28/28 yêu cầu săn thường trên bảy tầng, ghi đúng 14 khoản thưởng hợp lệ và giữ nguyên nội dung 16 bảng sau restart. Hai lượt có cảnh báo Yggdrasil ngoại tuyến. Đây là kiểm tra dịch vụ trên Paper với đội mô phỏng, chưa có người chơi thật. RELEASE HOLD.

## Valthera · Thoát trước khi ghi thưởng

Hai ca trong [ValtheraJournalTest](../../src/test/java/com/ashenrealms/rpg/database/ValtheraJournalTest.java) giữ hàng đợi SQLite ngay trước khi ghi thưởng. Cả hai kết thúc phiên sau khi chốt người thắng. `guardianRejoinQueuedBeforeCommit` xếp yêu cầu đăng nhập mới trước khi cho ghi tiếp. `guardianLogoutBeforeCommitThenColdReturn` đợi xóa cache và mở lại dịch vụ trên cùng tệp SQLite trước khi vào.

Cả hai hồ sơ còn thiếu 1 XP để lên cấp 9. Sau đăng nhập, cấp, XP còn lại, vàng và ví vật liệu khớp biên nhận. Gửi lại cùng chiến thắng không cấp thêm. Biên nhận trước đó vẫn còn. Quyền sang Sylvaris chỉ mở sau khi gặp người giữ cổng. Đối chiếu lại sau khi mở lại SQLite thấy đúng ấn và không nhận thưởng nhiệm vụ lần hai.

Kết quả ngoại tuyến ở `.runtime_sandbox/m4_bossrejoin` đạt 276/276 tập trung và 1.888/1.888 hồi quy. 740 lớp Core và SHA-256 JAR trùng bản m4_clearance. Hai lượt chuẩn bị trước đó lưu tại m4_bossreturn và m4_guardianreturn. Lượt đầu dùng sai cấp thành viên, lượt sau thiếu biên nhận có sẵn trong kết quả kỳ vọng. Chưa đo mất kết nối từ Minecraft hay sự cố giữa lúc SQLite ghi.

## Lịch sử m4_triallock · Chặn yêu cầu săn thường mang mã Guardian

Trong PaperValthera, Guardian có trận đang quản lý đi qua GuardianArena.end. Nếu không tìm thấy trận, nhánh săn thường gọi ValtheraLoot.settleHunt. Trước đây khi danh sách đồng đội trống, Valthera có thể xử lý mã Guardian như một lần săn thường. Chưa có bằng chứng người chơi đã kích hoạt được tình huống này trên máy chủ. Bản m4_triallock kiểm tra mã ở cả hai đường săn. API settle khi đó vẫn ghi được một lần hạ ngoài thử thách tại tầng 1. Bản m4_trialseal ở trên đã chặn đường ghi này.

[Probe](probe/TriallockProbe.java) · [Đối chiếu](../../tools/m4/audit_triallock.py) · [Kết quả](triallock-paper.json)

Ở mỗi tầng, gửi yêu cầu săn đơn và săn đôi cho cùng mã trận trước chiến thắng rồi lặp lại sau restart. Cả 28 yêu cầu đều bị từ chối. Bảy trận qua dịch vụ Guardian có 2/5 thành viên hợp lệ mỗi trận. Đối chiếu 35 vị trí đội mỗi lượt với ledger cho thấy đúng 14 biên nhận riêng, vàng và vật liệu khớp. Hồ sơ cấp 50 có XP thưởng bằng 0. Không có thay đổi trong 16 bảng giữa hai lần tắt. Hai lần Paper 1.21.4-232 lưu world và dừng sạch. Mỗi lượt có cảnh báo lấy khóa Yggdrasil khi ngoại tuyến. Thành viên và kết quả giao chiến được dựng trong công cụ QA. Chưa kiểm sự kiện đánh thật từ client.

Thư mục `.runtime_sandbox/m4_triallock` lưu hai log Paper trong play và kết quả 282/282 tập trung, 1.889/1.889 hồi quy. Lần đầu tại m4_trialonly dừng khi biên dịch do phương thức test thiếu khai báo ngoại lệ. SQLite V4 giữ nguyên. RELEASE HOLD.

## Tra cứu trong game

Khi kết thúc trận, người đủ điều kiện thấy thông báo đang xác minh. Sau khi dịch vụ hoàn tất, GuardianArena chuyển kết quả về luồng Paper, kiểm phiên, đời sống và đời nhân vật trước khi gửi số XP, vàng, vật liệu của chính người đó. Kết quả đã ghi từ trước không được thông báo như lần cấp mới. Nếu có lỗi, thông báo chưa xác minh kèm mã trận để đối chiếu. Không tự cấp lại.

Tại tầng đang đứng, dùng `/ashen quest` để xem **thưởng lần thắng Guardian đầu**. Đây là số đã ghi khi chiến thắng, có thể khác dự báo theo cấp hiện tại. Ấn và phần thưởng nhiệm vụ nhận tại NPC là giao dịch riêng. Trận tái đấu không thay biên nhận đầu. Không cung cấp lịch sử mọi trận.

Nguồn dữ liệu là trang Guardian theo UUID, generation và tầng trong ValtheraJournal. Trang này tham chiếu giao dịch vật liệu gốc. ValtheraLoot kiểm tra chủ, đời, mã hành động, yêu cầu, trạng thái đã giao, checksum và dữ liệu lần hạ. Không quay lại xác suất, không viết thêm trang hay sửa SQLite V4.

## Xem lại trận Guardian khi mất thông báo

Khi nhân vật đã sẵn sàng và ngoài giao tranh, dùng `/ashen quest boss` để xem tối đa ba trận trong 64 dòng giao dịch đã giao gần nhất của tài khoản, chỉ hiện thưởng của đời nhân vật hiện tại. Dùng `/ashen quest boss <mã trận>` để tra chính xác kể cả khi biên nhận đã ra khỏi cửa sổ này. Mã trận là UUID của cuộc chạm trán, dùng chung cho cả đội. Mỗi người chỉ đọc được phần của mình. Lệnh không cần tên người chơi và không nhận UUID nhân vật làm tham số chủ sở hữu.

Lệnh chỉ đọc sổ giao dịch. Khi chưa thấy kết quả, kiểm tra lại sau khi hoàn tất xử lý hoặc báo mã trận cho quản trị viên. Không lấy việc thiếu thông báo làm căn cứ cấp lại. `/ashen quest` vẫn giữ bằng chứng lần thắng đầu phục vụ tiến độ.

[Đối chiếu Paper](bossbook-paper.json) · [Phép đo](probe/BossbookProbe.java) · [Kiểm tra SQLite](../../tools/m4/audit_bossbook.py)

JAR `7CE97EDDC33E537AD09808E0E6405E16869B3BEB7ADC105684B4CA7834F7EDB1`. 246/246 ca tập trung, 1.874/1.874 hồi quy. Kiểm tra giới hạn ba trận, loại quái thường, sai đời, cửa sổ 64 giao dịch, truy vấn theo mã cũ sau khi mở lại và số dư không đổi.

Hai lượt Paper 1.21.4-232 dùng SQLite V4 cô lập. Lượt đầu dựng một nhóm năm thành viên cho mỗi Guardian. Đòn cuối đưa người đánh vừa chạm 1% HP và xác nhận đóng góp hỗ trợ. Ba thành viên khác đủ điểm nhưng lần lượt đổi lượt sống, đổi phiên hoặc vắng mặt khi chốt. Chỉ người đánh và người hỗ trợ nhận thưởng. Gửi lại kết quả mỗi người đủ điều kiện trả đúng mã cũ, không thêm thưởng. Tổng 14 dòng mới, kiểm hash nội dung, chủ, đời, mã trận, vàng và nguyên liệu. Hồ sơ cấp 50, XP thực nhận 0. Lượt hai chỉ đọc, đối chiếu 35 vị trí bằng cả hai cách tra. Cả 16 bảng giống sau lần dừng đầu. Hai lượt thoát mã 0, có lỗi khóa Yggdrasil khi ngoại tuyến.

Thành viên, sát thương và thời điểm rời trận được mô phỏng qua dịch vụ Guardian trên Paper. Chưa thử ngắt mạng thật, nhập lệnh, hiển thị chat trên client hay dừng đột ngột. Không suy ra an toàn khi crash. RELEASE HOLD.

## Phạm vi kiểm chứng

JAR `62EF0BBE9B643DD812894AE9B25416026EECE787330BBADAC839FBDC8005D5B5`. 483/483 tập trung, 1.810/1.810 hồi quy. ValtheraJournalTest kiểm hai trận thắng, gửi lại kết quả, restart, xem hai lần, số vàng không đổi và sai generation. GuardianNoticeTest kiểm nhãn mới, nhãn lịch sử và danh sách rỗng.

[Phép đo](probe/ReceiptsProbe.java) · [Đối chiếu SQLite](../../tools/m4/audit_receipts.py) · [Bằng chứng](receipts-paper.json)

Lượt đầu dừng sau ba dòng do công cụ tìm chuỗi “Đã nhận” trong cả hướng dẫn nhận ấn tầng 4. Giữ log tại `.runtime_sandbox/m4_receipts/play/paper.log`. Công cụ sửa kiểm nguyên dòng lịch sử và cấm nhãn “Guardian · Đã nhận” khi xem lại. Cùng JAR, bản sao mới tại `.runtime_sandbox/m4_receipts/receipts`.

Kết quả 49/49 trước và 49/49 sau restart. Bảy hồ sơ tổng hợp, bảy tầng, kiểm mã giao dịch, XP, vàng và từng vật liệu với ledger gốc. 16 bảng khớp bản đầu vào sau cả ba lần tắt. Hai lượt hoàn chỉnh gọi journal.inspect và questLines trên Paper. Không có đăng nhập, không kiểm giao diện chat, đường gửi thông báo trực tiếp khi đang chiến đấu, hoặc ngắt kết nối đúng thời điểm trả kết quả. Sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.
