# M4 · Từ Valthera đến Aetherion với một thanh kiếm

## Townwalk95 · Săn đá sau khi nâng hụt

Trong mẫu Seraphim nam Warden của Townwalk94, hai lần nâng cách nhau 93 biên nhận săn. Mỗi lần rơi một viên ở lượt thứ 56 và 93 tính từ lần nâng hụt. Có 28 lượt hạ quái dưới cấp chịu hệ số 0,7. Cấu hình Valthera của hai bản 93 và 95 trùng khớp.

Nếu cố định danh sách 93 mục tiêu và cấp trong biên nhận rồi tính các lượt rơi độc lập, kỳ vọng là 5,073 viên. Xác suất **có dưới hai viên sau 93 lượt** là 4,1302%. Đây là phép đối chiếu có điều kiện trên chuỗi đã chọn sau khi biết kết quả. Không dùng làm tỷ lệ người chơi phải săn 93 lượt hoặc tỷ lệ thất bại khi nâng. Chưa có cơ sở điều chỉnh cân bằng.

Tái lập với Python và PyYAML trên fixture đã đóng và checkpoint của [Townwalk94](../../tools/m6/arrival94.py) bằng `python tools/m6/retry95.py <đường-dẫn-tới-SERAPHIM-MALE-WARDEN/fixture.db> src/main/resources/config`. [Công cụ](../../tools/m6/retry95.py) đọc SQLite ở chế độ chỉ đọc, lấy xác suất từng loài, hệ số chênh cấp và số lượng đá mỗi lần rơi. Tính riêng hai trạng thái không có đá và đúng một đá để tính cả tinh anh rơi hai viên.

Trong /ashen hunt, ô 23 và lệnh tra đá như `/ashen hunt stone_t1` hiển thị ước tính có ít nhất một viên trong 20 lượt. Dùng xác suất cả bãi chưa làm tròn p và công thức 1 − (1 − p)²⁰. Giả định solo, giữ cấp, mục tiêu độc lập theo tỷ lệ sinh của bãi, không tính sự kiện và mini boss. Không bảo đảm nhận đá hoặc đủ chi phí nâng. [Kiểm thử offline](stone95-offline.json) bao phủ bảy tầng và 50 cấp. Chưa kiểm hiển thị trên client.

## Townwalk94 · Từ hồ sơ trống đến T2 trên Core 93

[Dữ liệu từng tổ hợp](arrival94.json) · [Chọn nhân vật và rèn](../../tools/m6/Arrival94.java) · [Tập luyện](../../tools/m6/Training94.java) · [Đối chiếu độc lập](../../tools/m6/arrival94.py)

56/56 hành trình offline hoàn tất ba bước đầu ở Valthera. Mỗi tổ hợp 7 tộc × 2 giới tính × 4 lớp dùng một SQLite V4 riêng. Lấy classpath hồi quy của [Core 93](reputation93-offline.json), cấu hình và địa hình tại db21889. Mỗi hồ sơ bắt đầu trống, dùng CharacterManager chọn tộc và giới tính. Chọn lớp sớm bị từ chối. Kiểm quyền vào sân tập, đảo thứ tự đánh và né giữa các hồ sơ, chặn hoàn tất lặp, chọn lớp và kiểm quyền vào Dawnwatch. Không cấp quà rèn. Đóng và mở lại DB sau khi chọn lớp và sau bước 3.

| Lớp | Vũ khí | Hồ sơ | Lượt hạ trong mẫu | Tổng lần nâng |
|---|---|---:|---:|---:|
| Vanguard | Greatsword | 14 | 19–61 | 16 |
| Arcanist | Staff | 14 | 19–66 | 15 |
| Ranger | Longbow | 14 | 19–59 | 15 |
| Warden | Tower Mace | 14 | 19–112 | 17 |

