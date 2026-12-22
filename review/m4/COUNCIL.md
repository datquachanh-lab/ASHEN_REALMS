# Hội đồng Elarion · Bản thử tại Nexus

## Townwalk83 · Đọc trước khi chọn

Tại Eternal Nexus, gõ `/ashen quest` để so sánh bốn bục. Chọn tay trống và nhấp phải bục để xem lời thề cùng tác dụng nếu thắng. Chỉ xác nhận bằng Shift và nhấp phải lần nữa trong 10 giây nếu muốn dùng phiếu duy nhất của tài khoản trong mùa. Bục có hiệu ứng tắt vẫn cho phép chọn kết truyện.

Sau khi chốt, lệnh và bục cùng hiển thị trạng thái do `CouncilSeason` xác minh. Khi chưa xác minh được, kết truyện vẫn hiện nhưng chưa có thông báo áp dụng hay danh hiệu. Danh hiệu Thần Quyền chỉ hiện nếu phiếu của đời nhân vật đang xem khớp kết cục. Với Tự Do Phàm Trần, đọc bục thắng để xem chặng cá nhân.

[Kiểm tra offline](council-guide83.json) dùng bốn lượt bầu với dữ liệu thử SQLite, mỗi lượt chỉ bật một hiệu ứng. Có kiểm thời điểm sau khi ghi phiếu trước khi nạp kết quả và trường hợp tài khoản đã bỏ phiếu ở đời trước. Chưa kiểm giao diện trong Minecraft.

## Từ ấn thứ bảy tới kết cục IV · QA64 offline

### QA71 · Ghi thưởng Guardian cả nhóm

`GuardianTrial.finish` xác định danh sách đủ điều kiện sau khi lọc hiện diện và đóng góp. `GuardianArena.end` gửi danh sách này một lần tới `ValtheraLoot.guardianTeam`. Nhóm 2–5 người dùng cùng giao dịch SQLite và kiểm đời từng người. Mỗi người vẫn có biên nhận riêng. Hàm trả thưởng đơn chỉ chấp nhận trường hợp đúng một người đủ điều kiện. Thiếu người, trùng người, trộn các trận hoặc lẫn biên nhận đã có với lượt ghi mới đều bị chặn. Chỉ công bố thay đổi sau commit.

**Đã kiểm offline** trên JAR `74da2e1b2da4a7c26dbc11cdb778c1186b61e8a2b546c745e36f2f7417387136`. [Công cụ đối chiếu](../../tools/m5/check_atomic_guardian.py) chạy [phép thử](../../tools/m5/AtomicGuardianProbe.java) trên bản sao hồ sơ QA64, dùng hai JVM liên tiếp sau bỏ phiếu. Chạy `python -B tools/m5/check_atomic_guardian.py` tại gốc có cache kiểm thử và đúng hai JAR QA64, QA71.

- Trận `09c42a2e-98cd-4de1-ab2a-c902e786bb57` gây lỗi bằng trigger TEMP khi đã có một dòng tiến độ trong giao dịch và sắp ghi dòng thứ hai. Cả hai vẫn ở chặng 1, không có biên nhận trận. Sau khi đóng JVM, so sánh hai chiều cả 16 bảng không thấy thay đổi.
- Trận mới `c2f12935-2022-4c64-a794-96a647526518` bắt đầu ở chặng 1. Cả hai lên chặng 2. Gửi lại theo thứ tự ngược giữ nguyên hai mã thưởng. SQLite chỉ thêm hai thưởng và hai dòng tiến độ. Vàng và nguyên liệu từng người khớp.
- Lượt tập trung đầu có 2 lỗi do hai ca trong ValtheraJournalTest gọi riêng từng người. Đã chuyển sang API nhóm, giữ các kiểm tra quyền nhận và biên nhận. Lượt sau 426/426 trong 93 XML. Hồi quy 2.055/2.055 trong 295 XML, không bỏ qua. Đã so 717 đầu vào sau chuẩn hóa xuống dòng với bản đóng gói. Log thử Guardian SHA-256 `9d0104e262244363e31a4c971348707e697a7bc3414d12ed52d6e55c0a27e355`.

Giới hạn còn lại gồm tương tác người chơi trên Paper, dừng đột ngột và commit chưa rõ. Khi một giao dịch thất bại trước commit, cả nhóm chưa được ghi thưởng. Không tự thử lại hoặc bù dữ liệu cũ. Công cụ dùng đường gọi từng người bên dưới chỉ tái hiện trên JAR QA64.

### QA64 · Lỗi ghi ở thành viên thứ hai trước khi sửa

`GuardianArena.end` gọi `ValtheraLoot.guardian` riêng cho từng người. Mỗi lần gọi có giao dịch SQLite riêng cho thưởng và tiến độ. Nếu lần sau thất bại, lần trước có thể đã hoàn tất.

