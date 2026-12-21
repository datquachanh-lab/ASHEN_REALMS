# M4 · Quyền trở lại tầng đã lưu

Khi nhân vật cũ bị reset offline, vị trí Minecraft có thể vẫn nằm trong tầng cao. Với tính năng cổng Dawnwatch bật, PlayerConnectionListener và PaperCombat kiểm tra quyền trước khi cho chơi tiếp. TowerPortal.entryFor xác định chiều vào tầng. PaperSkills.savedAccess dùng cùng điều kiện mở đường với cổng. Trường hợp bị từ chối, chỉ dùng điểm đáp Nexus đã xác minh. Nếu không kiểm tra được dữ liệu hoặc không thể trở về an toàn, ngắt phiên. Giữ nền vàng ở (0, 99, 44) trong world_nexus và để thoáng hai khối phía trên.

## La bàn tại Nexus

Trong `/ashen tower`, chọn la bàn để tìm cổng của tầng cao nhất đã mở, hoặc Eternal Nexus khi có đủ bảy ấn. Chọn lại cùng đích để tắt đường sáng. Chọn một cổng đã mở khác để đổi hướng. Cổng chưa mở báo việc cần làm ở tầng đầu tiên còn thiếu ấn. Cổng ngừng hoạt động báo rõ tình trạng. Cả hai trường hợp đều giữ đường đang theo, không bật hướng mới. La bàn không dịch chuyển nhân vật. Core kiểm lại quyền khi qua cổng.

Trước đây GuiManager chỉ kiểm cổng hoạt động khi nhấp, dù TowerDirectory đã hiển thị đúng tiến độ. Townwalk34 lưu tiến độ trên AshenGuiHolder để xử lý chọn cổng theo cùng thông tin. Không dùng vật phẩm trong GUI để quyết định quyền đi lại. Nếu tiến độ thay đổi, mở lại bảng để lấy dữ liệu mới.

[Kết quả](../m5/summit05/compass.json) · [Probe](../../tools/m5/CompassProbe.java) · [Đối chiếu](../../tools/m5/audit_compass.py). Paper Summit V5 chạy 16 bảng thật với số ấn và trạng thái hoạt động giả lập. Kiểm 144 lựa chọn qua hàm chọn đích, trong đó 72 lựa chọn bị chặn. Gọi GuiListener bằng sự kiện mô phỏng cho 72 lựa chọn bị chặn, một lần Shift-click và một lần đổi bảng trước tick xử lý. Không đo đường sáng trên client, đăng nhập hay qua cổng thật. Cả 16 bảng SQLite của sandbox trống hồ sơ giữ nguyên. Đã dừng sạch và trả lại JAR, DB ban đầu.

## Tiến độ giữa hành trình

[Kết quả](../m5/summit05/gate-progress.json) · [Công cụ đo](../../tools/m5/GateProgressProbe.java) · [Đối chiếu sau khi dừng](../../tools/m5/audit_gate_progress.py)

Paper Summit V5 chạy townwalk33 trên localhost. Lấy 28 bản sao SQLite V4 có SHA-256 khớp [classkit](classkit-sqlite.json), gồm Vanguard, Arcanist, Ranger và Warden sau mỗi tầng. Mở lại từng bản, kiểm 16 bảng giữ nguyên. Cả 224 ô trên 28 bảng cổng có tọa độ hoạt động và trạng thái đúng theo tiến độ. Sau tầng n, mở n+1 cổng tính cả Valthera. Eternal Nexus chỉ mở sau ấn thứ bảy. 196 đối chiếu quyền riêng qua ValtheraJournal dành cho cổng 2–8. Cổng đầu đã thỏa điều kiện khi đọc được Directory.

Trên bản sao riêng của Ranger cấp 30 sau tầng 4, nạp hồ sơ qua CharacterManager và gọi PaperSkills.savedAccess. Phiên hiện hành được vào Valthera đến Noctharis, bị từ chối ở Draconis, Aetherion và Eternal Nexus. Thử epoch khác bị từ chối cả tám. Sau shutdown chỉ players.updated_at thay đổi trên bản nạp nhân vật. Đã khôi phục JAR và DB ban đầu của sandbox.

Chưa phát sinh sự kiện đăng nhập, thoát phiên, dịch chuyển hoặc hiển thị client thật. Epoch khác do công cụ cung cấp. Không suy ra kết quả reconnect thật hay xác thực online.

