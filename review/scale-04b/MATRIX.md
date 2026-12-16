# 38 ca kỹ năng · Tổng hợp nhiều phiên sandbox

[Đối chiếu M2](../m2-close/README.md) · 37 PASS trong phạm vi mẫu và 1 PARTIAL. Các mã đợt cũ dẫn về hồ sơ lịch sử.

| Ca | Kết quả | Offline | Phạm vi và giới hạn |
|---|---|---|---|
|DMG-01|PASS|51|51–52. Tầm, góc, tường, có và tháo kiếm. ImpactId đo riêng ở 52.|
|DMG-02|PASS|—|52–54. Đổi hướng, rời tầm, tiêu ba tầng khi hụt, choáng và mark.|
|DMG-03|PASS|W|54. Mob DEF 10/30. AC đo PvP hai chiều DEF 57,81/16,8 trong và sau hạn giảm DEF.|
|DMG-04|PASS|—|30,52. Hai đích phụ cùng cast có tỷ lệ chí mạng/thường 1,5. Không suy phân phối RNG.|
|DMG-05|PASS|—|52. Click nhanh. BU xác minh tĩnh nhánh bỏ qua sweep khi hủy đòn chính lên golem. [DX EN và EO](../../SCALE_04B_PROGRESS.md) một cast, ba đích. Ba sự kiện quét thử bị hủy. EZ xác nhận hai đòn quét Vanilla tự nhiên và không quét phụ với Vanguard. FA/FB đã thử chuột trái, chưa xác nhận giữ nhiều tick ở hai lượt đó. [HoldQA](../m2-close/README.md) Owner xác nhận giữ nút, 3 receipt khớp 3 đích, HP ổn định 80 tick. Chưa đo thời lượng nút độc lập.|
|DMG-06|PASS|51|51–52. Thứ tự, giới hạn đích, biên nón. Hoán vị đầy đủ chỉ offline.|
|CC-01|PASS|AB|EI–EJ, DX. Hai Evoker, một đang niệm SUMMON_VEX, một đứng yên. Ngắt tại sự kiện phát phép và cộng đúng một tầng Resolve. [Giới hạn](../../SCALE_04B_PROGRESS.md).|
|CC-02|PASS|AB, AM|55 và BD. Boss, break và đích miễn STUN riêng. Poise vẫn có thể vỡ.|
|CC-03|PASS|56,U,AB|56–57. Một nguồn 1,2 → 0,6 → 1,2 s. Y2 và BN đạt đa nguồn và chặn di chuyển. BZ chặn phát phép khi còn choáng. CA. Choáng ngắn hết trước phát phép, 3 Vex. CB hủy khi hết choáng bằng tín hiệu thử. [DX EK và EL](../../SCALE_04B_PROGRESS.md) đo Bash hai nguồn qua API, ngắt phép sau choáng và 318 cặp di chuyển. [EU](dx/eu.json) đo năm bộ đếm trước, đúng và sau hạn trên Paper. Chưa chứng minh đòn trúng đúng nano giây hết miễn.|
|CC-04|PASS|U,V,BT|EC nguồn rời vẫn khóa di chuyển và né đến hạn. EE phiên mục tiêu mới sau hạn không kế thừa choáng. EH xác nhận HUD thật. EX kiểm tra offline hai thời hạn chồng nhau khi đổi phiên. Thoát và vào lại cùng giây, né sau hạn. FC qua API thấy READY trước hạn 656 ms, né và di chuyển được. [RejoinQA](../m2-close/README.md) xác minh Paper nhận swap trong PvP trước hạn 1.060 ms ở phiên mới, hết khóa và né thành công. Chưa đo phím vật lý trong hạn.|
|CC-05|PASS|56,U|56. Mob mới cùng vị trí trước hạn cũ. Trùng UUID khác đời chỉ offline.|
|DEF-01|PASS|W, AJ|B, AH và AI. DR 35%, không shield, target 5,9/6,1 và miễn đẩy solo cấp vận tốc server.|
|DEF-02|PASS|—|30. Projectile thật, hệ số 0,65.|
|DEF-03|PASS|W, AJ|B kiểm CD, AH hết DR, AI hết miễn vận tốc và golem giữ target. Không xác nhận dịch chuyển client.|
|DEF-04|PASS|—|30. Một parry, hoàn 7,5 STA, hai đích.|
|DEF-05|PASS|W, AJ, AM|30 và BD. Đạn thật ở 30, các nhánh Counter qua API Core trên Paper ở BD.|
|DEF-06|PASS|W, AL|BB. Hai Counter cùng bật, hai đòn trong tick 264, một phản đòn trúng hai đích. Không lặp trong mẫu.|
|DEF-07|PASS|W|BC. Cùng một grant, hấp thụ hai đòn, phần dư trừ HP, Bash trong và sau hạn miễn.|
|DEF-08|PASS|—|30. Projectile, giảm sát thương sau vỡ rồi hết hạn.|
|DEF-09|PASS|—|30. Hai thứ tự Wall và chiêu cuối, hệ số 0,4225.|
|DEF-10|PASS|—|30. Chiêu cuối rồi Counter, không suy chiều ngược.|
|BUFF-01|PASS|—|30. Human tăng 8% sát thương.|
|BUFF-02|PASS|V|BC. Heavy giữ snapshot +8% qua hạn. Đòn legacy qua API lấy hệ số tại impact.|
|BUFF-03|PASS|—|30. Không thu lần bị chặn, hai lần hợp lệ.|
|BUFF-04|PASS|—|45. Ba hiệu ứng, hồi sinh, cooldown và WP khi giữ túi.|
|BUFF-05|PASS|V|AA. Phiên mới trước hạn Human Resolve, hiệu ứng đã mất, CD giữ nguyên hạn. Lượt 30 sau hạn.|
|BUFF-06|PASS|—|Z. Shutdown trực tiếp khi Human Resolve còn hạn, restart sạch. Lượt 30 quit trước stop.|
|RES-01|PASS|—|30. Bảy phí cơ sở cấp 1.|
|RES-02|PASS|49|50. Thiếu tài nguyên với Heavy, Wall và Basic.|
|RES-03|PASS|44|47. Hai mẫu input, chỉ một lượt thu.|
|RES-04|PASS|49|50. Mốc hồi quan sát được. Biên 1 ns chỉ offline.|
|RES-05|PASS|44|48. Hai chiều đổi ô và tick kết thúc.|
|ADM-01|PASS|X tĩnh|BA. Đủ 7 ô cũ trong LOADING và TICKET, gọi hàm input trên Paper. [DX EP](../../SCALE_04B_PROGRESS.md) chặn 14 lượt qua Bukkit và đo HP đích thật, melee và projectile. ET chặn 19 sự kiện từ bảy lần bấm thật khi LOADING. AI bật, 250 HP, SQLite không đổi tài nguyên. TICKET đo qua API.|
|ADM-02|PASS|X|BR và BS. 7 ô sau READY, tay phụ trống, đảo nút, ngoài managed và ashen.safe qua sự kiện Paper.|
|ADM-03|PARTIAL|44, BT, [GY](gy.json)|GY thay phiên giữa hai đòn cùng hạn khi Core đang duyệt tick, không gọi trực tiếp commit. EW thêm 3 ca offline gửi lại token cũ khi vận cùng kỹ năng. 46. Quit trong windup, hoàn STA. EV vào lại trước hạn 140 ms, thấy READY sau hạn 99 ms. [FF](dx/ff.json) phát lại token cũ trên Paper sau hạn 143 ms, chỉ lượt mới gây sát thương. [CastQA](../m2-close/README.md) READY trước hạn khoảng 180 ms, hoàn 26 STA, chỉ đòn mới gây sát thương. [OverlapQA](../m2-close/overlap.json) đòn mới vận chồng 216,5634 ms, không bị token cũ tác động. Chưa thấy callback tự nhiên qua epoch. Owner duyệt ngoại lệ, giữ PARTIAL.|
|ADM-04|PASS|AO (CD), EA|AZ, EB từ chối bảy biểu tượng cũ và EB từ chối kiếm sai đời trên Player mô phỏng. [ER](../../SCALE_04B_PROGRESS.md) chặn kiếm và 7 biểu tượng cũ trên người chơi thật. Đòn mới đúng một hit, WP 10. ES xác minh 10 bằng chứng hợp lệ ở đời 1, bị chặn ở cả hai lớp bảo vệ đời 2 trong phép thử API trên Paper. AO đo CD riêng ngoại tuyến.|
|ADM-05|PASS|—|30. Timeout tự nhiên 201 tick và vào lại, chưa đo liên tục HP.|
|ADM-06|PASS|AF, BO|BR. Paper cùng phiên, 588 mẫu, trả đồ trên con trỏ và phục hồi một rồi bảy ô. Bảy kỹ năng qua API.|