Trên bản sao tạm thứ hai sau bỏ phiếu, [công cụ thử](../../tools/m5/EndlessPairProbe.java) dùng trigger TEMP chỉ trên kết nối thử để từ chối ghi ENDLESS của người thứ hai. [Đối chiếu SQLite](../../tools/m5/check_finale.py) sau khi JVM kết thúc cho kết quả sau.

| Mốc | Kết quả |
|---|---|
| Trận đôi `cc3a1bea-d32e-4816-a8c8-0fb49b89f421` | Người đầu có hai dòng thưởng và tiến độ. Với người thứ hai, so sánh hai chiều players, material_balances và item_tx_ledger cho thấy không có thay đổi. |
| JVM mới, phiên mới | Người đầu ở chặng 2, người sau ở chặng 1. Tra cứu theo mã trận chỉ người đầu có biên nhận. Dịch vụ từ chối ghép hai chặng khác nhau. |
| Trận solo mới `f7a82813-1481-41ec-9381-e66a8dc92a3d` | Người chậm thắng chặng 1. Chỉ thêm hai dòng cho người này với mã trận mới. Hai dòng trước không đổi. Cả đội đủ điều kiện đăng ký chặng 2 ở Sylvaris. |

**Giới hạn**. Đây là rollback xác định, không phải sự cố mất điện hoặc commit chưa rõ. Chưa xác minh trên Paper. Người thứ hai không được bù trận cũ. Khi xảy ra thực tế, lưu mã trận và kiểm `/ashen quest boss <mã-trận>` cho từng người trước khi xử lý. Nếu không xác định được commit, dừng đối soát, không tự cấp hoặc gửi lại. Chỉ cân nhắc đánh chặng mới sau khi xác minh rollback và đủ điều kiện an toàn.

SHA-256 log thử `3EEB93C3B9BAE26BBDF30E1BE57E1016F3CADBED1DBE1B03A2C422804F840CD2`. Không thay đổi Core, schema V4 hoặc DB gốc.

### Tổ đội qua hai vòng

[Phép thử hai nhân vật](../../tools/m5/EndlessPairProbe.java) chạy sau bước kiểm hai phiếu bên dưới, trên cùng bản sao tạm. Công cụ mô phỏng phiên, vị trí, đóng góp sát thương và đòn kết liễu. JAR QA64 thực hiện xét quyền, tạo thử thách, tính thưởng và lưu tiến độ.

- Qua bảy Guardian bản địa, sau đó hạ Guardian Valthera lần nữa. HP của Guardian này tăng từ 10.973 lên 12.728. Hai hồ sơ mở được chặng 9 tại Sylvaris, chưa đánh chặng 9.
- Sau khi ghi người thứ nhất ở mỗi trận, chỉ người đó tiến chặng. Cả 8 lần đăng ký khi hai người lệch chặng đều bị từ chối với `Mixed stages`. Sau khi ghi người còn lại, cả hai cùng vào được chặng kế.
- Mỗi trận chỉ trả danh sách thắng một lần. Gửi lại từng kết quả ngay sau ghi và sau đóng/mở SQLite đều trả đúng mã cũ, tổng cộng 32 lượt gửi lại. Còn đúng 16 dòng tiến độ và 16 dòng thưởng mới ngoài 2 phiếu. Không thay đổi instance, trang bị hoặc ấn.
- Python đối chiếu người nhận, đời 1, mã trận và nội dung Kill giữa hai loại biên nhận, cộng thưởng vào từng số dư ban đầu rồi so với SQLite. Kết quả một lượt có RNG như sau.

| UUID thử viết tắt | Vàng tăng | Nguyên liệu tăng |
|---|---:|---|
| 6d53ff84 | 6.194 | mat_floor_12 ×15, mat_floor_13 ×23, mat_floor_14 ×12, stone_t6 ×8 |
| 8c4c2d89 | 7.620 | mat_floor_06 ×11, mat_floor_12 ×14, mat_floor_13 ×24, mat_floor_14 ×13, stone_t6 ×17 |

SHA-256 log cục bộ `DFED763F526C59F05EA83A5E565E136797D7E6BFCE97A2115AD943255D97C1A2`. Công cụ giữ đối tượng chiến thắng trong JVM khi mở lại DB. Chưa chứng minh phục hồi khi JVM dừng giữa hai người nhận, giao dịch nguyên tử cho cả đội hay chia thưởng quái thường trên client.

### Điều kiện mở Tháp và đối chiếu trước giao chiến

