# Tổ đội săn quái và Guardian

## Townwalk81 · Quản lý thành viên

Đội trưởng dùng `/ashen party promote <tên>` để trao quyền trong đội hiện tại. Người được chọn lên đầu danh sách, những người còn lại giữ thứ tự tương đối. Đội trưởng cũ vẫn là thành viên. Dùng `/ashen party kick <tên>` để đưa một thành viên khác ra khỏi đội. Người bị đưa ra cần lời mời mới, không có vé trở lại. Để tự rời đội, dùng `/ashen party leave`.

Hai lệnh yêu cầu toàn đội sẵn sàng theo điều kiện di chuyển của Core. Không được đổi khi có người đang giao tranh, đang xác minh trang bị, đã đăng ký Guardian hoặc đang đánh Guardian. Thành viên cần hiện diện và nhìn thấy cả đội trưởng lẫn người được chọn. Nếu không đủ điều kiện, danh sách và lời mời không đổi.

Sau thay đổi, mời lại những người chưa nhận lời và báo sẵn sàng lại. Các quyền hỗ trợ, vé trở lại và kết quả báo sẵn sàng của danh sách cũ không còn dùng được. Lệnh `rejoin` khi đã trong đội chỉ nhắc xem danh sách.

[Các ca kiểm tra quyền và phiên](../../src/test/java/com/ashenrealms/rpg/listeners/PartyLeadershipTest.java) · [Kết quả offline](party-leadership81.json). Các ca này kiểm logic quản lý đội, chưa đo trạng thái chiến đấu và lệnh bằng người chơi trên Paper.

### Kiểm trên Paper 1.21.4 build 232

[Kết quả](party-leadership81-paper.json) · [Phép thử](../../tools/m6/PartyLeadershipProbe.java) · [Công cụ](../../tools/m6/check_leadership81.py)

Máy chủ riêng nạp JAR 81 thay Core 80 trên bản sao mới của Summit80. Phép thử tạo một PartyManager riêng với năm phiên tổng hợp. Lần lượt đặt một thành viên vào hàng chờ của từng sân trong cùng tick, gọi `manage` với điều kiện `!signedForGuardian` của PaperValthera, rồi dọn bản ghi trong finally. Cả 7 × 5 × 2 thao tác trả BUSY và giữ nguyên danh sách. Khi không còn ai đăng ký, chuyển trưởng và mời trưởng cũ ra đều thành công. Không có đăng ký qua đệm sân, tiêu hao chìa khóa hoặc trận đánh.

Hai lệnh có gợi ý từ console. Hai lời gọi trực tiếp tới bộ xử lý lệnh bằng Player mô phỏng chưa online đều bị chặn. Chưa kiểm trọn `partyChangeReady`, điều kiện nhìn thấy nhau, phiên thật hoặc trạng thái combat. Hai gói HTTP đúng hash. Paper thoát mã 0, SQLite toàn vẹn, bảng players trống. Lỗi lấy khóa Yggdrasil ghi riêng do môi trường offline.

Trên máy QA dùng `python -B tools/m6/check_leadership81.py --report-only` để đọc lại. Chế độ `--run` cần thư mục m4_party81 chưa tồn tại và cache M4. Sau phiên thử, công cụ đã thay điều kiện dừng theo tên probe bằng kiểm lỗi chung khi chờ dấu kết thúc. Phần thay đổi này mới kiểm lại bằng log.

## Trở lại đội sau khi mất kết nối

Townwalk52 bổ sung `/ashen party rejoin`. Sau khi đăng nhập lại, dùng `/ashen party list` để xem gợi ý. Người chơi có 2.400 tick từ lúc ngắt kết nối (khoảng hai phút ở 20 TPS). Chỉ nhân vật cùng đời trong phiên kế tiếp đủ điều kiện. Không tự vào đội hay giữ chỗ. Nếu thành viên thay đổi, đã chủ động rời đội, hết hạn hoặc máy chủ khởi động lại thì cần lời mời mới. Đội trưởng cũ trở lại với tư cách thành viên. Không khôi phục báo sẵn sàng, quyền vào trận hoặc hiệu ứng từ phiên trước.

**Skydive · Kiểm trên bản 52 khi có sandbox.** A và B lập đội 2/5 tại Nexus. B ngắt rồi vào lại, dùng `/ashen party list` và `/ashen party rejoin`. Chụp danh sách hai bên và HUD, kiểm A vẫn là trưởng nhóm. B nhập lại lệnh một lần, đội phải còn 2/5. Sau `/ashen party leave`, B thử lại và phải bị từ chối. Không giao dịch hay vào sân Guardian.

## Nhận diện đồng đội trên thanh HP

Townwalk50 tính chiều dài nhãn sau khi lọc người chơi cùng thế giới, có thể nhìn thấy và có dữ liệu HP hợp lệ. Với một đồng đội, thanh hiện đủ tối đa 16 ký tự. Với hai, ba hoặc bốn đồng đội, mỗi tên có lần lượt 13, 9 hoặc 6 ký tự. Tên dài giữ lại hai ký tự cuối. Nếu các nhãn vẫn giống nhau, hậu tố số phân biệt vị trí trong danh sách đang hiện. Số này có thể đổi khi đồng đội rời vùng hiển thị. Dùng `/ashen party list` để xem tên đầy đủ.

Ví dụ, hai tên Scale04A và Scale04B trước đây cùng bị rút thành Scale0. Giờ người xem thấy trọn tên khi chỉ có một hoặc hai đồng đội. Màu và phần trăm HP giữ nguyên. Kiểm thử ngoại tuyến ở [PartyVitalsTest](../../src/test/java/com/ashenrealms/rpg/listeners/PartyVitalsTest.java). Chưa kiểm độ rộng nhãn trên client ở các mức GUI Scale.