1.391 lượt hạ mô phỏng, 56 lần rèn, 63 lần nâng gồm 7 lần hụt. Mỗi DB có đúng một vũ khí của nhân vật, đời 1, giữ instance qua nâng cấp. Đối chiếu revision, chi phí, ví nguyên liệu, vàng và hash nội dung biên nhận. Ba lần nhận thưởng nhiệm vụ mỗi hồ sơ. Tám biên nhận mục tiêu cùng loại giao dịch được kiểm theo mã trận và nội dung lượt hạ.

**Điểm cần xem khi cân bằng.** Seraphim nam Warden nâng hụt sau lượt 19, nhặt đá T1 ở lượt 75 và 112 rồi nâng thành công. Không suy ra Warden khó hơn hay tỷ lệ rơi từ một mẫu. Dùng chung hạt giống chọn quái, kết quả rơi và nâng cấp có ngẫu nhiên. Chưa thay đổi giá, tỷ lệ hoặc pity.

**Phạm vi.** Đầu vào đánh trúng, né, hạ quái và xác nhận giao đồ mô phỏng. Không đo thời gian di chuyển, chiến đấu thật, NPC, PDC hay client. Không tính là thử trực tiếp bảy tầng. Lượt a–c dừng ở tiền kiểm do classpath có trường trống và khác xuống dòng. Lượt d chạy đủ. Bộ đối chiếu ban đầu đếm nhầm các biên nhận mục tiêu là thưởng. Đã tách hai loại và đọc lại cùng 56 DB bằng `python -B tools/m6/arrival94.py --report-only d`. Không chạy lại RNG.

## QA71 · Nhận thưởng theo nhóm và nhận ấn riêng

[Số liệu theo tầng, từng biên nhận Guardian và SHA-256](duo-journey71.json) · [Kiểm tra lỗi ghi](COUNCIL.md)

Hai Vanguard tổng hợp bắt đầu cấp 1, đã hoàn tất hướng dẫn. Mỗi người rèn một kiếm rồi nâng cấp. Cả hai cùng tham gia bảy trận Guardian. Mỗi trận gửi danh sách người thắng một lần và gửi lại theo thứ tự ngược. Lần sau trả đúng hai mã biên nhận cũ. Sau khi A nhận ấn, B vẫn cần tự nhận ấn để mở đường tiếp theo. Đóng và mở lại SQLite sau mỗi tầng.

| Tầng | Lượt săn chia XP | XP từ Guardian mỗi người | Vàng Guardian A / B |
|---|---:|---:|---:|
| Valthera | 615 | 1.375 | 509 / 651 |
| Sylvaris | 2.457 | 1.980 | 840 / 612 |
| Khazrund | 3.337 | 2.915 | 1.184 / 1.091 |
| Drak’Gor | 3.867 | 4.180 | 1.405 / 1.849 |
| Noctharis | 3.944 | 6.105 | 2.299 / 2.373 |
| Draconis | 4.423 | 8.800 | 3.226 / 3.745 |
| Aetherion | 2.383 | 0 | 5.477 / 4.017 |

Trước Guardian cuối cả hai đã đạt trần cấp 50. Tổng 42.442 giao dịch, gồm 21.026 biên nhận XP chia đội. Kiểm tra lại XP, vàng, vật liệu, chi phí rèn, nâng cấp, 35 bước nhiệm vụ và bảy ấn mỗi người. A còn 536.542 vàng, kiếm revision 10. B còn 554.094 vàng, kiếm revision 16. Cả hai giữ đúng instance đời 1, T7 và 140/140. Đây là số liệu của một lượt có RNG.

Tái hiện với tên lượt mới bằng `python -B tools/m4/seal_journey.py team --duo71` rồi `python -B tools/m4/audit_duo_climb.py team --duo71`. Cần cache QA71 và mã nguồn tương ứng. Trình chạy tạo bản sao DuoClimb trong thư mục tạm của lượt để đổi lời gọi ghi thưởng. Bản QA64 cũ giữ nguyên. Đã đối chiếu lại bảy bản lưu QA64, kết quả nghiệp vụ khớp báo cáo trước.

Giới hạn gồm vị trí và đóng góp mô phỏng, phản hồi giao vật phẩm giả lập, chưa có sát thương nhận, chết hay chi phí sửa đồ. Không dùng số lượt săn này để kết luận thời lượng chơi, cân bằng kinh tế hay kết quả hai client.