[Chạy đối chiếu](../../tools/m5/check_finale.py) bằng `python -B tools/m5/check_finale.py` tại gốc dự án có cache QA64. [Phép thử Java](../../tools/m5/FinaleProbe.java) gọi dịch vụ trong JAR `c841ddd08eb8f14085d09da0e740c7053e386e1a1938d714214fee1b7870a0b8`. Chỉ dùng bản sao tạm của hai hành trình tổng hợp.

| Mốc | Kết quả quan sát |
|---|---|
| [Solo](wallet-journey64.json), đã thắng Guardian 7 nhưng chưa nhận ấn | Dịch vụ từ chối cả bỏ phiếu lẫn vào Tháp. SQLite không đổi dữ liệu. |
| [Đôi](duo-journey64.json), đã nhận đủ ấn | Xem trước không ghi phiếu. Một phiếu chưa đủ mở Tháp. Hai người cùng chọn IV đạt ngưỡng 2 của mùa thử `qa64_finale`. Mỗi lần gửi lại lựa chọn khác đều bị từ chối ghi. |
| Trước và sau đóng, mở lại DB | Cả hai hồ sơ giữ phiếu IV. Khi bật IV, chặng 1 trả về `valthera_fallen_guardian`. Khi tắt, cả hai bị từ chối. |

Đối chiếu hai chiều trên 16 bảng mỗi bản sao, kiểm tra toàn vẹn SQLite đạt. Chỉ thêm hai dòng `ETERNAL_VOTE_V1/qa64_finale` cho hai UUID khác nhau, đời 1. SHA-256 của hai DB nguồn không đổi.

- Solo `won-7.db` — `eb7377c81a14583b6b725c22b34bd9276cb658adc2bc4d44367f7da805e3b216`
- Đôi `floor-7.db` — `14bcd67831a04e75df0e8a2fe4e2c0a4ef58a2e7b91a9d91eca48f52a19d79c4`

Ngưỡng hai phiếu chỉ dùng để thử. Chưa kiểm người chơi tương tác với bàn thờ, xếp hàng, giao chiến hoặc khởi động lại Paper trong kịch bản này.

## Tìm ô Tháp Vô Tận

Khi kết cục IV đang có hiệu lực và máy chủ đã mở Tháp Vô Tận, xem chặng tại bục Eternal Nexus. Đến đúng tầng, ra khỏi giao tranh rồi gõ `/ashen hunt endless`. Ánh sao dẫn người đầu tiên tới ô giữa bằng hắc diện thạch khóc, kể cả khi chưa có ai đăng ký. Gõ lại để tắt. Lệnh chỉ dẫn đường trên tầng hiện tại. Mỗi người vẫn cần tự đăng ký bằng `/ashen hunt join` trên ô giữa hoặc nhấp mặt trên theo hướng dẫn. Core kiểm điều kiện tham gia sau khi chốt đội.

Ô giữa trước đây có thể đăng ký trận thường khi cấu hình Vô Tận bị tắt. Townwalk41 chặn trường hợp này cho cả hai cách đăng ký. Muốn đấu Guardian thường, đứng trên nền thường bên cạnh. Khi nhóm Vô Tận đã mở hàng chờ, đường dẫn từ biểu tượng sao tiếp tục chọn ô giữa.

[Ngoại tuyến](../m5/summit05/endless-pads-offline.json) đạt 321/321 tập trung và 1.978/1.978 hồi quy. [Đối chiếu Paper](../m5/summit05/endless-pads.json) dùng hai bản sao cùng dữ liệu mùa đã chọn kết cục IV. Cùng JAR `1b465eda2bb5e7ae8c0793d86258f79349292cdb1de3ffdd1ecfae2f56062b30`. Khi tắt, bảy ô giữa trả CLOSED. Khi bật trên bản sao, bảy ô này trả ENDLESS. Mỗi lượt đều có 28 ô NORMAL và 16 bảng SQLite giữ nguyên.

[Công cụ lấy mẫu](../../tools/m5/EndlessPadProbe.java) đọc khối thật tại 35 vị trí và gọi bộ quyết định chế độ, kiểm hai kiểu dẫn đường bằng tọa độ mô phỏng ở từng vị trí. [Công cụ kiểm tra](../../tools/m5/audit_endless_pads.py) so sánh lại hai lượt sau khi tắt sạch. Chưa có thao tác người chơi, chưa thử đăng ký vào hàng chờ hoặc đánh boss bằng lệnh mới.

## Hiệu lực xác nhận tại bục

Sau khi rời thế giới, hồi sinh hoặc đăng nhập lại, đọc lại bục trước khi xác nhận. Trước đây, nếu kết quả đọc về sau lúc quay lại cùng world, kiểm tra phiên đăng nhập và UUID world có thể vẫn khớp. [ValtheraGivers](../../src/main/java/com/ashenrealms/rpg/listeners/ValtheraGivers.java) hiện kiểm cùng lượt ghé của SkillLives khi nhận kết quả Hội đồng, khi nhận tiến độ Tháp Vô Tận và khi xác nhận tại bục. Giữ nguyên giới hạn 200 tick, đời nhân vật và bục đã chọn. Kiểm tra này chỉ ngăn hiển thị hoặc xác nhận từ lượt cũ. Một giao dịch đã gửi có thể vẫn hoàn tất. Dùng `/ashen quest` tại Eternal Nexus để tra lại phiếu.