## So chặng Vô Tận trước khi qua cổng

**Kết quả trả về muộn** · [Bảy ca trên Paper](../m5/summit05/party-late.json) dùng truy vấn mùa và hàng đợi CombatMailbox thực tế. [Công cụ thử](../../tools/m5/PartyLateProbe.java) tạo phiên và đội tách riêng. Các thay đổi diễn ra trước lượt xử lý kết quả trên luồng chính. Thứ tự giữa thay đổi đó và lúc SQLite đọc xong không được kiểm soát.

| Trường hợp | Lượt gọi xử lý | Báo chặng được lưu |
|---|---:|---:|
| Bình thường | 1 | 1 |
| Rời rồi lập lại cùng đội | 1 | 0 |
| Đổi thế giới | 0 | 0 |
| Ngắt rồi mở phiên mới | 0 | 0 |
| Đã đăng ký Guardian | 1 | 0 |
| Chủ động đưa cùng kết quả vào hàng đợi hai lần | 2 | 1 |
| Đổi thế giới rồi trở về | 0 | 0 |

[Đối soát](../../tools/m5/audit_party_late.py) ghi nhận 1–2 tick, dưới ngưỡng hết hạn 100 tick. Dữ liệu 16 bảng không đổi. Chưa đo người chơi thực, thao tác lệnh, tin nhắn hay mất kết nối mạng thật. Sandbox cô lập không lấy được khóa Yggdrasil.

**Townwalk42 trên Paper** · [Kết quả đối chiếu](../m5/summit05/party-stage.json). [Công cụ kiểm tra](../../tools/m5/PartyStageProbe.java) gọi dịch vụ đọc chặng của plugin đang chạy trên bản sao mùa sandbox, sau đó so sánh đủ 21 cặp. Tất cả cùng tầng 1. Hai hồ sơ ở vòng 1, năm hồ sơ ở vòng 2. Hệ thống nhận đúng 11 cặp cùng chặng và 10 cặp lệch vòng. [Đối chiếu sau shutdown](../../tools/m5/audit_party_stage.py) xác nhận 16 bảng giữ nguyên mọi hàng, gồm cả số lần xuất hiện của từng hàng. Sandbox không lấy được khóa Yggdrasil. Chưa kiểm lệnh, quyền xem báo chặng, callback theo phiên hoặc vào trận với người chơi thật.

Khi kết cục IV mở Tháp Vô Tận, tập trung tại Nexus, Eternal Nexus hoặc cùng một tầng. Từng thành viên cấp 50 ở chế độ Sinh tồn, ngoài giao tranh, tự gõ `/ashen party endless`. Core kiểm tra bảy ấn và lịch sử vượt chặng của chính người gửi. Khi xác minh thành công, người gửi biết tầng đích và đồng đội cùng thế giới nhìn thấy nhau hai chiều nhận thông báo. Nếu chưa xác minh được, chỉ người gửi nhận thông báo lỗi.

Gõ `/ashen party list` để so cả vòng và tầng. Vòng 1 tầng 1 và vòng 2 tầng 1 là hai chặng khác nhau. Chưa đủ thông báo thì chưa thể kết luận đội cùng chặng. Đến đúng tầng, gõ `/ashen hunt endless` và đăng ký riêng bằng `/ashen hunt join` trên ô giữa.

Mỗi người có một thông báo gần nhất trong 1.200 tick. Kiểm tra mới thay thông báo cũ, kể cả khi chuyển giữa Guardian thường và Vô Tận. Hai lệnh dùng chung thời gian chờ 100 tick. Đổi phiên, lượt ghé, đội hay đời nhân vật làm thông báo cũ mất hiệu lực. Khi vào hàng chờ, Core xóa thông báo và bỏ kết quả trả về muộn. Việc báo chặng không giữ chỗ hay cấp quyền tham chiến.

Townwalk42 · [Kiểm thử ngoại tuyến](party-stage-offline.json) đạt 325/325 tập trung, 1.982/1.982 hồi quy. [Đối chiếu](party-stage-readback.json) dùng [công cụ đọc bản sao](../../tools/m4/party_stage_readback.py) với bảy hồ sơ trên cùng mùa từ Paper. Hai hồ sơ ở chặng 1, năm hồ sơ ở chặng 8. [Kiểm tra 21 cặp](probe/PartyStageReadback.java) phân biệt 11 cặp cùng chặng và 10 cặp lệch vòng. Mã băm nội dung SQLite giữ nguyên. Đã thử logic với phiên mô phỏng ngoại tuyến, chưa chạy lệnh trực tiếp trên Paper hay client.

## Báo sẵn sàng trước trận Guardian thường

Trước khi đăng ký, mỗi thành viên đứng tại tầng định đánh, ngoài giao tranh trong chế độ sinh tồn, gõ `/ashen party ready`. Khi có bằng chứng chìa khóa, đồng đội cùng thế giới có quyền xem hồ sơ và nhìn thấy nhau nhận thông báo. Dùng `/ashen party list` để xem ai đã báo. Nếu chưa có bằng chứng, chỉ người hỏi thấy hướng dẫn đến NPC. Không có dấu báo chưa đủ để kết luận người đó thiếu chìa khóa.

Thông báo hết hạn sau 1.200 tick (khoảng một phút ở 20 TPS). Chờ 100 tick giữa các lần kiểm. Kết quả về sau thời hạn 100 tick, sau khi đổi đội, phiên, đời nhân vật hoặc lượt ghé không được dùng. Danh sách và thanh HP tôn trọng khả năng nhìn thấy nhau hai chiều. Lệnh không giữ chỗ, không tiêu chìa khóa, không kiểm Vô Tận. Từng người vẫn tự đăng ký tại sân và GuardianTrial kiểm lại điều kiện.