## Đăng nhập khi thân nhân vật đã chết và hồ sơ trống

Khi reset offline, hồ sơ trống không đi qua nhánh xác minh trang bị. Trước đây returnToNexus từ chối thân đã chết. Nay PlayerConnectionListener chỉ nhận một sự kiện hồi sinh DEATH đồng bộ của đúng đối tượng Player và phiên đang mở, khi không có hồ sơ hoạt động, không có trang bị đang xác minh và có điểm Nexus hợp lệ. TowerResetRespawn gỡ yêu cầu ngay cả khi có lỗi. Phải kiểm tra lại phiên, trạng thái sống và vị trí sau hồi sinh trước khi cho chọn tộc. Nhánh nhân vật còn hồ sơ giữ quy trình cũ.

JAR `F07EB5A29C3D4A01A6EBC678A9E380D7EEF251F49B6EB444DC89D6431AC23368`. Offline 500/500 và 1.817/1.817, gồm 5 ca mới về phiên, yêu cầu trùng, điểm đáp, lỗi và sự kiện thiếu. Paper hai lượt trước và sau restart, mỗi lượt một handler được đăng ký, gọi trực tiếp completeJoinAsync với hồ sơ chưa tồn tại (generation 0), kiểm 9 nguồn đi × 2 trạng thái nền Nexus. 16 bảng không thay đổi. DNS ngoài bị chặn, lỗi tra khóa Yggdrasil. [Đối chiếu](rebirth-paper.json) · [Probe](probe/RebirthProbe.java).

Chưa đo nhân vật có generation âm sau reset, sự kiện respawn thực hoặc chuyển thế giới trên client. Kết quả bên dưới thuộc JAR trước.

## Đã đo

- JAR SHA-256 `D3E31B2B0411597EADC6F4F3DE3D89B46FEABD557C337ECC9352308171779ACD`. Maven offline đạt 485/485 tập trung và 1.812/1.812 toàn bộ, 235 bộ, không bỏ qua.
- Paper localhost gọi trực tiếp savedAccess với bảy hồ sơ thử đã mở đủ bảy tầng và Eternal Nexus. Mỗi điểm đến kiểm hồ sơ hợp lệ, thiếu hồ sơ, sai phiên, sai đời và sai UUID. Đạt 280 kiểm tra lần đầu và 280 sau restart. Sai UUID trả lỗi, ba trường hợp không đủ điều kiện còn lại bị từ chối.
- So sánh 16 bảng SQLite V4 trước và sau mỗi lượt. Chỉ updated_at của bảy hồ sơ đã nạp thay đổi. Giữ 2.296 hàng giao dịch. Hai lượt dừng sạch. Mỗi lượt ghi lỗi tra khóa Yggdrasil khi DNS bên ngoài bị chặn.
- [Kết quả và dấu kiểm](return-paper.json) · [Kiểm tra dữ liệu](../../tools/m4/audit_return.py) · [Probe](probe/ReturnProbe.java)

## Điểm đáp trên Paper

Cùng JAR, đã kiểm PaperSkills.sanctuary với 7 tầng và Eternal Nexus. Mỗi nơi có 12 lần gọi. Đạt 96/96 trước và 96/96 sau restart. Người đủ điều kiện dùng nền địa phương hoặc về Nexus khi nền địa phương thiếu. Khi yêu cầu về Nexus, nền địa phương không được thay thế Nexus nếu thiếu khối vàng, bị chặn ở chân hoặc đầu. Khi thiếu cả hai nền, kết quả rỗng.

Lượt ban đầu dừng do công cụ từ chối đất ở Y61 tầng 3. Giữ log đó riêng. Hai lượt đầy đủ dùng bản sao phẳng mới, cho phép công cụ lưu và hoàn nguyên cả đất tự nhiên. Mỗi lượt xác nhận khôi phục đủ 27 khối, không đổi hàng SQLite và dừng sạch. DNS ngoài vẫn bị chặn. [Kết quả](refuge-paper.json) · [Probe](probe/RefugeProbe.java) · [Đối chiếu](../../tools/m4/audit_refuge.py)

## Còn phải kiểm

Chưa đăng nhập client, chưa reset thật, chưa chứng minh toàn bộ listener, dịch chuyển về Nexus, thông báo khi thiếu nền hoặc nhân vật chết khi vào lại. Cần kiểm trên bản sao map hoàn thiện. Không có kết quả xác thực online hoặc tải 100 người. RELEASE HOLD.