**Townwalk32, offline** · [Đối chiếu 685 đầu vào và SHA-256 log](council-visit.json) từ `.runtime_sandbox/m4_townwalk32`. 245/245 tập trung trên 50 XML, 1.961/1.961 hồi quy trên 277 XML. Không bỏ qua ca nào.

- [Lượt ghé](../../src/test/java/com/ashenrealms/rpg/listeners/CouncilVisitTest.java) kiểm điều kiện chấp nhận lời mời khi đi rồi quay lại cùng thế giới, thay lượt sống, đổi phiên, đổi bục, sai đời và thời hạn qua ngưỡng tràn tick.
- [Hai đời nhân vật](../../src/test/java/com/ashenrealms/rpg/world/valthera/CouncilGenerationTest.java) thử trực tiếp tầng ghi nhận phiếu trên SQLite V4 cô lập. Cùng UUID và thời điểm tạo, dùng preview và reset của Core. Lần bỏ phiếu sau reset không tạo phiếu mới trong cùng mùa. Biên nhận vẫn thuộc đời 1. Đời 2 không nhận lại phe hoặc lựa chọn cá nhân và có quyền bỏ phiếu mùa mới tại tầng sổ phiếu. Ca này không kiểm điều kiện bảy ấn.
- Chưa tái hiện callback muộn trên Paper hoặc nhấp chuột thật. Kết quả Paper townwalk31 bên dưới thuộc bản trước.

## Tra cứu tại Eternal Nexus

Khi đến Eternal Nexus, dùng `/ashen quest` để xem mùa, tổng số phiếu, ngưỡng và tình trạng phiếu của bạn. Nếu mùa còn mở, đi về bắc tới bốn bục ở Y 100, Z −12. Từ tây sang đông lần lượt là Phong Ấn Vĩnh Cửu (X −9), Tái Sinh Trong Tro Tàn (X −3), Thần Quyền Mới (X 3) và Tự Do Phàm Trần (X 9). Dùng tay trống, nhấp phải để đọc rồi giữ Shift và nhấp phải lại cùng bục trong 10 giây để xác nhận. Tra sổ không tạo lời mời xác nhận hoặc bỏ phiếu. Khi đã chốt, sổ chỉ kết cục và vị trí bục thắng. Dùng `/ashen tower` để tìm đường về.

Phiếu tính theo tài khoản trong mùa. Chỉ hiện lựa chọn cá nhân nếu khớp đời nhân vật. Với phiếu của đời trước, chỉ báo tài khoản đã bỏ phiếu và không mời xác nhận nữa. Cửa sổ tra cứu kiểm lại phiên, đời nhân vật, thế giới và trạng thái di chuyển trước khi trả kết quả.

**Townwalk31** · 211/211 tập trung và 1.957/1.957 hồi quy. [Kiểm hiển thị](../../src/test/java/com/ashenrealms/rpg/listeners/CouncilGuideTest.java) dùng trạng thái hòa, phiếu đời trước và mùa chốt. [SQLite](../../src/test/java/com/ashenrealms/rpg/database/CouncilGuideLedgerTest.java) kiểm đọc trước và sau xác nhận, mở lại DB, sai đời và đổi mùa.

[Paper Summit V5](../m5/summit05/council-read.json) · [Probe](../../tools/m5/CouncilReadProbe.java) · [Đối chiếu](../../tools/m5/audit_council_read.py). Guide01 dừng trước startup do công cụ so nhầm DB thử với DB gốc. Guide02 kiểm hash riêng từng bản. Bảy hồ sơ tổng hợp từ bản sao chamber3 đọc mùa đã chốt Tự Do Phàm Trần. Chỉ hai người bỏ phiếu nhận dòng phiếu cá nhân. Xác nhận bốn bục, nền và chỗ đứng trong world. Sau khi dừng, 16 bảng khớp từng hàng gồm 2.368 biên nhận và 7 instance. Đã phục hồi JAR và DB sandbox. Log `.runtime_sandbox/m4_townwalk31/summit-guide02/fit.log`. Phép đo gọi dịch vụ trực tiếp, chưa kiểm người thật gõ lệnh, nhấp bục hoặc hiển thị client. RELEASE HOLD.

## Tự Do Phàm Trần · sau kết cục IV