Townwalk36 · [Kiểm thử thời hạn và phiên](../../src/test/java/com/ashenrealms/rpg/listeners/PartyReadinessTest.java) · [Bằng chứng](../m5/summit05/party-keys.json) · [Đối chiếu sau khi dừng](../../tools/m5/audit_party_keys.py). Offline 306/306 tập trung, 1.970/1.970 hồi quy. Paper localhost, hai bản sao Ranger đời 1 sau tầng 4. Gọi trực tiếp GuardianArena.checkKey trên bảy sân, xác nhận tầng 1–4, từ chối 5–7. Tên và tọa độ bảy người giữ cổng khớp bản đồ. Hàng đợi trống, không bắt đầu trận. Không có người chơi thật, chưa kiểm nhập lệnh, nhận tin hoặc thay đổi quyền hiển thị trực tiếp.

- [party01](../../tools/m5/PartyKeyProbe.java) cố ý truy vấn thêm đời 2. Kiểm log chung **FAILED** vì bảy lỗi SQLite. Đối chiếu riêng xác nhận đủ bảy lỗi từ DatabaseManager.forGeneration, đúng lý do và không có lỗi Core khác.
- [party02](../../tools/m5/PartyKeyReadProbe.java) chỉ truy vấn đúng đời, kiểm log chung đạt. Cả hai lần dừng sạch, 16 bảng không đổi, khôi phục DB và JAR của sandbox. Log nằm trong `.runtime_sandbox/m4_townwalk36/summit-party01` và `summit-party02`. Không xác thực online.

## Kiểm chứng dịch vụ liên lạc trên Paper

[Bằng chứng và SHA-256](social-paper.json) · [Công cụ đo](probe/SocialProbe.java) · [Đối chiếu](../../tools/m4/audit_social_live.py)

JAR townwalk27 `5a5a4bbdaaf736411547c5142821c37a08c35c1d9e1be19ae9b67fa2967bd0ea`, Paper 1.21.4 localhost, năm phiên tổng hợp. Bản sao kho dữ liệu sau lượt kinh tế được nạp ở thư mục riêng. Lệnh chạy `python -B tools/m4/stone_live.py 01 social` chỉ dùng một lần với mã 01. Kiểm lại bằng `python -B tools/m4/audit_social_live.py 01`.

- Đã chuyển nút tham gia và từ chối qua JSON Adventure rồi đọc ngược cả hai lệnh. Bốn thành viên từ chối, được mời lại cùng tick mô phỏng, không dùng được mã cũ, sau đó gia nhập bằng mã mới.
- Khớp 16 tổ hợp người nhận trong nhóm năm với điều kiện hiển thị mô phỏng. Sau khi một người rời đội, danh sách cũ không còn người nhận. Kết thúc năm phiên thử, danh sách đội trống.
- Với chín world đang nạp, gọi hàm mô tả điểm tập hợp từ vị trí (0,70,0) đến (3,72,−4). Chín cặp cùng world chỉ hướng Đông Bắc khoảng 5 khối và lên 2 khối. 72 cặp khác world chỉ hiện vùng đích và thông báo khác thế giới.
- [Bang hội](GUILD.md) có sĩ số 3 → 4 → 3. Sau khi dừng sạch, kiểm toàn vẹn SQLite và đối chiếu 16 bảng. Chỉ thời gian cập nhật năm hồ sơ thay đổi. Đã phục hồi JAR và DB sandbox cũ, khớp SHA-256.

Chưa chạy lệnh qua Player thật, chưa kiểm quyền nhìn thấy nhau của Bukkit, nội dung tới cửa sổ chat hoặc thao tác nhấn nút trên client. Các mã thời gian lời mời do công cụ cung cấp. Chưa xác thực online.

## Liên lạc khi đi săn

Gõ `/ashen party chat Gặp ở cổng Bắc` để nhắn cho đồng đội. Gõ `/ashen party rally` tại nơi muốn cả đội tập hợp. Tin chỉ gửi một lần và không theo dõi vị trí tiếp theo. Cả hai lệnh dùng chung giới hạn một lần mỗi 20 tick. Tin nhắn tối đa 160 đơn vị UTF-16, một dòng, không kèm mã màu. Lệnh không đổi thành viên nên dùng được cả trong lúc đăng ký Guardian.

- Cùng thế giới, mỗi người nhận tọa độ X, Y, Z của khối người gửi đang đứng, hướng và khoảng cách ngang tính từ vị trí riêng, cùng chênh lệch cao độ. Hướng dùng chung phép tính với sổ săn. Ví dụ, đồng đội ở X 0, Y 70, Z 0 nhận điểm X 3, Y 72, Z −4 sẽ thấy hướng Đông Bắc, khoảng 5 khối và cần lên 2 khối.
- Khác thế giới, tin tập hợp chỉ cho biết tên vùng đích và nhắc khác thế giới. Chỉ áp dụng tại bảy tầng và hai Nexus. Không mở khóa cổng, không dịch chuyển và không tự đăng ký.
- Chỉ gửi đến phiên và đời nhân vật đang thuộc đội, có quyền hồ sơ, sẵn sàng và nhìn thấy nhau. Không chuyển tiếp tin tồn khi đăng nhập lại. Đây là lệnh chat của plugin, không phải kênh mã hóa. Quản trị viên có thể thấy nội dung lệnh trong log.

## Trả lời từ chat