## JAR 64 · Hai nhân vật chung đội, hai tiến trình riêng

[Hành trình](probe/DuoClimb.java) · [Đối soát độc lập](../../tools/m4/audit_duo_climb.py) · [Số liệu và SHA-256](duo-journey64.json)

Hai Vanguard mới cùng dùng một SQLite V4 tạm. Cả hai bắt đầu cấp 1, đã xong hướng dẫn, không có vàng, đá hoặc vũ khí. Khi cả hai cùng cần săn, lượt kết liễu luân phiên. Mỗi người tự trả chi phí rèn và nâng tier. Sau mỗi Guardian, cả hai phải có biên nhận cá nhân cùng mã trận. Khi A nhận ấn trước, B vẫn bị khóa mục tiếp theo. Chỉ sau khi B tự nhận ấn, cả hai mới được đi tiếp. Mở lại DB sau từng tầng và so ví, kiếm và quyền đi tiếp của cả hai.

| Tầng | Trận săn có chia XP | HP Guardian hai người | Cấp A/B | Vàng A/B | Revision kiếm A/B |
|---|---:|---:|---:|---:|---:|
| 1 | 615 | 8778 | 8/8 | 5979/5785 | 1/2 |
| 2 | 2463 | 13857 | 16/16 | 30909/32321 | 2/3 |
| 3 | 3341 | 21882 | 23/23 | 79522/75572 | 6/4 |
| 4 | 3879 | 34610 | 30/30 | 158162/144044 | 9/5 |
| 5 | 3956 | 54674 | 37/37 | 263248/241637 | 14/6 |
| 6 | 4495 | 86463 | 45/45 | 410074/358208 | 23/10 |
| 7 | 2378 | 136561 | 50/50 | 547152/495013 | 23/10 |

Tổng 42.651 biên nhận. Mỗi khoản XP đồng đội được ghép với phần thưởng của đúng người kết liễu theo mã trận, giao dịch nguồn, UUID và đời nhân vật. A nhận 9.616 khoản chia, tổng 513.809 XP. B nhận 11.511 khoản chia, tổng 624.199 XP. Đây chỉ là phần XP được chia. Đối soát tính lại cả XP cá nhân, giới hạn cấp, vàng, nguyên liệu, pity, tier và revision từ sổ giao dịch. Cả hai giữ kiếm ban đầu ở T7, độ bền 140/140.

**Giới hạn.** Mô phỏng danh sách đội, vị trí cùng điểm trong bãi, sát thương và phản hồi giao vật phẩm. Mỗi nhân vật gây khoảng nửa HP Guardian. Không kiểm đường truyền Paper, điều khiển client, đồng đội ở xa, sát thương nhận, chết hoặc chi phí sửa đồ. Hai nhân vật thử này độc lập với Scale04A/B. Không thay đổi QA61K.

Chạy từ worktree có bản dựng 64 và cache Java 21 bằng `python -X utf8 -B tools/m4/seal_journey.py <mã_mới> --duo64`. Sau khi đóng DB, dùng `python -X utf8 -B tools/m4/audit_duo_climb.py <mã_mới>`. Mẫu đã lưu là `pair1`. RNG tự nhiên có thể cho kết quả khác.

## JAR 64 · Đối chiếu ví cá nhân và Ấn Tầng

[Kết quả và SHA-256](wallet-journey64.json) · [Chạy hành trình](../../tools/m4/seal_journey.py) · [Kiểm tra độc lập](../../tools/m4/audit_seal_journey.py)

Một Human Vanguard thử bắt đầu cấp 1, đã chọn lớp và xong hướng dẫn, chưa có vàng, vật liệu hay kiếm. Mỗi tầng kiểm tra quyền đi tiếp khi đã thắng Guardian nhưng chưa nhận ấn, sau đó nhận ấn, gặp lại NPC và mở lại DB. Trước khi nhận ấn, điểm tiếp theo còn khóa. Sau khi nhận, mục tiếp theo được mở và không vượt thêm một tầng. Tầng 7 mở quyền tới điểm cuối. Đây là kết quả dịch vụ Core, chưa đo dịch chuyển thực tế.