[Kiểm chứng bảy sân Guardian](chamber-paper.json) · [Cách kiểm map](MAP_HANDOFF.md) · [Mã thử](probe/ChamberProbe.java). Chạy `python -B tools/m4/audit_endless.py --chamber --frozen` trên bản sao đã dừng để đối chiếu JAR và bằng chứng đã lưu. Bỏ --frozen nếu muốn kiểm cả nguồn hiện hành với bản đóng gói cũ. Paper sinh 7 thực thể ở 7 UUID world riêng, khớp loài, kích thước và vị trí dự đoán từ region. Năm hồ sơ tổng hợp cùng qua bảy chặng. SQLite giữ 2.296 biên nhận cũ, thêm 2 phiếu, 35 phần thưởng và 35 biên nhận tiến độ. Sau restart cả năm ở bước 8, không ghi thêm thưởng. Thử nghiệm dùng thực thể đứng thay người ở hàng chờ và gọi dịch vụ tính đóng góp. Chưa kiểm người chơi nhấp mốc, chiến đấu thực tế, hiển thị client hay tải nhiều người. RELEASE HOLD.

Tháp Vô Tận dùng lại bảy sân Guardian bản địa. Khi kết cục IV thắng, nhân vật cấp 50 có bảy ấn và đủ điều kiện kết truyện có thể xem chặng tiếp theo tại bục Eternal Nexus. Không bắt buộc bỏ phiếu. Qua cổng thường đến đúng tầng, chọn ô 8 hoặc 9 trống, giữ Shift và nhấp phải **mặt trên khối hắc diện thạch khóc**. Trên nền khác vẫn vào trận tiêu chuẩn. Chọn đúng chế độ ngay từ đầu. Các thành viên phải cùng chặng trong mùa, tổng cộng 1–5 người. Mỗi người cần trực tiếp tham gia theo điều kiện [đóng góp](GUARDIAN_CONTRIBUTION.md).

Đặt khối ngang mặt sàn, không có vật trang trí phía trên. [Bản đồ cho người xây](MAP_BUILDER.html) tính tọa độ theo tâm sân. Tầng 1–3 cách tâm 8 khối về bắc. Tầng 4–7 dùng sân chờ phía bắc. Giữ lối đi qua cổng và có khối thường bên cạnh. Không dịch chuyển quái sang world khác.

- Đi từ 1 đến 7 rồi về 1 ở vòng tiếp. Mức thử vòng đầu ×1,25 HP, ×1,10 sát thương trên mức của nhóm. Mỗi vòng tiếp tăng hệ số lần lượt 0,20 và 0,05. Trần ×3 và ×1,60. Không giới hạn số vòng theo trần độ khó.
- Giữ nguyên phần thưởng và chống farm. Mỗi lượt thắng đủ điều kiện ghi thêm một biên nhận chặng cùng giao dịch với chiến lợi phẩm cá nhân. Người vắng mặt hoặc không đóng góp giữ nguyên chặng. Nhóm có thể giúp thành viên bị chậm bằng các nhân vật cùng chặng. Giao dịch của từng người độc lập.
- Mặc định tắt. Trong sandbox bật `eternal-council.enabled` và `eternal-council.endless-tower` cùng các tầng. Tắt cờ thứ hai sau khi hết trận và khởi động lại để dừng chế độ. Tách lịch sử theo mùa, UUID, đời nhân vật. Đọc và kiểm tra lại từng chặng khi tham gia và kết toán. Chưa đo hiệu năng ở lịch sử dài hoặc 100 người.

[Kết quả](endless-paper.json) · [Phép đo](probe/EndlessProbe.java) · [Chạy với --endless](../../tools/m4/run_surge.py) · [Đối soát](../../tools/m4/audit_endless.py)

633/633 tập trung, 1.732/1.732 hồi quy, 574 đầu vào khớp. JAR `ff77c6f4803b2592de7200c260330f2d70e8fa5bd2e90681425c3767cb68fb97`. Offline kiểm sai tầng, sai đời, chặng cũ bị rollback, gửi lặp và mùa mới. Paper thử qua dịch vụ với hồ sơ tổng hợp, UUID world thật, chiến thắng và hỗ trợ mô phỏng. Hai người tiến đến chặng 8, người đứng ngoài ở chặng 1. Restart tự khôi phục đúng 8/8/1. Bảo toàn 2.296 biên nhận cũ, thêm 2 phiếu, 14 biên nhận hạ Guardian và 14 chặng. Ví, vàng, ID trận và model khớp. Hai lần dừng mã 0, có lỗi khóa Yggdrasil khi offline. Chưa kiểm thao tác đăng ký, trận vật lý, vị trí khối trên map thật hoặc tải đông người. RELEASE HOLD.

## Thần Quyền Mới · sau kết cục III