Chọn **Tham gia** hoặc **Từ chối** trong tin nhắn của đội trưởng. Nút gắn với một lần mời cụ thể, kể cả khi cùng đội trưởng mời lại ngay trong một tick. Nếu không bấm được, dùng `/ashen party accept <tên đội trưởng>` hoặc `/ashen party decline <tên đội trưởng>` cho lời mời đang chờ. Hai bên cần cùng thế giới và nhìn thấy nhau khi trả lời. Lời mời hết hạn sau 600 tick. Vào đội không tự đăng ký trận Guardian.

[Kiểm thử chung với lời mời bang](../../src/test/java/com/ashenrealms/rpg/listeners/GuildPartyInviteTest.java) kiểm lệnh gắn trên nút, phát lại và hết phiên. Chưa kiểm hiển thị và thao tác của hai client.

## Mật độ bãi V4 khi đi cùng nhau

[126 mẫu Paper](density-paper.json) · [Mẫu bãi trống](meadow-paper.json) · [Biên nhận chia XP](dividend-paper.json)

Core chạy trên Paper 1.21.4 với vị trí giả lập ở 42 bãi. Mỗi mẫu gọi `spawnHunts` 80 lần trong cùng tick để quái chưa di chuyển. Đếm số quái ở cách từng vị trí tối đa 44 khối. Không con mới nào ở gần hơn 18 khối, không vị trí nào vượt sáu con. Các số dưới đây tính theo lần gọi, không quy đổi thành giây.

| Vị trí | Tổng số quái mỗi mẫu | Mẫu đạt sáu con quanh mỗi vị trí | Trung vị số lần gọi để đạt trần trong các mẫu đó |
|---|---:|---:|---:|
| Một người ở tâm | 6 | 42/42 | 10 |
| Hai người đứng cách nhau một khối | 6 | 41/42 | 11 |
| Hai người ở hai phía | 9–12 | 42/42 | 14,5 |

Tại bãi 3 Noctharis, hai vị trí liền nhau đếm được 5 và 6 con. Sáu là giới hạn tối đa. Một con có thể nằm trong phạm vi của cả hai vị trí nên không cộng hai số đếm để suy ra tổng số quái. Chưa đo khi quái di chuyển, thời gian chờ thực hoặc tải đông người.

## Chia XP khi hạ Ashen Wolf cấp 1

Gọi trực tiếp dịch vụ `ValtheraLoot.settleHunt` trên Paper với năm hồ sơ SQLite thử cấp 1. Mỗi hàng là một mã trận riêng, tổng 25 XP.

| Số người | Người kết liễu | Mỗi đồng đội |
|---|---:|---:|
| 2 | 13 | 12 |
| 3 | 9 | 8 |
| 4 | 7 | 6 |
| 5 | 5 | 5 |

Bốn trận ghi 14 biên nhận. Đối chiếu ví cho thấy chỉ người kết liễu nhận tổng 49 vàng và 1 mat_floor_01 trong mẫu này. Gọi lại với danh sách nhóm đảo thứ tự và gọi cá nhân không phát thêm thưởng. Sau restart, không phát lại và dữ liệu 16 bảng giữ nguyên. Chưa xác minh thao tác mời nhóm, điều kiện đóng góp và chiến đấu qua client trong mẫu này.

Log tại `.runtime_sandbox/m4_bossbook/{meadow,density,dividend}/`. Với hai lượt meadow và density, dùng bản `run_meadow.py` được lưu riêng trong thư mục từng lượt để đối chiếu hash trước khi công cụ hỗ trợ thêm kịch bản.

## Khi nhóm chưa đủ chìa khóa

Sau khi kiểm xong toàn bộ hồ sơ, người có bằng chứng hợp lệ nhận xác nhận riêng. Người chưa có bằng chứng nhận hướng dẫn xem `/ashen quest` và mốc NPC giao nhiệm vụ thứ tư của đúng tầng. Nhóm vẫn bị từ chối nếu thiếu một chìa. Không gửi danh sách ai còn thiếu. Lỗi đọc dữ liệu không được chuyển thành kết luận thiếu chìa. Phản hồi cá nhân chỉ áp dụng cho đúng thành viên, phiên, world, đời nhân vật và cấp vừa kiểm. Điều kiện Tháp Vô Tận tiếp tục kiểm riêng.

[Đường tới NPC](GRADE_BOOK.html) · [Kết quả Paper](guardadvice-paper.json) · [Phép thử](probe/GuardadviceProbe.java) · [Đối chiếu](../../tools/m4/audit_guardadvice.py).

JAR BBF8EDCC563031E16262ED1721A1F7496E460BE74EFBFFEA12F3B85FC0C685E6. Đạt 106/106 tập trung và 1.847/1.847 hồi quy, 247 XML. Trước và sau restart, trên mỗi tầng gọi GuardianTrial.prepare với hai hồ sơ thử có và không có bằng chứng. Kiểm từ chối nhóm, chấp nhận người đủ điều kiện đi một mình, phản hồi riêng và loại phiên cũ. Đảo thứ tự hai thành viên lần sau. Đối chiếu bảy NPC với cấu hình trong JAR. Cả 16 bảng V4 không đổi. Paper tắt sạch, không xác minh được khóa Yggdrasil ở môi trường offline. Chưa kiểm cú nhấp, nhận chat trên client, đánh boss hoặc trả thưởng trong phép thử này. RELEASE HOLD.

## Đăng ký Guardian · Nhắc đội riêng và trả sân