| Tầng | Cấp ra | Lượt hạ mô phỏng | Ngưỡng đóng góp HP | Số lần nâng | Bậc kiếm | Revision | Vàng còn |
|---|---:|---:|---:|---:|---:|---:|---:|
| 1 | 8 | 310 | 54 | 1 | T2 | 1 | 6086 |
| 2 | 16 | 1262 | 84 | 1 | T3 | 2 | 31781 |
| 3 | 23 | 1647 | 133 | 4 | T4 | 6 | 76110 |
| 4 | 30 | 1923 | 210 | 6 | T5 | 12 | 143976 |
| 5 | 37 | 1936 | 332 | 2 | T6 | 14 | 247906 |
| 6 | 45 | 2207 | 525 | 1 | T7 | 15 | 411833 |
| 7 | 50 | 1202 | 828 | 0 | T7 | 15 | 548827 |

Sổ ghi 10.487 lượt hạ, 35 bước nhiệm vụ và 10.677 biên nhận tất cả. Cùng một instance kiếm qua 15 lần nâng, gồm 9 lần hụt. Đối soát 14 bản lưu SQLite trước và sau bước 5 từng tầng. Không thấy thưởng lặp khi đọc lại kết quả Guardian và gặp lại NPC. Tổng thu 573.777 vàng, chi 24.950 cho kiếm, còn 548.827. Không suy ra cân bằng kinh tế từ mẫu này vì chưa tính bộ giáp, sửa đồ hay chết.

Mục tiêu và đòn kết liễu được mô phỏng. Ngưỡng đóng góp solo là 1% HP làm tròn lên. Xác nhận nhận kiếm qua callback thử. Không dùng Paper, client hoặc dữ liệu người chơi. Lượt đầu lỗi in ký tự trên Windows. Số liệu trên chỉ lấy từ lượt UTF-8 riêng `wallet` có mã thoát 0.

Từ worktree có JAR 64 và cache phụ thuộc, chạy `python -X utf8 -B tools/m4/seal_journey.py <mã_mới> --qa64` rồi `python -X utf8 -B tools/m4/audit_seal_journey.py <mã_mới> --qa64`. Mã chỉ gồm chữ và số, không dùng lại thư mục đã có. RNG nâng cấp và loot có thể cho số liệu khác.

[Mở rộng · Bốn lớp rèn đủ 12 vũ khí](ARSENAL.md) · Phép thử riêng qua bảy tầng, bổ sung tám công thức ngoài nhóm khởi đầu.

[Thiết kế bãi theo cấp](TERRAIN_V4.md) · [Bảng 56 trường hợp](tower-journey.tsv) · [Mô phỏng](../../tools/m4/TowerJourney.java) · [Kiểm tra](../../tools/m4/tower_journey.py)

## Vũ khí đầu tiên tại Valthera

**Lộ trình cho người chơi.** Nhận nhiệm vụ trước khi săn. Hạ đủ tám mục tiêu và gom đủ vật liệu rồi giao bước 2 trước khi tiêu nguyên liệu tại Lò Rèn. Rèn T1 theo lớp. Dùng hai đá T1 và 200 vàng cho mỗi lần thử nâng T2. Nếu nâng hụt, giữ vũ khí vừa rèn, kiểm tra số thiếu trong `/ashen quest` và săn thêm. Khi đã lên T2, gặp Thợ Rèn để xác nhận bước 3.

| Lớp | Vũ khí | Giá rèn | Lượt hạ tới T1 | Vàng trước rèn | Tổng lượt hạ tới T2 |
|---|---|---:|---:|---:|---:|
| Vanguard | Greatsword | 150 | 10–21 | 570–688 | 10–69 |
| Arcanist | Staff | 160 | 15–32 | 612–826 | 15–32 |
| Ranger | Longbow | 155 | 15–33 | 636–833 | 15–71 |
| Warden | Tower Mace | 165 | 11–38 | 616–858 | 11–38 |