## BN · Hai Vanguard và di chuyển của golem

Lịch sử trước EU · CC-03 PARTIAL. JAR BL, Paper 1.21.4 build 232, hai client localhost. Bản sao riêng đặt B thành Vanguard bằng lệnh quản trị. Hai người luân phiên dùng Shield Bash qua API kỹ năng. Golem thử có AI bật, tốc độ 0,25 và 250 HP, 250 Poise ban đầu. Từng lượt đặt lại vị trí trước khi đánh và yêu cầu tìm đường tới x = 6 sau khi đánh.

| Lượt | Nguồn | Choáng (giây) | Số lần chặn di chuyển | HP sau đòn | Poise |
|---|---|---:|---:|---:|---:|
| 1 | A | 1,2 | 23 | 228,604 | 215 |
| 2 | B | 0,6 | 10 | 216,179 | 180 |
| 3 | A | 0,3 | 5 | 194,783 | 145 |
| 4 | B | 0 | 0 | 182,358 | 110 |
| 5 | A | 1,2 | 22 | 160,962 | 75 |

- Năm cast ID khác nhau, cùng đích. Mỗi lượt trừ đúng 18 STA của nguồn. Cả năm yêu cầu tìm đường thành công. Trong 319 cặp EntityMoveEvent từ LOWEST tới MONITOR, 60 lần trong hạn bị hủy và 259 lần ngoài hạn không bị hủy. Mọi mẫu cuối tick khi còn choáng có x = 0. Sau hạn golem đi được theo trục x. Điều này không chứng minh toàn bộ AI bị tạm dừng.
- Đòn bốn khởi tạo miễn 3 giây. Mẫu cuối còn miễn cách hạn 49,0405 ms, mẫu đầu hết miễn sau hạn 2,144 ms. Không có đòn trúng đúng hạn trên Paper. Chưa xác minh ngắt cast AI thật. Giữ bằng chứng đúng nanosecond ở mức offline.
- Paper thoát 0, cả hai client ngắt kết nối. Không điều khiển lại sau khi người dùng dừng Computer Use. Chưa chứng nhận đóng client. Sáu stack RPG nguyên vẹn, không vật rơi, SQLite V4 giữ nguyên. RELEASE HOLD.