**Khi đầy túi**, đứng trên mặt nền thường ở điểm đăng ký và gõ `/ashen hunt join`. Không cần bỏ vật phẩm, chọn ô trống hay giữ Shift. Đóng menu, xuống thú cưỡi và thoát giao tranh trước khi dùng. Đứng trên hắc diện thạch khóc nếu muốn vào Tháp Vô Tận khi mùa cho phép. Mỗi thành viên tự đăng ký. Cách nhấp phải bằng tay trống tiếp tục hoạt động. Hai cách cùng dùng một hàng chờ, điều kiện tổ đội và bước xác minh chìa khóa.

[Kết quả](rallyjoin-paper.json) · [Phép đo](probe/GroundjoinProbe.java) · [Đối chiếu](../../tools/m4/audit_groundjoin.py). Trên mỗi lượt Paper trước và sau restart, kiểm 7 điểm đăng ký, 21 trường hợp mặt nền thật, 42 trạng thái ngôi sao trong menu, 14 trường hợp gợi ý theo quyền và 63 lần từ chối với Player mô phỏng. Hồ sơ chưa online không được vào danh sách. Đã trả lại khối nền cũ sau khi đo, 16 bảng SQLite giữ nguyên. Hai lượt chuẩn bị trước dừng do nền vàng và đá đen mạ vàng ngoài danh sách của probe. Log giữ tại m4_groundjoin/play_gold_guard và m4_rallyjoin/play_gilded trong .runtime_sandbox. Hai phiên hoàn thành có cảnh báo Yggdrasil ngoại tuyến. Chưa có đăng nhập thật để kiểm túi đầy và ghi danh thành công.

Khi còn 100 trong 200 tick đăng ký, nếu đội riêng chưa đủ người, người đã đăng ký nhận số người còn thiếu. Chỉ hiện tên khi hai người cùng world, đúng phiên và đời nhân vật, có thể nhìn thấy nhau. Thành viên còn thiếu ở trong sân được nhắc chọn ô 8 hoặc 9 trống, cúi người và nhấp phải mặt trên khối tương ứng. Không tự đăng ký. Người vào sát hạn vẫn được tính nếu đã đăng ký trước bước kiểm tra. Nếu đội hình thay đổi, sân trả chỗ ở lần kiểm kế tiếp. Đội đủ người và nhóm công khai vẫn chờ hết thời gian rồi mới kiểm chìa khóa.

[Đo trên Paper](signup-paper.json) · [Công cụ đo](probe/SignupProbe.java) · [Đối chiếu](../../tools/m4/audit_signup.py). JAR SHA-256 `FE28930124E0CFF4C6FF82F5BCA2E852B7687FE69CF800FFA026637AB41451C0`. Đạt 316/316 ca tập trung, 1.831/1.831 hồi quy, 243 XML. Paper 1.21.4 build 232 trên localhost, hai lượt trước và sau restart. Cả hai bắt đầu đo ở tick 59. Tick 159 nhắc đúng hai nhóm còn thiếu. Tick 258 chưa xác minh sớm. Tick 259 nhóm đủ từ đầu và nhóm đủ ở tick 258 chuyển sang kiểm chìa, nhóm còn thiếu bị từ chối. Thay đội hình làm mất hiệu lực giữ chỗ cũ. Mỗi lượt kiểm riêng 35 tổ hợp chìa và hệ số (7 tầng × 1–5 người). Valthera có 5.320 HP solo và 19.152 HP với 5 người. Từ 3 người, cờ đánh diện rộng và gọi quái hỗ trợ đều bật. Dữ liệu 16 bảng khớp sau hai lượt dừng sạch.

Đo trực tiếp `GuardianSignup.poll` trên đồng hồ Paper và kiểm riêng `GuardianTrial.prepare` với hồ sơ tổng hợp. Chưa kiểm thao tác nhấp, nội dung chat nhận được, giao chiến hoặc nhả sân qua sự kiện người chơi thật. Sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.

## Phạm vi chia XP trên địa hình V4

Ở cả bảy tầng, người kết liễu và từng đồng đội muốn nhận XP nhóm phải ở cùng bãi hoặc cùng sân mini boss với điểm hạ quái, cùng thế giới và cách tối đa 32 khối tính cả chiều cao. Đứng trên đường sát ranh giới không đủ điều kiện. Khi tắt `active-party-hunt`, đồng đội hợp lệ trong bãi vẫn có thể nhận XP theo khoảng cách. Khi bật, vẫn phải thỏa điều kiện đóng góp. Quy tắc chia XP, thưởng cá nhân, Guardian và phạm vi bản đồ cũ được giữ nguyên.

Trước đây `PaperValthera.companions` chỉ gọi `inField` khi bật đóng góp. Valthera cho phép người trên đường ở ngoài vùng an toàn qua bước `eligible`. Nay cả hai nhánh kiểm vị trí trước khi lập danh sách. `HuntShare.withinGround` loại khoảng cách không hợp lệ và kiểm vùng trên bản đồ đang dùng.

[Chi tiết 140 trường hợp](ground-paper.json) · [Đo Paper](probe/GroundProbe.java) · [Đối chiếu](../../tools/m4/audit_ground.py). JAR SHA-256 `8E9A5C6D603EC2548880097D08EBAF184D1F1A0E90689E04606DA356F8B1DDB5`. Offline 311/311 tập trung và 1.826/1.826 hồi quy, 242 XML. Paper 1.21.4 build 232 kiểm trực tiếp `inField` với Location trong thế giới đã nạp. Lượt đầu tắt đóng góp, sau restart bật trong bản sao. Mỗi lượt đạt 42 bãi và 28 sân, hai chiều qua biên dưới 0,01 khối, khác world, chấp nhận 32 và loại 32,01 theo chiều cao. Dữ liệu 16 bảng SQLite khớp trước và sau cả hai lần dừng sạch. Cả hai lần đều thiếu khóa Yggdrasil do giới hạn mạng sandbox.