Mỗi dòng là khoảng quan sát của bảy hồ sơ riêng, mỗi tộc một hồ sơ. Không dùng để xếp hạng hoặc dự đoán tỷ lệ thành công. Tất cả bắt đầu cấp 1, đã đặt cờ hướng dẫn và lớp, 0 XP, 0 vàng, ví trống. Bước 1 cấp 150 vàng, bước 2 cấp 300 vàng và hai đá T1. Vàng săn tính riêng. 28/28 đủ rèn ngay sau bước 2, không bù tài nguyên. Greatsword cần 4/2 nguyên liệu, ba món khác cần 3/2. Không khảo sát tám công thức khác.

**Đối chiếu.** 767 lượt hạ tổng hợp, 1.138 dòng ledger, 28 lượt rèn, 35 lượt nâng (28 thành công, 7 thất bại). 22 nhân vật lên T2 ở lượt đầu. Sáu nhân vật săn thêm 8–48 lượt. Dwarf Arcanist nâng hụt hai lần trước khi thành công. Sau khi đóng và mở lại SQLite ở T1 và T2, cả 28 hồ sơ có đúng một instance cùng chủ, đời 1, revision theo số lần nâng. Bước 3 yêu cầu T2. Lượt thăm dò 01 dừng do công cụ kỳ vọng T1 được tính. Đã giữ log lỗi và sửa riêng kỳ vọng của phép đo ở lượt 02.

[28 hồ sơ và SHA-256](first-forge.json) · [Mã thử](probe/FirstForgeJourney.java) · [Trình chạy](../../tools/m4/first_forge.py) · [Đối chiếu](../../tools/m4/first_forge_report.py). Bản biên dịch `m4_townwalk07`, log và SQLite tại `.runtime_sandbox/m4_townwalk07/first-forge-02/`. Dùng dịch vụ Core, chọn quái và ghi lượt hạ tổng hợp, xác nhận giao vào túi mô phỏng. Không kiểm tra combat, stack vật lý, tương tác GUI hay thời gian chơi thực. Không thay đổi công thức hoặc phê duyệt giá.

## Một hành trình qua dịch vụ Core và SQLite V4

[Sổ thu chi](climb-sqlite.json) · [Đối chiếu sau restart Paper](climb-paper.json) · [Kịch bản](probe/ClimbFixture.java) · [Đối chiếu SQLite](../../tools/m4/audit_climb.py) · [Kiểm tra Paper](../../tools/m4/audit_climb_paper.py)

Mẫu riêng trên JAR `067C1AE4B924E8F20ADF77C7CA40A8F56077275E28A740DB2EEBCB575C6061F8`. Khởi đầu Human Vanguard cấp 1, đã chọn class và hoàn thành cờ hướng dẫn. Không có vàng, XP, vật liệu hoặc trang bị. Dùng dịch vụ Core, không cấp thêm số dư hoặc đá. Mỗi lần sang tầng, xác minh quyền truy cập qua sổ nhiệm vụ. Đóng và mở lại SQLite sau mỗi tầng. Bãi chọn ngẫu nhiên trong nhóm phù hợp cấp và mục tiêu. Trong mẫu này người chơi không cần quay về tầng cũ để rèn.

| Tầng | Lượt hạ tới mốc rèn | Lượt hạ tới chìa | Tổng lượt hạ | Cấp ra | Lượt nâng | Bậc kiếm | Vàng còn |
|---|---:|---:|---:|---:|---:|---|---:|
| Valthera | 20 | 63 | 310 | 8 | 1 | T2 | 5.960 |
| Sylvaris | 35 | 133 | 1.262 | 16 | 1 | T3 | 32.032 |
| Khazrund | 22 | 67 | 1.647 | 23 | 1 | T4 | 79.226 |
| Drak’gor | 70 | 182 | 1.929 | 30 | 2 | T5 | 152.646 |
| Noctharis | 303 | 375 | 1.938 | 37 | 4 | T6 | 250.296 |
| Draconis | 690 | 769 | 2.193 | 45 | 4 | T7 | 395.983 |
| Aetherion | 41 | 403 | 1.206 | 50 | 0 | T7 | 533.369 |