Mức thử do nhóm phát triển chọn. Khi mùa đã chốt Thần Quyền Mới, tất cả người chơi được cộng 0,05 vào hệ số nguyên tố của kỹ năng ARCANE, FIRE, FROST, HOLY và SHADOW. Ví dụ lửa Drakari từ 1,04 lên 1,09 trước kháng. Dùng giá trị khi thực thi chiêu cho cả đạn bay và sát thương theo thời gian. Không cộng vào PHYSICAL, NONE, Poise, hồi máu, đòn của quái hay sát thương môi trường.

Tại một trong bốn bục kết truyện, nhân vật đã bỏ phiếu cho Thần Quyền Mới trong mùa thắng thấy danh hiệu **Người Kế Thừa Thần Lực** khi xem kết quả. Danh hiệu gắn với đúng đời nhân vật và mùa. Người không bỏ phiếu vẫn hưởng hiệu ứng chiến đấu. Chưa gắn danh hiệu vào TAB hay chat.

Bật `eternal-council.enabled` và `eternal-council.divine-ascension` trên sandbox để thử. Tắt cờ thứ hai và khởi động lại để dừng. Dữ liệu phiếu vẫn được giữ. Chưa bật trong cấu hình mặc định.

[Đối soát](divine-paper.json) · [Phép đo](probe/DivineProbe.java) · [Chạy với --divine](../../tools/m4/run_surge.py) · [Kiểm SQLite với --divine](../../tools/m4/audit_seal.py)

Sau khi sửa thiếu import TargetKind của tệp thử mới, đạt 631/631 tập trung, 1.730/1.730 hồi quy. 572 đầu vào khớp, JAR `5a4a19d684f1b8aacd28b5e407c917047ba807954e894a96b6f168a9287cb054`. Offline đo Arcane Bolt lên người và quái, Shield Bash, Flame Burst và thiêu đốt khi đổi trạng thái sau khi tung chiêu. Kiểm bộ lọc cho cả năm nguyên tố.

Hai lượt Paper với hồ sơ tổng hợp, gọi dịch vụ bỏ phiếu và chủ động đọc lại ở lượt đầu. Sau chốt và sau restart tự nạp, cầu nối kỹ năng đều thấy hiệu ứng. Danh hiệu có ở người đã bỏ phiếu và không có ở người đứng ngoài. DEF vẫn 140, Tro Tàn tắt dù cả ba cờ bật. Chỉ thêm hai phiếu vào 2.296 biên nhận cũ, mọi bảng khác không đổi. Dừng mã 0, lỗi khóa Yggdrasil khi offline. Chưa có người chơi thật nhấp bục, xem danh hiệu hoặc gây sát thương trong Paper. RELEASE HOLD.

## Phong Ấn Vĩnh Cửu · sau kết cục I

Khi hội đồng chọn Phong Ấn, phòng thủ vật lý của người chơi dùng để nhận đòn tăng 5%. Chỉ tính trên DEF dương, trước hiệu ứng kỹ năng. Giữ nguyên DEF gốc trong hồ sơ, RES và chỉ số của quái. 5% DEF không tương đương giảm 5% sát thương. Hồi HP thụ động ngoài giao tranh tăng 10% lượng hồi cơ bản, từ 3% lên 3,3% Max HP mỗi giây đủ điều kiện. Chỉ tăng khi hiệu ứng đã có từ đầu khoảng hồi. Không đổi Max HP, hồi kỹ năng, MP, STA, Poise, thời gian chờ hay điều kiện xác minh trang bị.

Thông số thử, mặc định tắt. Bản sao cần bật `eternal-council.enabled`, `eternal-council.eternal-seal` và `progression.passive-recovery`. Tắt hồi thụ động cũng tắt Phong Ấn. Tắt riêng cờ Phong Ấn và khởi động lại để trả về hệ số thường. Các hiệu ứng cùng đọc một kết quả mùa đã xác minh. Khi chưa đủ phiếu, hòa, thay ngưỡng trái quy định hoặc SQLite chờ đối soát, không áp buff.

[Đối soát hai lượt Paper](seal-paper.json) · [Phép đo](probe/SealProbe.java) · [Chạy với --seal](../../tools/m4/run_surge.py) · [Kiểm SQLite](../../tools/m4/audit_seal.py)

441/441 tập trung và 1.724/1.724 hồi quy. 571 đầu vào khớp, JAR `48b8420373d6d9f0f6bad5f5b68ef57bf3114091e89a7aa9947695e02050277a`. Hai nhân vật tổng hợp bỏ phiếu, nhân vật thứ ba có DEF 140. Trên Paper, đọc phòng thủ 10 lần sau chốt và 10 lần sau restart đều ra 147. Hồ sơ vẫn 140. Tro Tàn không kích hoạt dù bật cả hai cờ. Giữ 2.296 biên nhận cũ và mọi bảng ngoài sổ giao dịch, chỉ thêm hai phiếu. Hai lần dừng sạch, lỗi khóa Yggdrasil trong môi trường offline.