Chưa kiểm chia XP bằng tổ đội người chơi thật trên bản này. Không có client hay giao dịch XP trong phép đo. Để kiểm 455 tuyến trên JAR này, dùng tùy chọn `--ground` cho `route_book.py` và `road_exposure.py`. RELEASE HOLD.

## XP tại rìa Rừng thông và khi nhận lại kết quả cũ

[Dữ liệu và mã giao dịch](payout-paper.json) · [Phép đo trên Paper](probe/PayoutProbe.java) · [Kiểm tra SQLite chỉ đọc](../../tools/m4/audit_payout.py). Cùng JAR 8E9A5C6D…F8B1DDB5, dùng bản sao năm hồ sơ mẫu đời 1 và ba lần hạ sói giả lập. Chế độ đóng góp tắt. Phép đo gọi trực tiếp `PaperValthera.inField` và `HuntShare.nearby` để lập danh sách đưa vào `ValtheraLoot.settleHunt`. Chưa đi qua đăng nhập, lập nhóm, `companions` hay đòn kết liễu của người chơi thật.

| Vị trí khi hạ sói | A kết liễu | B | C | D cách 32,01 | E khác world |
|---|---:|---:|---:|---:|---:|
| B và C ngoài biên, cách A dưới 0,01 khối | 25 | 0 | 0 | 0 | 0 |
| B vào bãi, C còn ngoài | 13 | 12 | 0 | 0 | 0 |
| C cũng vào, cách A đúng 32 khối theo chiều cao | 9 | 8 | 8 | 0 | 0 |
| Tổng XP | 47 | 20 | 8 | 0 | 0 |

Ba mã hạ quái tạo đúng sáu biên nhận có checksum khớp. Chỉ A được ghi vàng và nguyên liệu. Với mỗi mã, gửi lại ba lần trước khi dừng và bốn lần sau restart, gồm cả danh sách đảo thứ tự đủ năm người và danh sách solo. Cả 21 lần trả về biên nhận gốc, không cộng thưởng thêm. Cả 16 bảng SQLite khớp giữa hai lần dừng sạch. Hai lượt sandbox đều thiếu khóa Yggdrasil. Phép thử không xác minh mất điện hay xử lý yêu cầu đồng thời.

## Hai quái chết cùng tick và yêu cầu chia XP cạnh tranh

[Bằng chứng](contest-paper.json) · [Đo trên Paper](probe/ContestProbe.java) · [Đối chiếu chỉ đọc](../../tools/m4/audit_contest.py). Dùng cùng JAR 8E9A5C6D…F8B1DDB5 và bản sao riêng của năm hồ sơ thử. Tại Rừng thông, Paper phát hai EntityDeathEvent cho hai thực thể khác nhau ở tick 59. Mỗi thực thể có một cửa sổ ValtheraDeaths, từ chối lần mở lồng và lần lấy kết quả thứ hai. Không có XP hay vật rơi Vanilla ở thời điểm quan sát sự kiện.

Bốn tác vụ cùng xuất phát sau khi chờ nhau tại CyclicBarrier. Mỗi quái có hai yêu cầu cho cùng người kết liễu nhưng danh sách đồng đội là C–D hoặc C–E. Chỉ C–E được ghi ở cả hai giao dịch trong lượt này. Không có quy tắc ưu tiên C–E. Mỗi quái cấp 9 + 8 + 8 XP. Theo thứ tự A–E, hồ sơ tăng 9, 9, 16, 0, 16 XP. Chỉ A và B nhận phần thưởng cá nhân. Sau restart gửi lại bốn yêu cầu cho cùng hai mã và không phát thêm. Sáu biên nhận DELIVERED có checksum khớp, toàn bộ 16 bảng giống nhau giữa hai lần dừng sạch.

Quái do `spawnHost` tạo, hạ bằng `setHealth(0)` trong sandbox. Sự kiện chết và dịch vụ thưởng là thật, nguồn đòn đánh và danh sách người nhận là dữ liệu thử. Không đo giao chiến của người chơi, thời điểm ghi SQL đồng thời, mất điện hay xác thực online. Cả hai phiên bị giới hạn mạng và thiếu khóa Yggdrasil.

## Hỗ trợ ngoài sân Guardian

Trong vùng chiến đấu cùng thế giới, Warden có thể chọn đồng đội trong tầm để hồi máu. Kỹ năng tạo khiên dùng cùng danh sách đồng đội. Bộ chọn ưu tiên tỉ lệ HP thấp nhất rồi đến UUID. Kỹ năng vẫn dùng tầm, hệ số và giới hạn mục tiêu riêng. Iron Wall mất hiệu ứng chống đẩy lùi dành riêng cho solo nếu có đồng đội đủ điều kiện trong cùng thế giới, kể cả khi ở xa.

Hai bên phải thấy nhau, còn sống, đã chọn lớp, đã xác minh trang bị và có tài nguyên sẵn sàng. Loại người trong vùng an toàn, đấu trường, đấu tay đôi với nhau hoặc khác tầng. Trong sân Guardian chỉ dùng danh sách thử thách. Không tính hỗ trợ bên ngoài vào điểm Guardian. Guardian Bond bị ngắt khi đổi danh sách tổ đội, kể cả rời rồi gia nhập lại, đổi phiên hoặc hồi sinh. Quyền PvP ngoài sân không thay đổi.

[Bằng chứng](support-paper.json) · [Phép đo](probe/SupportProbe.java) · [Đối chiếu](../../tools/m4/audit_support.py)