Các mốc đếm từ đầu từng tầng. Tổng cộng 10.485 lượt hạ. Kiếm Greatsword duy nhất có 13 lần nâng, 6 thành công, 7 thất bại, revision 13. Kiểm lại 10.673 dòng giao dịch theo thứ tự ghi. Vàng thu 573.919, chi 40.550, còn 533.369. Ví, XP, cấp, bậc, revision, chủ, đời 1, dấu ấn và chuỗi 35 phần thưởng khớp từng bản lưu. Tầng 6 cần thêm 1.424 lần hạ sau khi lấy chìa, gồm cả Guardian. Không dùng một mẫu để kết luận cân bằng hoặc thay đổi giá.

Hai lượt Paper 1.21.4 build 232 trên bản sao cuối xác nhận cổng Eternal khả dụng, 7 lần thắng Guardian đầu khớp mã giao dịch và sổ đủ quyền tới Eternal Nexus. So sánh đủ 16 bảng với đầu vào, không đổi dữ liệu. Cả hai lượt dừng sạch. Lỗi lấy khóa Yggdrasil trong sandbox offline ghi trong JSON.

Giới hạn. Lượt hạ và chiến thắng giả lập, nhận kiếm qua hàm xác nhận thử. Không đo thời gian chờ sinh quái, đánh thật, tử vong, sửa đồ, mua bán, giáp hoặc tổ đội. Paper chỉ đọc hồ sơ cuối. Chưa thử di chuyển qua cổng hay inventory trên client. RELEASE HOLD.

## Quyết định thiết kế đề xuất

Giữ các cặp bãi 1–2, 3–4, 5–6. Đặt chỉ dẫn về lò rèn ngay khi người chơi đã giao đủ nguyên liệu ở bước 2. Sau khi rèn xong, ưu tiên bãi có đúng tinh anh được yêu cầu rồi chỉ tới một trong bốn sân mini boss. Nếu đi săn trước khi nhận bước 4, người chơi vẫn nhận chiến lợi phẩm nhưng phải săn lại để lấy chìa khóa. Không bắt người chơi cấp thấp hạ mini boss để mua được lần nâng đầu.

Với XP hiện tại, chưa có lý do tăng đồng loạt tỷ lệ rơi đá cho mục tiêu một vũ khí. Ở Draconis, ghép đá dư từ Noctharis đưa trung vị mốc rèn T7 từ lượt hạ thứ 810 về 291. Người chơi vẫn phải săn tới khoảng lượt 2.230 mới đủ cấp. Nên đo thời gian đánh thực tế ở bãi sâu trước khi điều chỉnh XP. Chưa áp dụng thay đổi cân bằng.

## Kết quả theo tầng

Số lượt hạ trung vị trong từng tầng, tính cả Guardian. Mốc rèn là số lượt kể từ lúc vào tầng tới khi qua bước 3. Tầng 7 chỉ kiểm tra T7 đã có. Từng cột trung vị lấy riêng, không cộng các trung vị làm tổng tuyến.

| Tầng | Cấp đích | Mốc rèn cơ bản | Mốc rèn có ghép đá | Tổng cơ bản | Tổng có ghép đá |
|---|---:|---:|---:|---:|---:|
| Valthera | 8 | 18 | 18 | 319 | 319 |
| Sylvaris | 16 | 80 | 22 | 1.244 | 1.245 |
| Khazrund | 23 | 126 | 25 | 1.663 | 1.663 |
| Drak’Gor | 30 | 224 | 30 | 1.946 | 1.946 |
| Noctharis | 37 | 68 | 32 | 1.973 | 1.974 |
| Draconis | 45 | 810 | 291 | 2.227 | 2.233 |
| Aetherion | 50 | 41 | 41 | 1.185 | 1.184 |