Phép đo gọi dịch vụ và yêu cầu đọc lại sau khi bỏ phiếu. Lần khởi động thứ hai tự khôi phục hiệu ứng. Hồi HP, chặn hồi trong giao tranh và mất quyền tham gia đã đo offline qua RecoveryPulsesTest. Chưa đo trận đấu, hồi máu hoặc nhấp bục bằng người chơi thật trên Paper. RELEASE HOLD.

## Sự kiện Tro Tàn · sau kết cục II

Khi Tái Sinh Trong Tro Tàn thắng, người săn quái thường hoặc tinh anh có thêm một cơ hội nhận một viên đá nếu lần rơi gốc không có đá. Áp dụng cho mọi phe. Mỗi tầng 1–6 rơi đá cùng bậc với tầng, Aetherion dùng T6 theo bảng nguyên liệu hiện hành. Mini boss, Guardian, lượng đá đã rơi, XP và vàng giữ nguyên.

Thông số thử do nhóm phát triển chọn, chưa khóa cân bằng. Khi không bị giảm thưởng, cơ hội phụ là 2% cho quái thường và 5% cho tinh anh. Nếu cơ hội gốc là p và hệ số chống farm là f, tổng xác suất nhận ít nhất một viên là `p + (1 − p) × cơ hội phụ × min(1, f)`, với p đã áp dụng chống farm. Ví dụ ở Sylvaris cùng cấp, 5% thành 6,9% và 25% thành 28,75%.

Mặc định tắt. Trong sandbox bật cả `eternal-council.enabled` và `eternal-council.ashen-surge`. Khi khởi động và sau khi Hội đồng ghi nhận kết cục II, dịch vụ đọc lại thứ tự, chủ phiếu, mã mùa, ngưỡng, trạng thái và checksum. Chỉ áp dụng khi đã xác nhận. Lượt săn xử lý trước khi đọc xong vẫn dùng tỷ lệ gốc. Tắt cờ và khởi động lại để ngừng hiệu ứng, giữ mọi phiếu và vật liệu đã nhận. Không đổi ngưỡng trên mùa đang chạy.

[Kết quả đối soát](surge-paper.json) · [Phép đo](probe/SurgeProbe.java) · [Chạy trên bản sao](../../tools/m4/run_surge.py) · [Kiểm sau shutdown](../../tools/m4/audit_surge.py)

406/406 tập trung và 1.721/1.721 hồi quy. 570 đầu vào khớp. JAR `c90041d0bcdfc7d5ba79af155436f34187a4dbfbdce592bd57bda1a6d1e7379a`. Paper localhost đã dừng mã 0. Hai hồ sơ thử bỏ phiếu cùng kết cục, người thứ ba săn tại tầng 7. Trước ngưỡng không thêm đá. Sau ngưỡng, lượt phụ bằng 0 cho một T6, lượt bằng 0,02 không cho thêm. Ba lần gọi lặp trả đúng biên nhận cũ. SQLite V4 giữ nguyên 2.296 biên nhận trước đó, thêm hai phiếu và ba lượt săn. Tổng tăng 324 vàng và một đá T6. Các hồ sơ khác, vật phẩm và bảng ngoài phạm vi không đổi.

Phép đo gọi dịch vụ trực tiếp, chủ động đọc lại phiếu và truyền số ngẫu nhiên cố định qua hàm thử. Chưa đo thao tác client, callback tự kích hoạt sau khi nhấp bục, phân bố rơi tự nhiên hoặc khởi động lại Paper khi đã chốt mùa Tro Tàn. Có lỗi Yggdrasil do chạy offline. RELEASE HOLD.

[Bàn giao map](MAP_HANDOFF.md) · [Bằng chứng Paper](council-paper.json) · [Đối chiếu sau khi dừng](../../tools/m4/audit_council.py)

## Bố trí cho người xây

Dùng bục đọc sách (lectern) trống tại tọa độ khối Y 100. Đặt sàn ở Y 99, chừa lối rộng 3 khối phía trước, không dựng vách chắn tầm tay. Đặt bảng tên phía sau bục để nhìn rõ khi chưa tương tác. Vật liệu và ánh sáng dưới đây là gợi ý.

**Hội sáu phe** ở world_nexus, Z −24. Từ trục chính nhìn về bắc, đi từ trái sang phải. Giữ đường giữa X 0 thông tới cổng Z −50.