JAR `c08729e87d0a9d2f9ba23b96762b2471a4bf9d845c7e201acbf454a1d340be6b`. 714/714 ca tập trung, 1.768/1.768 hồi quy, 220 XML. Hai lần Paper thoát mã 0. Mỗi lần dùng hai phiên mô phỏng trên UUID thật của bảy world, lập lại nhóm để kiểm 14 liên kết khác nhau, 84 cặp khác tầng bị chặn và hai lần rời đội. 16 bảng SQLite có nội dung như ban đầu cả sau khi dừng lần đầu và sau restart.

Mỗi lượt kiểm 161 tệp model và 181.447 tổ hợp thế giới, loài và model. Đúng 161 tổ hợp hợp lệ. Kiểm riêng chữ ký hình khối của 161 tệp, mỗi tầng 23 mẫu. Chưa kiểm hình ảnh client, hồi máu, khiên hoặc PvP với người chơi thật. Sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.

## Lập đội và vào sân

Trong sandbox đã mở cổng Dawnwatch, dùng nhân vật đã chọn lớp và chờ trang bị sẵn sàng. Lệnh dùng quyền hồ sơ AshenRPG.

| Lệnh | Thao tác |
|---|---|
| `/ashen party create` | Lập đội riêng. Giữ nguyên một người để thử thách solo. |
| `/ashen party invite <tên>` | Đội trưởng mời một người cùng thế giới, nhìn thấy nhau. Lời mời có hiệu lực 600 tick. |
| `/ashen party accept <tên đội trưởng>` | Vào đội nếu còn chỗ. |
| `/ashen party decline <tên đội trưởng>` | Từ chối. |
| `/ashen party chat <tin>` | Gửi tin cho đồng đội đang sẵn sàng. |
| `/ashen party rally` | Báo điểm tập hợp tại vị trí hiện tại. |
| `/ashen party` | Xem thành viên. Dấu sao chỉ đội trưởng. |
| `/ashen party leave` | Rời đội. Người tiếp theo theo thứ tự gia nhập nhận quyền đội trưởng. |

Qua cổng riêng từng người. Mỗi người cần tự đủ điều kiện và có chìa khóa đúng tầng. Đứng sẵn cạnh điểm đăng ký trên [bản đồ](MAP_BUILDER.html), chọn ô 8 hoặc 9 trống, giữ Shift và nhấp phải mặt trên nền thường. Mỗi người tự đăng ký trong 10 giây kể từ lần đăng ký đầu. Cùng chọn khối crying_obsidian nếu chơi Tháp Vô Tận trong mùa đã mở.

- Sân chỉ nhận một nhóm một lúc. Người không có tổ đội vẫn ghép công khai tối đa năm người. Đội riêng không ghép thêm người ngoài. Nếu thiếu thành viên hoặc đổi danh sách trong lúc chờ xác minh, phải đăng ký lại.
- Sau khi bắt đầu, trận giữ danh sách ban đầu. Thoát game sẽ rời đội. Đăng nhập lại không nhận lại vị trí của phiên cũ. Không lưu đội sau restart. Kiểm tra [điều kiện đóng góp](GUARDIAN_CONTRIBUTION.md) khi nhận thưởng.
- Thanh HP hiển thị tối đa bốn đồng đội đủ điều kiện cùng world, tên rút gọn và phần trăm máu. Màu và độ dài theo người có tỉ lệ HP thấp nhất. Cập nhật mỗi 10 tick. Đội xã hội không tự cấp thưởng Guardian, không thay quy tắc PvP ngoài sân.

## XP khi săn chung ngoài sân Guardian

### Chế độ thử nghiệm có xét đóng góp

Trong sandbox, đặt `progression.active-party-hunt: true` trước khi bật Paper. Mặc định tắt. Chỉ thay danh sách đồng đội đủ điều kiện chia XP. Chế độ này giữ nguyên công thức chia bên dưới và không đổi Guardian.

Mỗi quái giữ riêng bằng chứng tham gia trong bộ nhớ. Tại thời điểm hạ quái, cả người kết liễu và người nhận XP phụ phải ở cùng bãi hoặc cùng sân mini boss với quái, trong phạm vi 32 khối. Ngoài các điều kiện thường, người nhận phải thỏa một trong các trường hợp sau trong 200 tick gần nhất.

- Đã gây sát thương HP lên chính con quái đó.
- Đã thực sự chịu sát thương HP thay đồng đội qua liên kết bảo hộ từ đòn của quái đó.
- Đã tăng HP hoặc khiên cho đồng đội có đóng góp trực tiếp còn hiệu lực trên con quái đó. Đồng đội được hỗ trợ vẫn phải đủ điều kiện và ở gần. Không tính hỗ trợ nối tiếp, hồi khi đầy hoặc buff trước lần đánh đầu tiên.

Đủ 200 tick thì bằng chứng hết hạn. Đổi đội, đổi phiên, đổi đời nhân vật, hồi sinh hoặc sang world khác không mang theo bằng chứng cá nhân. Nhóm hạ quái trong một đòn có thể không có ai khác đủ điều kiện. Đây là đánh đổi cần xem trên client trước khi quyết định bật mặc định.

[Biên nhận và SHA-256](participation-paper.json) · [Mẫu Paper](probe/ParticipationProbe.java) · [Kiểm tra SQLite](../../tools/m4/audit_participation.py)

JAR `92F3BAF3668F3AF433F4E4718EC9AC84928F1CBD9E76CA97C9B6BD07B7345FCC`. Đạt 456/456 tập trung và 1.786/1.786 hồi quy. Paper localhost chạy hai lượt, bật tùy chọn trong bản sao. Năm phiên tổng hợp vào cùng đội. Công cụ mô phỏng đóng góp trực tiếp qua HuntParticipation rồi chuyển danh sách vào dịch vụ thưởng. Chưa đi qua sự kiện chiến đấu, kiểm vị trí, hồi máu, khiên, bảo hộ và thao tác client thực tế. Không xác minh đăng nhập online, thiếu khóa Yggdrasil trong sandbox.