## Nếu đẩy nhanh XP

Chỉ trong mô phỏng, budget 80 đặt sàn XP mỗi lần hạ quái thường hoặc tinh anh bằng XP cần lên cấp chia 80 làm tròn lên, tới cấp đích của tầng. Mini boss và Guardian vẫn giữ XP gốc. Budget 0 dùng hoàn toàn XP gốc.

| Cách chơi | Tổng tuyến XP gốc P50 / P90 | Tổng tuyến XP nhanh P50 / P90 | Draconis XP nhanh P50 / P90 | Rèn trễ / nhận chìa trễ trong 200 lượt Draconis XP nhanh |
|---|---:|---:|---:|---:|
| 0 · Chỉ săn theo nhiệm vụ và cấp | 10.553 / 10.623 | 3.745 / 4.543 | 910 / 1.811 | 121 / 141 |
| 1 · Ghép đá khi thiếu | 10.557 / 10.645 | 3.629 / 4.323 | 761 / 1.598 | 102 / 111 |
| 2 · Ghép và săn mini boss từ bước rèn | 10.489 / 10.573 | 3.480 / 3.526 | 614 / 666 | 7 / 48 |
| 3 · Ghép và chỉ săn thêm khi đạt cấp bãi sâu | 10.557 / 10.645 | 3.545 / 3.765 | 704 / 975 | 96 / 111 |

Trễ nghĩa là hoàn thành sau lần đầu đạt cấp đích. Hai nhóm có thể trùng nhau. Khi tăng XP, phương án 3 giảm số quái ở P90 Draconis nhưng vẫn có 96/200 hành trình rèn sau cấp 45. Phương án 2 phụ thuộc vào khả năng thắng mini boss sớm, chỉ dùng để so sánh. Mỗi 40 lượt săn ở bước rèn đủ điều kiện, thử thêm một mini boss. Không giả định có thể gọi ngay boss trong game. Thời gian chờ sân, tranh quái và thời gian di chuyển chưa đo.

## Phạm vi bằng chứng

- Chạy từ gốc worktree bằng `python -B tools/m4/tower_journey.py`. JAR m4_compass khóa SHA-256 `2ddac7e1c617e94b1b9efa9675dabde8d55c07da95af8a6eb8ace731a55e78df`. Dùng cấu hình trong bản đóng gói và [preset V4](terrain-v4). Hai lần chạy độc lập trùng SHA-256 dữ liệu thô chuẩn hóa xuống dòng LF `bf7346e6e96581571aa59625855f29c715af5dffa2d0f2a96efe442c049b2b6b`.
- 200 mẫu cho mỗi tổ hợp, 1.600 hành trình, 11.200 lượt qua tầng. Cùng chuỗi thành bại nâng cấp giữa các phương án. Cấp 1, ví và XP ban đầu bằng 0. Mang tiếp cấp, XP, vàng, vật liệu, đá và bậc kiếm. Dùng giá rèn Greatsword, pity, tỷ lệ ghép 5:1 và phí 100 vàng mỗi viên. Chỉ ghép từ bậc liền trước khi đủ bù phần thiếu và trả phí nâng. Bảng ghi tổng số viên ghép và số mini boss phụ trên 200 mẫu.
- Dùng ValtheraQuests.evaluate cho 35 bước. Xóa đếm sau từng bước theo phạm vi ValtheraJournal.countKill. Kiểm vật liệu trước khi chế tạo, chọn bãi gần cấp nhất có đúng loài khi cần, vẫn quay xác suất quái của bãi. Đủ cấp và chìa mới hạ Guardian. Kiểm seal và relic qua unlocksNext.
- Mô phỏng độc lập các khoản thu chi theo cấu hình, giả định hạ được mục tiêu, vật phẩm và giao dịch hợp lệ. Chưa đo kiểm chứng sổ giao dịch, NPC, cổng, nhịp sinh thực tế, tử vong, sửa đồ, tổ đội, sự kiện hoặc chi phí nâng đủ bộ giáp. Không có lượt Paper hay client mới. RELEASE HOLD.