| X | Tên trên bục | Mốc nhìn từ xa | Kết cục ủng hộ |
|---:|---|---|---|
| −15 | The Dawn Covenant | Mặt trời vàng trên đá trắng | Phong Ấn Vĩnh Cửu |
| −9 | The Verdant Circle | Vòm rễ cây và đèn lá | Phong Ấn Vĩnh Cửu |
| −3 | The Ashen Choir | Than đỏ và đá đen | Tái Sinh Trong Tro Tàn |
| 3 | The Arcane Conclave | Kính lam và thạch anh tím | Thần Quyền Mới |
| 9 | The Dragon Throne | Cột đồng và đầu rồng chạm đá | Thần Quyền Mới |
| 15 | The Veiled Order | Rèm tím, xích đứt | Tự Do Phàm Trần |

**Điện kết truyện** ở world_eternal_nexus, Z −12. Người chơi đáp ở (0, 100, 0). Chừa lối về phía nam tới Z 24.

| X | Bục | Quyết định | Hiệu ứng dự kiến, chưa bật |
|---:|---|---|---|
| −9 | Phong Ấn Vĩnh Cửu | Hiến bảy thánh tích, phong ấn Aetherion | Phòng thủ và hồi phục |
| −3 | Tái Sinh Trong Tro Tàn | Giải phóng Aetherion | Sự kiện Tro Tàn, tăng rơi đá |
| 3 | Thần Quyền Mới | Hấp thụ lõi Aetherion | Danh hiệu và sát thương nguyên tố |
| 9 | Tự Do Phàm Trần | Phá tháp và xiềng xích | Endless Tower |

## Quy tắc thử

[Bảy bàn danh vọng](REPUTATION.md) · Bản thử tiếp theo bổ sung săn ngày, Guardian và hiến nạp ở Z −32. Bản thử bỏ phiếu dưới đây vẫn giữ nguyên bằng chứng độc lập.

- Tắt sẵn trong cấu hình. Bản thử cần hệ thống cổng Dawnwatch và nhiệm vụ các tầng hoạt động. Bật riêng eternal-council.enabled trên bản sao. cycle dùng 1–32 ký tự a–z, số, gạch dưới hoặc gạch nối. quorum từ 1 đến 10.000, mặc định 5 để thử tổ đội. Không đổi ngưỡng trong cùng một mùa đã có phiếu.
- Nhân vật sinh tồn đã qua hướng dẫn, chọn lớp, cấp 20 trở lên chọn một phe mỗi đời. Chọn ô trống, nhấp phải để xem, sau đó giữ Shift và nhấp phải cùng bục trong 200 tick. Khi đổi world hoặc thoát, xác nhận cũ mất hiệu lực.
- Bỏ phiếu cần cấp 50, toàn bộ bằng chứng nhiệm vụ, Guardian và ấn của đời hiện tại. Mỗi UUID bỏ một phiếu trong một mùa. Phe định hướng cốt truyện, người chơi có quyền quyết định độc lập. Đây là chính sách thử. Không trừ vật phẩm, xóa ấn hay đổi công thức.
- Khi đủ ngưỡng, phương án dẫn đầu duy nhất thắng. Hòa thì tiếp tục nhận phiếu tới khi có phương án dẫn đầu. Các lượt sau chỉ đọc kết quả. Lựa chọn mới không ghi đè phiếu cũ. Đổi mùa dùng mã mới. Chưa có lịch mùa sản xuất.
- Biên nhận nằm trong SQLite V4. Không dùng để chứng nhận định danh trực tuyến. Đọc lại toàn bộ phiếu của mùa để xác minh thứ tự và tính toàn vẹn có chi phí theo số phiếu. Chưa nghiệm thu tải.

## Phạm vi kiểm chứng

JAR `1155cc9ddd534273cbc201a59ff0adc9af33ad4ce6374c6b11b3188a59e0e887`. 265/265 tập trung, 1.693/1.693 hồi quy. Có kiểm tra lặp và đọc lại sau mở lại SQLite, sai đời, thay đổi ngưỡng, phân tách mùa. Paper 1.21.4 build 232 chạy trên bản sao cô lập. Bốn hồ sơ tổng hợp có đủ bảy ấn. Công cụ gọi trực tiếp dịch vụ nhật ký trên Paper. Một mùa theo cấu hình và ba mã mùa phụ do công cụ truyền vào, cùng ngưỡng 2. Cả bốn lần đều chưa chốt ở 1–1, chốt ở 2–1, từ chối phiếu thứ tư và phiếu lặp. Chỉ thêm 4 biên nhận phe và 12 phiếu. 1.316 biên nhận cũ và các bảng khác giữ nguyên. Dừng sạch.

Chưa đo nhấp bục, tin nhắn, phát thông báo hoặc giữ Shift bằng client. Chưa áp hiệu ứng mùa, quà danh vọng hay quyền lợi phe. Không dùng kết quả này làm bằng chứng nghiệm thu sản xuất. RELEASE HOLD.