| XP | Kết liễu | Đánh cùng | Hỗ trợ | Đúng hạn hết 200 tick | Đứng yên |
|---|---:|---:|---:|---:|---:|
| Hỗ trợ có hiệu quả | 9 | 8 | 8 | 0 | 0 |
| Hỗ trợ bằng 0 | 13 | 12 | 0 | 0 | 0 |
| Tổng | 22 | 20 | 8 | 0 | 0 |

Hai giao dịch gốc và ba biên nhận XP phụ khớp SQLite. Chỉ người kết liễu nhận vàng và nguyên liệu. Gửi lại với đội đảo thứ tự, dưới dạng solo và sau restart đều không cấp thêm. Nội dung 16 bảng sau restart khớp sau lượt đầu. RELEASE HOLD.

### Chế độ mặc định và cách chia quỹ XP

Đây là mức thử nghiệm do nhóm phát triển chọn. Người kết liễu và đồng đội phải cách điểm hạ quái tối đa 32 khối, cùng world, có thể nhìn thấy nhau theo quyền Paper và đang trong vùng săn hợp lệ. Đồng đội phải ở Survival, đã chọn lớp và hoàn tất hướng dẫn, còn sống, đã được xác minh, chưa đạt cấp 50, chênh tối đa 5 cấp với người kết liễu. Không yêu cầu từng người gây sát thương. Vì vậy người đứng yên đủ gần vẫn có thể hưởng XP, cần đánh giá trước khi mở công khai.

Chia quỹ XP sau hệ số chênh cấp của người kết liễu. Mỗi đồng đội nhận tối đa phần nguyên của suất đều và chịu thêm giới hạn theo cấp của chính mình. Phần lẻ và lượng không thể cấp cho đồng đội trả về phần người kết liễu, vẫn chịu trần cấp 50. Ví dụ quái 25 XP chia ba thành 9, 8, 8. Vàng, đá, nguyên liệu, nhiệm vụ, danh vọng và quyền Guardian vẫn theo cơ chế riêng ban đầu.

Mỗi người nhận XP phụ có biên nhận PARTY_HUNT_XP_V1 trỏ về giao dịch gốc. Một giao dịch SQLite V4 bao trùm cả nhóm. Nếu đời nhân vật đã thay đổi hoặc quyền vào tầng không còn hợp lệ, từ chối giao dịch nhóm và ghi log để đối soát. Không tự ghi lại phần thưởng. Chỉ công bố khi commit thành công.

### Đối chiếu XP

[Bằng chứng](share-paper.json) · [Mã thử](probe/ShareProbe.java) · [Đối chiếu sau restart](../../tools/m4/audit_share.py). JAR `0e6ce4d8dc75d6cfddd9e1b743bc017af6899d1887caf526b822d25ae036c7ad`. 654/654 tập trung, 1.746/1.746 hồi quy, 214 XML. Kiểm ngoại tuyến gồm sai đời, yêu cầu trùng, chênh cấp, cự ly và lỗi chủ động khi ghi biên nhận cuối. Lỗi này hoàn tác cả XP đã ghi cho đồng đội.

Paper dùng năm hồ sơ tổng hợp. Dịch vụ xử lý hai lần hạ Ashen Wolf cấp 1, mỗi lần 25 XP. Nhóm ba nhận 9/8/8 và nhóm năm nhận 5/5/5/5/5. Tổng sau cả hai lần là 14/13/13/5/5. Đã xác minh hai biên nhận gốc, sáu biên nhận XP, số dư vàng và nguyên liệu. Gửi lại với danh sách khác và dạng solo đều không cấp thêm. Sau restart cả 16 bảng khớp bản lưu trước restart. Hai lần tắt mã 0, xác thực Yggdrasil không hoạt động trong chế độ offline. Chưa kiểm chứng giao tranh, khoảng cách, thanh máu hoặc nhập lệnh từ client thật.

## Kiểm chứng dịch vụ tổ đội trước khi thêm XP

[Đối chiếu](party-paper.json) · [Mã đo](probe/PartyProbe.java) · [Kiểm chứng sau dừng](../../tools/m4/audit_party.py)

JAR `e3d3b4e39d1190931992fe6546ff54a17867ce25ab834df4c533830e9f26abcf`. 649/649 ca tập trung, 1.741/1.741 hồi quy, 213 báo cáo XML. Paper localhost hai lần thoát mã 0. Trên mỗi lần khởi động, dùng hồ sơ thử đã có bảy ấn và phiên mô phỏng. Lập nhóm qua dịch vụ, từ chối người thứ sáu, kiểm tra thành viên ngoài đội, gọi GuardianTrial.prepare cho 7 tầng × 5 quy mô. Sau restart bắt đầu với danh sách trống, lặp 35 tổ hợp cho kết quả giống nhau. Đối chiếu nội dung 16 bảng SQLite không đổi.

| Người | HP | Sát thương | Diện rộng và gọi lính |
|---:|---:|---:|---|
| 1 | ×1 | ×1 | Tắt |
| 2 | ×1,65 | ×1,15 | Tắt |
| 3 | ×2,3 | ×1,3 | Bật |
| 4 | ×2,95 | ×1,45 | Bật |
| 5 | ×3,6 | ×1,6 | Bật |

Chỉ xác minh hệ số và cờ. Chưa đo người chơi gửi lệnh, thao tác đăng ký, chiến đấu đồng thời, HUD trên client hoặc tải 100 người. Sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.
