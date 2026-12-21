# M4 · Tra bãi theo tiến độ nhiệm vụ V4

## Dẫn đường theo nhiệm vụ

Ở một trong bảy tầng, đóng bảng đang mở và gõ `/ashen quest guide` khi ngoài giao tranh. Nếu vừa dùng `/ashen quest`, chờ hai giây. Sau khi hoàn thành một bước, gõ lại để lấy đích mới. Lệnh không nhận thưởng, trả nhiệm vụ hay tự dịch chuyển.

| Tiến độ | Đích dẫn đường |
|---|---|
| Bắt đầu | NPC giao nhiệm vụ |
| Đang săn | Bãi có quái đúng mục tiêu, ưu tiên khoảng cấp phù hợp |
| Đã đủ lượt hạ, thiếu vật liệu | Bãi đầu tiên trong danh sách nguồn vật liệu còn thiếu |
| Đủ lượt hạ và vật liệu | NPC trả nhiệm vụ |
| Thiếu đá nâng có thông tin chi phí hợp lệ | Bãi tìm đá của tầng |
| Đã xác minh mốc rèn | Thợ rèn |
| Đang săn mini boss | Sân có thông tin xác minh, ưu tiên thời gian chờ ngắn rồi khoảng cách |
| Đủ điều kiện nhận chìa khóa hoặc ấn | Người giữ cổng |
| Chưa hạ Guardian sau khi nhận chìa khóa | Điểm đăng ký Guardian |

Nếu chưa xác định được đích, đọc nội dung sổ và tra `/ashen hunt`. Khi đã mở lối đi, dùng `/ashen tower` để về Nexus. Tại Eternal Nexus, sổ tiếp tục hiển thị thông tin Hội đồng. Đích được tính lại trong lượt đọc sổ, kiểm phiên, đời nhân vật, quyền, cấp và thế giới trước khi hiển thị. Lệnh chỉ hướng không thay đổi điều kiện nhiệm vụ.

Townwalk35 · [Kết quả và SHA-256](../m5/summit05/objective-columns.json) · [Phép đo](../../tools/m5/ObjectiveProbe.java) · [Đối chiếu địa hình](../../tools/m5/audit_objectives.py). Offline 263/263 tập trung, 1.966/1.966 hồi quy. Trên Paper, dùng bảng dẫn đường của Core với tiến độ và vị trí mô phỏng. Bảy điểm xuất phát mỗi tầng gồm tâm thành và sáu tâm bãi. Bốn tình huống gồm nhận nhiệm vụ, trả bước 2, trả bước 3 và nhận chìa khóa. Cả 196 tuyến đến đúng NPC, tránh cổng về và khớp địa hình đã lưu. Nhật ký tại `.runtime_sandbox/m4_townwalk35/summit-quests01/fit.log`. Chưa kiểm nhập lệnh từ client, đường đi bằng điều khiển thật hay nhấp NPC. Phép đo này không bao gồm chiến đấu và không chứng nhận tải.

## Tra lại thưởng chính tuyến

Dùng `/ashen quest rewards` khi ngoài giao tranh để xem số bước đã nhận và tổng vàng thưởng ở từng tầng. Thêm số tầng, chẳng hạn `/ashen quest rewards 7`, để xem vàng, đá, chìa khóa, ấn và thánh tích của từng bước. Tổng thưởng vẫn giữ nguyên khi tiêu vàng. Phần thưởng hạ Guardian được tra riêng bằng `/ashen quest boss`.

NPC và sổ dùng [cùng cách hiển thị](../../src/main/java/com/ashenrealms/rpg/listeners/QuestRewards.java). Lần tra sổ kiểm biên nhận theo UUID, đời nhân vật, thứ tự bước, trạng thái giao và nội dung thưởng. Nếu bằng chứng không khớp, cần đối soát. Lệnh không cấp lại thưởng. Phản hồi từ NPC và ví Elena kiểm lại lượt ghé hiện tại để tránh hiển thị kết quả cũ sau khi chuyển thế giới.

**Townwalk33** · [256/256 tập trung và 1.964/1.964 hồi quy](../m5/summit05/quest-rewards.json), không bỏ qua. [SQLite cô lập](../../src/test/java/com/ashenrealms/rpg/database/QuestRewardsLedgerTest.java) kiểm 35 bước, đọc lại sau khi mở lại DB và từ chối sai đời. [Paper 1.21.4](../../tools/m5/QuestRewardsProbe.java) dùng bản sao chamber3 trong Summit V5. Mỗi hồ sơ trong bảy hồ sơ tổng hợp tra một bảng tổng và bảy bảng chi tiết. [Đối chiếu trực tiếp](../../tools/m5/audit_rewards.py) khớp 245 bước, 49 tổng vàng, 16 bảng nguyên trạng sau khi dừng. Ví dụ bước 5 Aetherion ghi 5.250 vàng, Celestial Sigil và Ấn Aetherion. Đã khôi phục DB và JAR sandbox. Log `.runtime_sandbox/m4_townwalk33/summit-rewards01/fit.log`. Phép đo gọi dịch vụ, chưa đo nhập lệnh, tin nhắn trên client hay đổi thế giới khi NPC đang trả lời.

## Tìm đá theo bậc

Xem phần nâng bậc trong Lò Rèn. Khi chọn món T1–T6, dòng **Tìm bãi** ghi lệnh theo loại đá cần cho lần nâng kế tiếp. Đóng bảng rồi gõ lệnh khi nhân vật đã sẵn sàng và ngoài giao tranh. T7 đã tối đa nên không có dòng này.

| Đang nâng | Lệnh | Nơi săn |
|---|---|---|
| T1 → T2 | `/ashen hunt stone_t1` | Valthera |
| T2 → T3 | `/ashen hunt stone_t2` | Sylvaris |
| T3 → T4 | `/ashen hunt stone_t3` | Khazrund |
| T4 → T5 | `/ashen hunt stone_t4` | Drak’Gor |
| T5 → T6 | `/ashen hunt stone_t5` | Noctharis |
| T6 → T7 | `/ashen hunt stone_t6` | Draconis hoặc Aetherion |

Trong tầng phù hợp, lệnh chọn cùng bãi với viên đá tím của `/ashen hunt`. Tỉ lệ là xác suất nhận ít nhất một viên từ một lượt hạ solo theo cơ cấu quái trong bãi, trước sự kiện. Tại bãi, chỉ dẫn trỏ vào tâm. [So sánh lựa chọn mini boss](REFORGE.md) bằng bốn rìu vàng.

Ở Nexus, dùng `/ashen tower` để xem cổng đã mở hoặc `/ah find stone_t3` để so giá đá T3. Lệnh tìm đá không mua, ghép, cấp vật phẩm hoặc mở khóa tầng.

[Sao Guardian](../m5/summit05/README.md#chọn-sao-guardian-từ-xa) trong `/ashen hunt` có thể dẫn từ bãi săn và điểm chờ mini boss về thành rồi tới ô đăng ký bằng một lượt chọn.

### Phạm vi kiểm tra đường tìm đá

Townwalk23 đạt 82/82 kiểm thử tập trung và 1.933/1.933 hồi quy offline. [StoneHuntTest](../../src/test/java/com/ashenrealms/rpg/gui/StoneHuntTest.java) đối chiếu bậc, bãi, tỉ lệ và tuyến từ thành. [Kiểm đầu vào](../../tools/m4/stone_hints.py) so 669 tệp nguồn và pom với bản thử.

[Paper 1.21.4 V4](stone-hints-paper.json) · [Probe](probe/StoneTrailProbe.java) · [Lượt chạy](../../tools/m4/stone_live.py) · [Đối chiếu](../../tools/m4/audit_stone_live.py). Kiểm 7 bản xem trước nâng kiếm bằng đối tượng tạm trong bộ nhớ. 350 tổ hợp tầng và cấp, mỗi tổ hợp tạo bảng hai lần với trạng thái sân giả lập khác nhau. Tỉ lệ ở ô 23 khớp dữ liệu hướng dẫn và tạo được tuyến từ thành. 2.800 ô mini boss giữ đúng bậc và trạng thái. Không có client, chưa kiểm nhập lệnh, Tab, hiển thị chat, di chuyển thực tế hay giao dịch nâng cấp. Dừng sạch, DB sandbox trùng SHA-256 ban đầu. Lỗi tải khóa Yggdrasil khi chặn Internet, không thử xác thực trực tuyến. RELEASE HOLD.

## Tìm nguyên liệu theo công thức

Gõ `/ashen blacksmith cost` để xem công thức vũ khí khởi đầu của lớp hoặc thêm mã trang bị. Nhấn **Tìm bãi** cạnh nguyên liệu còn thiếu. Tại Nexus, **So giá** mở đúng nhóm hàng trên Chợ Nexus. Các nút này không mua, rèn hoặc giữ chỗ nguyên liệu.

Trong tầng nguồn, gõ `/ashen hunt mat_floor_02` hoặc dùng Tab chọn mã. Ví dụ người cấp 1 ở thành Valthera được chỉ tới Moss Crawler cấp 1–3 tại Rừng thông. Tỉ lệ cơ bản của mẫu là 22% mỗi lần hạ loài đó. Tùy cấp và vị trí, bãi đề xuất có thể thay đổi. Chọn lại cùng bãi trong menu săn để tắt dẫn đường.

Đang ở tầng khác thì lệnh báo tầng cần đến. Tại Nexus dùng `/ashen tower` để tìm cổng. Qua cổng rồi tra lại. Chỉ dẫn không tự dịch chuyển hoặc mở khóa tầng. Dùng **Tìm đá** trong bảng săn cho đá nâng cấp.

[Bảng 14 nguyên liệu](FORGE_SOURCES.md) · [Mã kiểm](../../tools/m4/forge_sources.py). Bản m4_townwalk20 dùng khoảng cấp toàn loài, dẫn đến 700/700 dòng sai dải cấp trong khảo sát. Bản m4_townwalk21 dùng dải cấp của bãi, 700/700 đúng khi kiểm cấp 1–50 từ tâm thành. Hai lượt xuất trùng SHA-256 `4d42a242275f576a34e0b8004a2ea771e039b9b6100ea43c61ffa00db3f3be0c`. Kiểm thêm 84 tổ hợp sai tầng. 73/73 tập trung và 1.931/1.931 hồi quy ngoại tuyến. Chưa kiểm luồng nhấp chat trong client.

### Đối chiếu đường săn và ví chợ trên Paper

[Kết quả Paper](forge-route-paper.json) · [Mã thử](probe/ForgeRouteProbe.java) · [Đối chiếu](../../tools/m4/audit_supply_live.py) · [Đường V5](forge-walk-v5.json) · [Đọc region](../../tools/m4/forge_walk.py)

Paper 1.21.4-232, JAR `815f688a5b451b942d55eed92a96c8809cb32d98f1a04a2d1fbe0905b921a4d0`, SQLite V4 trên bản sao. Dữ liệu từ tâm thành mỗi tầng cho 14 mã × 50 cấp, 24 cổng bãi khác nhau. Đã loại 84 cặp sai tầng ở cấp đầu tầng. Các điểm X/Z mô phỏng cách nhau tối đa nửa khối. Đọc nền và khoảng trống tại 20.303 mẫu trên bản đồ V4. Không có mẫu báo thiếu nền hay vướng. Đây là mẫu cột khối dọc tuyến, chưa đo va chạm toàn thân.

Kiểm V5 riêng bằng cách đọc region của chín thế giới đã lưu, chỉ khảo sát đường săn ở bảy tầng. Tìm được lối đi khứ hồi qua cổng tới tâm bãi cho cả 24 đích. Độ dài một chiều cộng gộp 15.289 bước ngang, có đoạn trùng. Không giả định đường đi từng khối giống hệt dãy vị trí mô phỏng.

| Tầng | Đích từ thành | Khoảng bước tới tâm bãi |
|---|---:|---:|
| Valthera | 6 | 306–1.058 |
| Sylvaris | 3 | 296–837 |
| Khazrund | 3 | 266–922 |
| Drak’Gor | 3 | 320–970 |
| Noctharis | 3 | 276–972 |
| Draconis | 3 | 322–1.295 |
| Aetherion | 3 | 271–1.095 |

Đọc ví năm phiên tổng hợp sau giao dịch. Người bán còn 150 vàng và 1 đá, người mua giữ 8 đá, 1 đá trong kho bang không hiện trong ví cá nhân. Đối chiếu 16 bảng, bỏ qua riêng thời điểm cập nhật hồ sơ có kiểm tra không lùi. Đã khôi phục JAR và SQLite của sandbox trước và so lại SHA-256.

Lượt 01 dừng ở WAIT vì gọi bộ dẫn sau 5 tick. Lượt 02 dùng đúng nhịp 10 tick. Công cụ đo mới ban đầu ghi đè tệp QA cùng tên. Đã khôi phục `SupplyProbe.java` theo SHA-256 trong [hồ sơ cũ](supply-paper.json), giữ bản đã chạy ở `m4_townwalk21/paper-02` và đổi tên lớp mới thành ForgeRouteProbe. Chưa kiểm client, lệnh chat thực, xác suất rơi thực tế hay tải nhiều người.

## Trước khi qua cổng

Sau khi nhận ấn tầng 1–6, mở `/ashen quest`. Khi xác minh trang bị xong, sổ so ví đá với chi phí **một lần thử cho mỗi món** cần bậc đó. Món thấp hơn còn phải nâng qua các bậc trước. Đây là gợi ý tự nguyện, không khóa cổng, không giữ đá và không bảo đảm nâng thành công. Tầng 7 không có đá T7 cần dự trữ.

[56 đối chiếu ngoại tuyến](departure-samples.json) trên bản sao hồ sơ Human của Vanguard, Arcanist, Ranger và Warden trước và sau khi hoàn tất T7. Có 6 lời nhắc thiếu đá và 2 lời nhắc đã đủ. 48 trường hợp không hiện lời nhắc, gồm toàn bộ 28 lượt sau khi hoàn tất. Ví dụ Vanguard có 3/12 đá T5, thiếu 9 cho hai món, một món vẫn cần lên T5 trước. Nội dung SQLite không đổi sau khi đọc.

[63/63 tập trung và 1.910/1.910 hồi quy](departure-offline.json). Công cụ `tools/m4/departure.py` đọc các ô đã lưu, không mô phỏng xác minh túi trên Paper. Lượt 01 lỗi giải mã stdout Windows, lượt 02 xuất UTF-8 và kiểm đủ 56 trường hợp. Chưa kiểm chat và tương tác NPC bằng client.

## Trước khi ghép đá

Trong `/ashen blacksmith` → **Ghép đá 5:1**, chọn bậc nguồn rồi xem nút Dung Hợp Đá. Lò Rèn hiển thị số dư hai bậc, lượng đá cần giữ cho một lần thử nâng từng món đang có hiệu lực và số đá sẽ thiếu sau khi ghép. Nếu thiếu phí hoặc chưa đủ năm viên, nút báo khoản thiếu. Mốc này không tính lần nâng hụt tiếp theo, món hỏng, đồ dự phòng hoặc trang bị chưa xác minh. Cảnh báo không khóa ví, tự ghép hay thay đổi quyền giao dịch.

Ví dụ đã đọc từ ItemStack trên Paper với hai món T5 và 16 đá T5. Nâng mỗi món một lần cần tổng 12 viên. Nếu ghép năm viên thì còn 11, thiếu một. Đến Noctharis rồi dùng `/ashen hunt` để tra bãi T5. Với đá T6, nút vẫn nhắc rằng T7 chưa dùng để nâng trang bị.

Đọc số dư ngoài luồng chính theo UUID và generation. Khi người chơi đổi lựa chọn, đổi tab hoặc bắt đầu giao dịch, bỏ kết quả cũ. Chỉ hiển thị cho đúng phiên, nhân vật và bảng đang mở. Nếu không có số dư hợp lệ, không đoán bằng 0.

[Offline 51/51 và hồi quy 1.908/1.908](../m5/arrival01/fusion-offline.json) · [48 mẫu Paper](../m5/arrival01/fusion-paper.json) · [Công cụ đo](../../tools/m5/FusionProbe.java). Sáu bậc nguồn × hai kiểu dựng biểu tượng × bốn số dư. Dùng kho và ItemMeta thật, số dư và đồ có hiệu lực giả lập. Đã đối chiếu dữ liệu SQLite trước và sau, không có người chơi đăng nhập. Chưa kiểm độ vừa màn hình, thao tác người chơi hay callback thực trên client. Log `.runtime_sandbox/m4_towncity01/walk10/fit.log` có lỗi Yggdrasil trong môi trường giới hạn mạng. Plugin cũ được khôi phục sau shutdown sạch.

## Tìm đá sau khi nâng hụt

Trong `/ashen hunt`, nhấp **mảnh thạch anh tím** bên cạnh la bàn. Từ đường V4, đi theo ánh sáng tới bãi. Trong bãi, mục tiêu chỉ về tâm. Mỗi tầng gợi ý đá theo lần nâng của nhiệm vụ, riêng tầng 6 và 7 cùng dùng đá T6. Chỉ dẫn này độc lập với quyền nâng và không thay đổi ví, giá hoặc xác suất.

Dòng tên quái là xác suất có đá khi hạ đúng loài đó. Dòng **Cả bãi** là xác suất có ít nhất một viên trên một lượt hạ solo nếu hạ theo tỷ lệ chọn loài của bãi, trước thưởng sự kiện. Công cụ tính trung bình theo cấp quái của từng loài, áp hệ số chênh cấp và chặn ở 100% trước khi trộn theo tỷ trọng thường và tinh anh. Ưu tiên bãi cùng độ phù hợp cấp và độ hiếm với mục tiêu ban đầu. Không tối ưu thời gian di chuyển, số giây đánh hoặc sản lượng đá mỗi giờ.

| Cấp tại Valthera | Bãi gợi ý từ thành | Xác suất theo cấp tăng dần |
|---|---|---|
| 1–3 | 2 | 5,993% · 5,483% · 4,974% |
| 4–6 | 4 | 6,04% · 5,436% · 4,832% |
| 7–8 | 6 | 6,5% · 5,525% |

[Mẫu Umbrakin Vanguard](first-forge-advice.json) của lượt 03 còn 326 vàng sau rèn và nâng hụt ở lượt 21. Hai viên T1 tiếp theo rơi ở lượt 25 và 106. Đây là mẫu chọn bãi ngẫu nhiên trước bản sửa. Nếu giữ nguyên cấp 4 và săn bãi 4 độc lập, xác suất 80 lượt liên tiếp không ra đá là (1 − 0,0604)^80 ≈ 0,685%. Mẫu thực thay đổi cấp và bãi nên không dùng con số này để gán xác suất cho chính mẫu.

[Ngoại tuyến](../m5/arrival01/stone-offline.json) · 57/57 tập trung, 1.903/1.903 hồi quy. Đối chiếu 42 bãi × 50 cấp với ngưỡng rơi từ các hàm loot. [Paper](../m5/arrival01/stone-paper.json) · [Phép đo](../../tools/m5/StoneProbe.java) đọc 350 menu thật với cấp và vị trí giả lập, đối chiếu nút đá với nút bãi. Mỗi dòng visits ghi thế giới, cấp, bậc đá, số bãi và phần trăm hiển thị. JAR `BF42B591F5E47DA4DE2967AE2837DF23C08A56A6B4753274AD30199FFF0DAF3C`. Log tại `.runtime_sandbox/m4_towncity01/walk09/fit.log`. Paper 1.21.4-232 localhost tắt sạch, dữ liệu SQLite không đổi. Lỗi lấy khóa Yggdrasil do offline. Chưa kiểm click, tooltip hoặc nhịp farm bằng người chơi thật.

## Tại Valthera sau khi giao nguyên liệu

Gõ `/ashen quest` khi đã xong bước 2. Nếu chưa rèn, dùng `/ashen blacksmith cost` để xem giá của lớp mình. Ngân sách nâng hiển thị riêng cho một lần T1 → T2. Nếu đã có biên nhận rèn đúng món, kiểm tra vật phẩm trong túi trước khi nâng. Khi nâng hụt, giữ món đó và kiếm phần thiếu. Khi có bằng chứng đạt T2, hướng dẫn chuyển sang gặp NPC. Nếu giao dịch chưa rõ, kể cả lúc đã giữ lượt giao, không rèn lại hoặc nâng lại. Kiểm tra với quản trị viên.

Đây là lời nhắc chỉ đọc theo đời nhân vật. Biên nhận rèn không xác minh người chơi đang giữ stack. Không thay quyền giao dịch hoặc điều kiện nhận thưởng. [Kiểm thử SQLite](first-forge-advice.json) trên [bản mới](forge-advice-offline.json) gồm 28 hồ sơ khác với lượt đo kinh tế đầu tiên. Đã kiểm tra 28 lần trước rèn, 241 lần khi đang ở T1 và 28 lần ngừng báo giá khi đủ bằng chứng T2. Bốn lần nâng hụt, riêng một mẫu phải săn thêm 85 lượt. Không suy tỷ lệ rơi hoặc thời gian thực từ một lượt mỗi tổ hợp.

Lệnh đo ở thư mục gốc dùng `python -B tools/m4/first_forge.py 03 --advice` trên thư mục đích mới và `python -B tools/m4/first_forge_report.py --advice` để đọc lại. Nhật ký tại `.runtime_sandbox/m4_townwalk08/first-forge-03/`. Hồi quy 1.902/1.902 và tập trung 61/61, chưa chạy Paper hoặc kiểm tra câu chữ bằng client trên JAR này.

**[Chỉ đường NPC trong thành](../m5/arrival01/README.md)** · Mở `/ashen hunt` rồi chọn sổ, đe hoặc khiên ở hàng cuối. Dùng đèn nếu chỉ muốn về tâm thành. Nhấp lại cùng đích để dừng.

## Xem mật độ tại bãi đang đứng

Ngoài giao tranh, mở `/ashen hunt` và xem ô bản đồ của **bãi hiện tại**. Hai dòng đầu cho biết số quái M4 trong bán kính ngang 44 khối tại thời điểm mở bảng và vành xét sinh 18–44 khối. Khi chạm giới hạn quanh bạn hoặc trong tầng, dòng thứ hai chuyển sang cảnh báo. Mở lại bảng để cập nhật. Khoảng cách tính từ người được chọn làm tâm xét sinh. Khi đi chung, không phải mỗi thành viên đều có một lượt riêng.

Thông tin chỉ hiện khi đủ điều kiện săn tại bãi V4. Không tiết lộ tọa độ quái, không dùng số này làm tỷ lệ rơi đồ hoặc dự báo chắc chắn lần sinh tiếp theo. Không thay đổi mật độ, thời gian chờ hay RNG.

[Kết quả](activity-paper.json) · [Phép đo](probe/ActivityProbe.java) · [Đối chiếu](../../tools/m4/audit_activity.py) · [Nhịp sinh theo thời gian](HUNT_PACE.md)

Trên Paper, tạo Husk bằng cơ chế sinh thật với vị trí người chơi giả lập. Đọc nội dung ItemStack tại các mức 0, 1, 2, 3, 4, 5, 6 và 0 sau thu hồi. 42 bãi × 8 lần mở × 6 ô đều khớp, chỉ ô hiện tại có số đếm. Điểm thành không trả dữ liệu. SQLite V4 giữ nguyên 16 bảng. Đây là phép đo trực tiếp hàm tính mật độ và menu, chưa chạy luồng lệnh với nhân vật đăng nhập hoặc kiểm tra bố cục 15–16 dòng trên màn hình nhỏ.

## Về thành sau khi săn · Cả 7 tầng

### Từ trong bãi và sân mini boss

Khi hết giao tranh, mở `/ashen hunt` và nhấp đèn **Về thành**. Nếu đang trong bãi nhưng cách đường hơn 5 khối, đèn chỉ về tâm bãi cho tới khi bắt được đường. Ở sân mini boss, đi theo nhánh từ điểm chờ ra đường chính. Nếu đứng phía đối diện lối ra và chưa ở trên đường, đi vòng qua mép sân theo tọa độ được báo rồi bật lại đèn. Đèn chỉ hướng trên mặt phẳng X/Z. Người chơi vẫn phải tránh quái, vách đá và vật cản.

[252 hành trình trên mỗi lượt Paper](fieldexit-paper.json) · [Phép đo](probe/FieldexitProbe.java) · [Đối chiếu bản thiết kế](../../tools/m4/audit_fieldexit.py)

JAR `A9BA18F2CF16F818681A33E17D3EEEE2F541FCADF4E1BED5F40D53A8AD4AF584`. 244/244 tập trung và 1.872/1.872 hồi quy. Kiểm thử mới ngoài game đi từ 168 điểm lệch đường trong 42 bãi, 28 tâm sân và 28 điểm chờ. Kiểm thêm phía đối diện lối ra của cả 28 sân.

Trên Paper 1.21.4-232, dùng bộ dẫn đường đã nạp và vị trí giả lập. 28 sân × 2 điểm × 3 tốc độ (1, 2,1 và 2,8 khối mỗi 10 tick) cùng 42 bãi × 2 vị trí lệch tâm 20 khối. Đến đúng thành, các điểm lấy mẫu tránh nền cổng về Nexus. Trước và sau restart khớp toàn bộ 252 kết quả và dữ liệu 16 bảng SQLite. Hai lượt thoát mã 0, lỗi khóa Yggdrasil khi ngoại tuyến. Chưa thử người thật, hạt sáng hoặc cao độ trên địa hình xây xong.

Trong mẫu 2,1 khối mỗi 10 tick, đường dài nhất từ sân Obsidian Juggernaut về thành Draconis mất 6.140 tick mô phỏng, tương đương 5 phút 7 giây nếu giữ 20 TPS. Khi xây map, ưu tiên kiểm độ dốc và tầm nhìn ở tuyến này.

### Bản đầu tiên từ tâm bãi

Từ tâm bãi hoặc trên đường săn, mở `/ashen hunt` và nhấp đèn **Về thành** ở giữa hàng cuối. Đi theo ánh sáng tới trung tâm thành của tầng hiện tại. Nhấp lại đèn để dừng. Nếu đã đi khỏi đường, quay lại tuyến để bật đèn. Đèn không dịch chuyển người chơi hay mở khóa tầng.

Gõ `/ashen quest` để tìm người nhận nhiệm vụ. Ở Valthera, đến Commander Aldric tại (78, 66, 172) để bắt đầu. Sau khi đủ lượt hạ và đủ cả hai nguyên liệu, quay lại Aldric. Sau khi xác minh mốc rèn, đến Master Smith Gareth tại (115, 66, 172). Tọa độ theo thiết kế, NPC có thể đứng trên nền hợp lệ bên cạnh. Khi thiếu nguyên liệu, chỉ dẫn tìm quái vẫn được ưu tiên.

[Bằng chứng trước và sau restart](townlight-paper.json) · [Kiểm tra menu](probe/TownlightProbe.java) · [Đối chiếu với bản đồ](../../tools/m4/audit_townlight.py)

JAR `0D649547426133C77F43F7D51A1AEF766AB73B45179ACE060F89CC29AD5DB7A1`. Bản thử đầu đạt 241/242 vì đặt giới hạn 50 mốc, quá ngắn cho đường gấp khúc ở Noctharis. Bản có đèn kiểm tra từng mốc không lặp và mô phỏng bước đi giới hạn 20.000 tick mỗi tuyến. 42/42 đường về đến tâm thành, không chạm vùng X/Z của cổng về Nexus ở các điểm lấy mẫu. Có kiểm tra rời tuyến và thay đời nhân vật. 243/243 ca tập trung, 1.871/1.871 hồi quy, 253 bộ XML.

Paper 1.21.4-232 tạo 42 bảng săn ở mỗi lượt, trước và sau restart. Đúng đèn ô 40 (đếm từ 0), la bàn, sao, tọa độ thành và NPC nhận nhiệm vụ đầu theo sổ thiết kế. Trạng thái nhiệm vụ đầu được dựng cho phép đo. Hai lần dừng sạch, dữ liệu 16 bảng SQLite khớp đầu vào. Lỗi lấy khóa Yggdrasil khi ngoại tuyến. Chưa kiểm nhấp chuột, hạt sáng hoặc đường đi trên map thật bằng client.

**[01 · Valthera](01-VALTHERA.html)** · [Tải bộ 7 tầng](M4-01-Valthera-Seven-Routes.zip) · [Đường săn](ROUTE_BOOK.html)

## Nhận ấn sau Guardian · V4

Khi đã thoát giao tranh, mở `/ashen hunt`. Chọn **khiên Giữ cổng** để đi từ sân Guardian về thẳng NPC, hoặc **đèn Về thành** để đến trung tâm. Đi theo ánh sáng và nhấp phải vào NPC khi tới nơi. Hệ thống chỉ đường không dịch chuyển người chơi hoặc cấp ấn. Nếu đứng ngoài đường, quay lại điểm đăng ký của sân rồi chọn lại đích.

**Kiểm tra chiều về.** [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryGuardianReturnTest.java) dẫn về thành từ tâm sân và năm ô đăng ký ở ba tốc độ trên bảy tầng, tổng cộng 126 lượt. Với khiên, ghi các điểm X/Z mỗi 10 tick mô phỏng từ tâm sân tới người giữ cổng ở tốc độ 2,1 khối mỗi lần. [Đọc bản lưu](../../tools/m5/guardian_return.py) của Paper đã tắt để tìm lối đi qua các điểm đó với bước cao tối đa một khối, đủ chỗ cho chân và đầu, tránh nền cổng Nexus 3×3. Chấp nhận thêm khối đồng cắt phủ sáp và thạch anh tím làm nền đặc. Cả bảy tuyến có lối đi. Kết quả chưa bao gồm va chạm với sinh vật, hạt sáng trên client hoặc giao dịch nhận ấn.

[Bằng chứng ngoại tuyến](../m5/arrival01/guardian-return.json) · 23/23 tập trung và 1.898/1.898 hồi quy. JAR thử `9178839FDB53D5419A614949EAEE5A48EBADB6EF06A82E4E054D100C262B1773` đã đối chiếu các lớp Core.

**[Kiểm tra Paper 1.21.4-232](../m5/arrival01/return-paper.json)** · Java 21, bản đồ V4. [Công cụ đo](../../tools/m5/ReturnProbe.java) đọc 35 ô bằng signupGround và truyền lần lượt hai chế độ vào hàm chỉ đường. Cả 70 trường hợp nhận đúng đích và trạng thái đến nơi. Trên cả bảy tầng, kiểm lore ngôi sao, nút đèn, khiên và tên NPC. Dùng tọa độ mô phỏng từ tâm sân tới NPC thật do Core sinh, kết thúc trong phạm vi 0–0,911 khối. Mỗi dòng visits ghi world, mã NPC, UUID, tick mô phỏng và khoảng cách cuối. Chưa có người thật, hàng đợi Vô Tận thật, thao tác nhận ấn hoặc kiểm hình ảnh.

[Trình chạy](../../tools/m5/return_live.py) lưu log tại `.runtime_sandbox/m4_towncity01/walk05/fit.log`. Trong files, ran-core.jar là candidate và AshenRPG.jar là bản Paper remap. Đã kiểm 9 mã thế giới, 25 điểm cổng, dữ liệu SQLite trước/sau trùng nhau và shutdown mã 0. Yggdrasil không lấy được khóa do chạy offline. Đã trả plugin cũ vào sandbox khi dừng. RELEASE HOLD.

Khi đủ điều kiện làm chìa hoặc nhận ấn, `/ashen quest` chỉ đường từ điểm đáp tới người giữ cổng. Ở Valthera đi qua (103, 196), (103, 220) rồi rẽ Tây gặp Warden Captain Vance (95, 66, 220). Tầng 2–7 đi qua (8, 60), (8, 92) rồi rẽ Tây. Lối vòng tránh nền vàng về Nexus. Qua nền rồi thì chỉ hiện đích. Khi thông hành đã mở, chỉ dẫn nhận ấn kết thúc.

JAR SHA-256 `182D6790449AF71EF17BE6E978232E1B670ED0D3CD913500B4AE0BBE0822D00B`. Đạt 202/202 tập trung và 1.860/1.860 hồi quy trong 249 bộ XML. [Hành trình SQLite V4](seal-journey.json) · [Đối chiếu độc lập](../../tools/m4/audit_seal_journey.py).

Một Human Vanguard thử nghiệm hoàn tất 35 nhiệm vụ với 10.559 lượt hạ quái giả lập. Đóng và mở lại SQLite sau chiến thắng trước khi nhận ấn, đối chiếu 7 cặp bản lưu trước và sau nhận ấn. Mỗi tầng chỉ thêm một giao dịch nhiệm vụ 05, vàng và đá khớp phần thưởng, cùng instance kiếm. Đường chỉ dẫn khớp sổ cao độ. Xác nhận giao đồ giả lập, chưa kiểm bằng túi đồ client.

Từ Dawnwatch (95, 66, 175), cấp 1–3 chọn Rừng thông (X 37, Z 21) hoặc Phế tích vịnh (X 235, Z 59). Các số trên bản đồ chỉ lối vào. Nét đứt dẫn tới sân mini boss. Bản vẽ chưa thay cho phép đo trên địa hình thật.

## Đã đủ lượt hạ nhưng thiếu nguyên liệu ở bước 2

Gõ `/ashen quest` khi ở tầng đang làm nhiệm vụ. Sau khi xác nhận đủ lượt hạ, mỗi nguyên liệu còn thiếu có một gợi ý gồm loài quái, bãi và tỉ lệ trên mỗi lần hạ hợp lệ. Các món cùng bãi dùng chung một dòng hướng dẫn. Khi đã ở trong bãi hoặc cách lối vào tối đa 8 khối, dòng này chuyển sang tọa độ tâm bãi. Đủ cả hai món thì về NPC giao nhiệm vụ.

Tỉ lệ là khoảng thấp nhất đến cao nhất theo các cấp có thể sinh của loài tại bãi, đã áp dụng hệ số chênh cấp. Đây là xác suất rơi, không phải tỉ lệ sinh hay số lượng nhận được. Ưu tiên loài sát cấp, quái thường trước tinh anh khi cùng khoảng cách cấp, sau đó so tỉ lệ tối thiểu, tối đa và khoảng cách. Không chọn loài có tỉ lệ tối đa bằng 0. Không tính sân boss. Không rút nguyên liệu hay quay thưởng khi xem hướng dẫn.

Nếu thiếu cả hai món, ưu tiên một bãi gần có đủ nguồn rơi, miễn là độ lệch cấp và loại quái của từng món vẫn như khi tìm riêng. Bãi hiện tại được tính khoảng cách 0. Đây là cách giảm chạy giữa các bãi, có thể đổi lấy xác suất trên mỗi lần hạ thấp hơn. Nếu không có bãi chung phù hợp thì giữ hai gợi ý riêng.

Khi đi [tổ đội](PARTY.md), người kết liễu nhận lượt quay nguyên liệu. Đồng đội nhận XP chia sẻ không tự nhận nguyên liệu. Ví dụ ở Rừng thông, hãy để người còn thiếu vật liệu kết liễu đúng loài.

### Kiểm chứng chỉ dẫn vật liệu V4

[Bản gợi ý từng món](gather-paper.json) · [Bản ưu tiên cùng bãi](gather-local-paper.json) · [Kiểm tra](../../tools/m4/audit_gather.py)

JAR `D0BB0425C4EB770917D22557EDB8BD330821D1BBAD88223D67D084C5F8CDAADE`. Ngoại tuyến 324/324 tập trung, 1.839/1.839 hồi quy. Đối chiếu ngưỡng quay vật liệu của loài được đề xuất theo cấp 1–50 với hàm rơi đồ. Không đổi hệ số hay thứ tự quay.

Paper 1.21.4 build 232, 42 lối vào × 4 trạng thái ở cấp thấp nhất của từng bãi. 168/168 mẫu giống nhau qua restart, nội dung 16 bảng SQLite V4 giữ nguyên. Khi thiếu cả hai, số trường hợp chỉ sang hai bãi giảm từ 5 xuống 0. Tất cả 42 tên và tọa độ tâm khớp bản dựng. Không thay đổi 126 mẫu thiếu một món hoặc đã đủ. Ví dụ đứng ở lối Rừng thông cấp 1, gợi ý Hollow Archer cho Ashen Iron Shard (45% thay cho 55% ở Phế tích vịnh) và Moss Crawler cho Mossy Stone Core (22%).

Gọi hàm chỉ dẫn với sổ nhiệm vụ dựng trong bộ kiểm thử Paper và danh mục vật phẩm thực. Chưa xác nhận bằng lệnh trên client, hạ quái thật hay đo thời gian farm. RELEASE HOLD.

## Kiểm tra mốc Thợ Rèn trước khi nâng

### Chi phí bước nâng cuối theo số dư

Ở bước rèn, nếu chưa xác minh được mốc, `/ashen quest` hiển thị số đá và vàng hiện có so với chi phí **một lần thử ở bước cuối**. Ví dụ, nhân vật có 583 vàng và 2 đá T1 thấy “Đá T1 2/2 · Vàng 583/200”. Khi đủ đá thì ẩn chỉ dẫn săn đá, kể cả còn thiếu vàng. Nếu thiếu đá, bảng cho biết số thiếu và chỉ bãi phù hợp cấp. Hệ thống đọc quy tắc Lò Rèn, ví và vàng theo đời nhân vật trong lần tra cứu. Nếu thiếu dữ liệu chi phí, gợi ý có điều kiện như bản cũ. Chi phí này chưa gồm chế tạo, các bậc trước hoặc lần thử tiếp theo. Chỉ biên nhận hợp lệ mới xác nhận nhiệm vụ rèn.

[Bằng chứng](forgewallet-paper.json) · [Probe](probe/ForgewalletProbe.java) · [Kiểm tra](../../tools/m4/audit_forgewallet.py)

JAR `D99AFB12229528AB65FBF464221ED08F0783F2F69763AC1E0B0219F8DEF81002`. 252/252 tập trung, 1.877/1.877 hồi quy. Trên Paper 1.21.4-232, 7 tầng × 4 tổ hợp đủ hoặc thiếu vàng và đá bằng trạng thái dựng trong bộ kiểm tra. Mỗi tổ hợp được kiểm lại sau restart. Riêng Valthera đọc sổ thật từ bản sao thử bên dưới hai lần mỗi phiên. Đủ đá nên không còn gợi ý đi bãi 2. Không báo được phép nộp, cả 16 bảng SQLite khớp trước và sau. Paper thoát mã 0 hai lần. Chưa kiểm client, chưa thực hiện nâng cấp trong mẫu này.

### Tìm đá cho bước nâng cuối · Bản trước khi tích hợp ví

Khi đã nộp nhiệm vụ thu thập nhưng chưa xác minh được mốc rèn, `/ashen quest` gợi ý một bãi tại tầng đang đứng, tọa độ, loài quái và xác suất nhận đá mỗi lần hạ loài đó. Tỷ lệ tính theo chênh lệch cấp, chưa cộng sự kiện. Hai tầng cuối đều chỉ đá T6 để nâng lên T7. Gợi ý có điều kiện, chưa xét thiếu hụt trong ví. Hãy kiểm tra số đá trong Lò Rèn trước khi đi săn. Nếu đã có món đúng bậc mà chưa xác minh được, kiểm tra biên nhận trước khi chi thêm. Khi mốc đã xác minh, hệ thống chỉ đường về NPC.

[Kết quả](stonepath-paper.json) · [Kịch bản Paper](probe/StonepathProbe.java) · [Đối chiếu](../../tools/m4/audit_stonepath.py)

JAR `3AE40024BCCC36B127B2622567CDA6C80734B4776C2A965C623E37D1B4BA984C`. 246/246 ca cũ tập trung. Hồi quy 1.875/1.875 gồm phép kiểm ngưỡng rơi đá trên 7 tầng ở cấp 1–50. Bảng nâng trong JAR dùng đá cùng bậc với món trước khi nâng. Giữ nguyên công thức, tỉ lệ và SQLite V4.

Paper 1.21.4 build 232, hai lượt đều thoát mã 0. Đối chiếu 42 vị trí giả lập với sổ tọa độ V4. Mỗi vị trí kiểm cả ba trạng thái xác minh, gợi ý đá chỉ hiện với NOT_PROVEN. Riêng Valthera dùng sổ nhiệm vụ thực trên bản sao với sự kiện hạ Ashen Wolf tổng hợp. Sau 11 lượt hạ và hai lần nộp nhiệm vụ, nhân vật cấp 2 có 583 vàng, 5 mat_floor_01, 3 mat_floor_02 và 2 đá T1. Không cấp thưởng bước 3 khi chưa rèn. Sau restart, dữ liệu từng bảng và hướng dẫn khớp. Không có người chơi đăng nhập, chưa kiểm giao diện chat trong client.

[Hành trình từ cấp 1, ví trống và chưa có kiếm](TOWER_JOURNEY.md) dùng dữ liệu riêng với mẫu mũ T7 bên dưới.

Sau khi nộp nguyên liệu, tra `/ashen quest`. Từ tầng 1 đến 7, yêu cầu lần lượt là **T2, T3, T4, T5, T6, T7, T7**. Một món đã rèn và nâng đủ bậc có thể đáp ứng nhiều tầng. Nếu đã xác minh, gặp NPC được ghi trong sổ để nhận thưởng. Tầng 7 không yêu cầu T8.

Chỉ ở bước 3, sổ đọc danh sách vật phẩm của chủ và biên nhận chế tạo, nâng bậc đã giao trong đời nhân vật hiện tại. Dùng cùng phép kiểm như khi nộp, gồm biên nhận chế tạo duy nhất khớp món đồ và các mốc nâng thành công theo thứ tự revision. Không dùng tên hiển thị, vật phẩm đang cầm hay số bậc riêng lẻ làm bằng chứng. Không đủ bằng chứng thì kiểm tra lại ở Thợ Rèn, không tự động nâng, cấp lại hoặc trả thưởng. Việc xác minh mốc nhiệm vụ không xác nhận quyền nhận bonus trang bị đang mặc.

### Đối chiếu trước và sau khi nộp mốc T7

[Kết quả Paper](forgeproof-paper.json) · [Kịch bản](probe/ForgeproofProbe.java) · [Đối chiếu SQLite](../../tools/m4/audit_forgeproof.py)

JAR `067C1AE4B924E8F20ADF77C7CA40A8F56077275E28A740DB2EEBCB575C6061F8`. Offline 326/326 tập trung và 1.841/1.841 hồi quy. Ca SQLite riêng không công nhận T2 khi biên nhận chế tạo đang chờ giao, từ chối truy vấn sai đời, hai lần đọc không thay vàng và chỉ nhận thưởng một lần tại NPC.

Paper 1.21.4 build 232, hồ sơ thử cấp 50 đời 1 với mũ T7 có sẵn từ [bộ tạo dữ liệu](probe/JournalFixture.java). Qua 32 bước, 131 lượt hạ được ghi nhận và 6 ấn. Dừng sạch ngay trước khi nộp mốc T7 ở Aetherion. Trước và sau restart, cùng 87.866 vàng và chỉ dẫn gặp Astral Artificer Aurel (32, 108, −18). Hoàn tất 35 bước, 139 lượt hạ, 7 ấn. Không đổi dòng vật phẩm, một biên nhận chế tạo và sáu biên nhận nâng cũ. Vàng và ví khớp tổng thưởng, không phát sinh thêm giao dịch rèn.

Giới hạn gồm lần hạ mô phỏng qua dịch vụ, bộ nhận vật phẩm giả lập và kết quả nâng xác định khi chuẩn bị dữ liệu. Chưa kiểm giao diện hay chiến đấu từ client. RELEASE HOLD.

## Sau khi thắng Guardian

Khi hồ sơ đủ 5 bước và có biên nhận, `/ashen quest` báo số XP còn thiếu tới mốc cấp và ước lượng số quái solo tới **cấp kế tiếp** nếu có dự báo. Đủ cấp nhưng chưa mở quyền thì theo chỉ dẫn NPC. Sau khi mở quyền, xem cổng về và cổng tiếp theo ở Nexus. Nếu cổng tắt hoặc thế giới đích chưa sẵn sàng, ẩn tọa độ tương ứng.

[Đối chiếu Paper](passage-paper.json) · 321/321 tập trung, 1.836/1.836 hồi quy. Paper 1.21.4 build 232 đọc cùng 49 biên nhận từ 7 nhân vật × 7 tầng trước và sau restart. Cả hai cổng khả dụng ở mọi mẫu. Nội dung 16 bảng SQLite V4 giữ nguyên. Dùng vị trí giả định X/Z 0,0 để gọi hàm hướng dẫn, chưa nhập lệnh từ client hay dịch chuyển thật. Nhánh thiếu XP và cổng tắt được kiểm ngoại tuyến. RELEASE HOLD.

## Tầng 1 · Ranh giới giao chiến Valthera V4

Sáu tuyến đi sát Mộ cổ được liệt kê trong [phiếu dựng đường](MAP_HANDOFF.md). Trước đây, phép so vùng mini boss coi đường đi và bãi thường đều không thuộc sân nào nên chưa phân biệt được hai vị trí. Với quái thường và tinh anh Valthera V4, `ValtheraAgent` giữ điểm sinh gốc. `PaperValthera` kiểm cả quái và mục tiêu có còn ở đúng bãi đó. Không đổi chỉ số, địa hình hay luật của mini boss.

[Đối chiếu](field-paper.json) · [Công cụ đo](probe/FieldProbe.java) · [Kiểm tra độc lập](../../tools/m4/audit_field.py). JAR SHA-256 `238374C483E196D7D7FC89FA3B8242253DC1176E211CA69E9B1608BC22B915A8`. Offline đạt 308/308 ca tập trung và 1.823/1.823 ca hồi quy, 241 XML. Paper 1.21.4 build 232 đạt 30/30 tổ hợp trước và 30/30 sau restart, 60 UUID quái khác nhau. Mỗi lượt có 24 tổ hợp thường và 6 tinh anh thuộc 18 loại quái. Nội dung 16 bảng SQLite khớp dữ liệu đầu vào sau cả hai lần dừng sạch.

Mỗi bãi đo một đoạn biên hướng cổng với hai điểm cách nhau dưới 0,01 khối. Kiểm điều kiện cho phép ở trong, chặn ở ngoài, tại cổng và năm bãi khác. Đưa quái thật ra ngoài rồi trở lại bằng dịch chuyển để kiểm chặn và mở lại. Dùng vị trí người chơi mô phỏng. Chưa kiểm đường tự đi của AI, sự kiện đánh thật hay sát thương trên client. Cả hai lượt đều ghi lỗi lấy khóa Yggdrasil trong sandbox ngoại tuyến. Không kiểm xác thực online. RELEASE HOLD.

## Từ thành tới bãi săn và giữa các bãi V4

Trong `/ashen hunt`, chọn la bàn để đi tới một bãi phù hợp cấp, hoặc chọn ô bản đồ của bãi muốn đến. Trên mạng đường V4, đi theo hạt sáng tới lối vào. Chọn lại chính bãi đó để tắt hoặc chọn bãi khác để đổi đích. La bàn tính lại đề xuất theo vị trí và cấp mỗi lần nhấp. Khi đã trong bãi đích, cách cổng không quá 8 khối hoặc ở ngoài mạng đường, menu dùng chỉ hướng một lần. Người chơi tự đi. Dẫn đường không mở khóa tầng, dịch chuyển, sinh quái hay kiểm tra mặt đất.

| Bãi Valthera | Cấp | Lối vào X, Z | Quãng đường từ Dawnwatch, khối |
|---|---|---|---:|
| 1 · Rừng thông | 1–3 | 37, 21 | 164 |
| 2 · Phế tích vịnh | 1–3 | 235, 59 | 183 |
| 3 · Mộ cổ | 4–6 | −200, 56 | 401 |
| 4 · Bến cảng | 4–6 | −67, 452 | 321 |
| 5 · Rừng tuyết | 7–8 | −373, −143 | 600 |
| 6 · Đèo cổ ngữ | 7–8 | 40, −429 | 678 |

Quãng đường là kết quả làm tròn khi di chuyển tối đa 2,1 khối mỗi 10 tick, dừng trong vòng 1,5 khối X/Z. Mạng đường sử dụng các đoạn trong [bản dựng](arena-roads.json), bỏ trục Guardian và nhánh mini boss. Core tính trước đường ngắn theo chiều dài trên đồ thị đến từng cổng. Các phố trùng nhau được chia tại nút giao. Khi hai đoạn đường nằm sát nhau, giữ mốc đang theo trong phạm vi 5 khối để tránh quay đầu liên tục. Sau 100 tick rời đường hoặc 1.200 tick không di chuyển, hướng dẫn dừng. Cùng kiểm tra phiên, đời nhân vật và trạng thái giao tranh với tuyến Guardian.

[756 lượt](farm-walk.tsv) · [Trình đo](../../tools/m4/farm_walk.py) · [Mạng đường](../../src/main/resources/config/farm_roads_v4.json). 42 tuyến từ thành và 210 tuyến từ tâm bãi khác, mỗi tuyến thử bước tối đa 1 / 2,1 / 2,8 khối. Cột from = 0 là thành. Mỗi bước lấy sáu mẫu cách đều, độ lệch lớn nhất 1,58 khối so với đoạn đường gần nhất. Lượt đầu phát hiện lặp ở Noctharis bãi 2 → 1, lượt kế ở Drak’Gor bãi 3 → 1. Sau sửa, toàn bộ đến đúng đích. Đây là phép đo offline, chưa kiểm Y, va chạm, thao tác người chơi hoặc cách client hiển thị hạt. Kết quả Paper bên dưới chỉ áp dụng cho bản Guardian trước đó.

Kiểm thử `HuntDirectory*Test` đạt 4/4. Maven offline tại `.runtime_sandbox/m4_farm_walk` đạt 1.820/1.820 trong 239 XML, không lỗi hoặc bỏ qua. Đã đối chiếu 628 tệp trong src và pom.xml với bản sao. SHA-256 của farm_roads_v4.json là `8d074be151ce1afda0fa4dc98e84b332d964370b62b594ab2be324e0b1e9c7fb`.

### Paper 1.21.4 build 232 · Dẫn đường đến bãi

JAR `9607D03467038BA9F369703D1080195ADC9EB90E8EF8EFB4B436EB80C491D454` trùng 722/722 lớp đã biên dịch. Đóng gói offline bỏ qua chạy lại test. [Bằng chứng](farm-paper.json) · [Plugin đo](probe/FarmProbe.java) · [Đối soát](../../tools/m4/audit_farm.py).

- Lượt đầu và sau restart đều đủ 252 tuyến. Mỗi lượt ghi 90.882 lần lấy mẫu chính, 713.724 yêu cầu hạt END_ROD riêng cho người xem. Khớp từng tuyến về điểm cuối, số mẫu và số hạt. Không phát thêm hạt khi gọi lại ở tick +9. Mỗi lần dẫn tối đa 8 hạt. Đây là tổng của mô phỏng tăng tốc, không đại diện cho tải thực.
- Trên mỗi tầng, tạo 6 menu Bukkit tại thành, kiểm lore ô bản đồ tương ứng và la bàn, xác nhận la bàn chọn một trong hai bãi cùng khoảng cấp. Kiểm đích, đổi thế hệ, chuyển Guardian và tọa độ ngoài mạng. Proxy Player cập nhật X/Z theo hạt, không tự gọi nhấp ô hoặc gửi packet đến client. Chưa xác minh trên người chơi thật, khóa khi chiến đấu, tầm nhìn hay địa hình.
- Hai lần Paper thoát mã 0 và lưu đủ world. 16 bảng SQLite V4 khớp từng hàng với dữ liệu tổng hợp ban đầu sau cả hai lần dừng. Không đăng nhập. Cả hai lượt ghi lỗi yêu cầu khóa Yggdrasil khi chặn DNS ngoài. Xác thực online chưa kiểm. RELEASE HOLD.

## Đường Guardian qua thành và các cầu V4

**Tra sân trước khi đi.** Mở `/ashen hunt` và rê chuột lên ngôi sao. Trạng thái ghi nhận lúc mở bảng. Mở lại nếu muốn xem số chỗ mới. Khi đến mốc theo ánh sao, hệ thống đọc lại tình trạng sân. Bật dẫn đường không giữ chỗ.

| Trạng thái | Thao tác |
|---|---|
| Sân trống | Mỗi người chuẩn bị chìa đúng tầng. Đứng trên nền thường tại điểm đăng ký và gõ `/ashen hunt join`. Hoặc chọn ô 8 hoặc 9 trống, cúi người và nhấp phải mặt trên nền thường. |
| Ghép công khai hoặc đội riêng đang chờ | Đăng ký trước khi hết giờ. Đội riêng cần đủ tất cả thành viên. Người không thuộc nhóm chờ lượt sau. |
| Tháp Vô Tận đang chờ | Chỉ chọn mặt trên hắc diện thạch khóc nếu đã mở chế độ này và muốn vào đúng lượt đó. |
| Đã đăng ký | Ở lại trong sân. Nhấp lại không kéo dài thời gian chờ. |
| Đang kiểm điều kiện hoặc đang giao chiến | Không thể gia nhập lượt đã chốt. Nếu chưa đăng ký, chờ trận tiếp theo. |

Xem [quy tắc đội và mốc 200 tick](PARTY.md).

[Đối chiếu ngôi sao và điểm đến](notice-paper.json) · [Phép đo Paper](probe/NoticeProbe.java) · [Mã kiểm](../../tools/m4/audit_notice.py). JAR SHA-256 `4C0A1DDCC2E6EBA343AC30FB9F658980A52E09DA72981795FE30E9BA9AC414BE`. Đạt 318/318 tập trung và 1.833/1.833 hồi quy. Paper 1.21.4 build 232 kiểm sáu trạng thái dựng sẵn trên ItemStack sao ô 31 ở bảy tầng, 42 trường hợp mỗi lượt trước và sau restart. Trạng thái điểm đến được lấy đúng một lần khi đến, không lấy khi lạc đường. Lượt đầu dùng thông báo đang giao chiến, lượt sau dùng thông báo sân trống. Cả 14 tuyến khớp tọa độ, số mẫu và số hạt với phép đo cũ. Dữ liệu 16 bảng SQLite được bảo toàn.

Thử trên inventory Paper thật, không có client. Dùng danh sách đăng ký tổng hợp và mô phỏng vị trí, nhịp đi. Chưa xác minh sự kiện nhấp, chuyển trạng thái sân thật hay cách xuống dòng trên màn hình. Không xác thực online trong sandbox. RELEASE HOLD.

Từ thành, mở `/ashen hunt` rồi nhấp sao Guardian một lần. Đi theo hạt sáng. Nhấp sao lần nữa để tắt. Chọn mục khác cũng dừng tuyến. Hạt cập nhật mỗi 10 tick, tối đa 8 hạt một lượt. Khi chệch tuyến, hạt ngừng hiện. Quay lại trong 100 tick để đi tiếp. Đứng yên 1.200 tick, mất quyền, giao tranh hoặc đổi phiên sẽ dừng hướng dẫn. Tại đích cần cách điểm đăng ký tối đa 1,5 khối theo XZ và chênh Y tối đa 2. Khi đang làm bước 5 và chưa hạ Guardian, `/ashen quest` cũng hiển thị hướng. Người chơi tự đăng ký đấu.

JAR `E0E779629071AFAECB4304335BE5913280A6617DE4DD05CDD1BAF283410A6188`. [Kết quả](trail-paper.json) · [Phép đo](probe/TrailProbe.java) · [Đối chiếu](../../tools/m4/audit_trail.py). Lượt đầu sai kỳ vọng thời gian đứng yên (1.200 thay vì 1.300 khi di chuyển lần cuối ở tick 100). Sau khi sửa ca kiểm, đạt 502/502 và 1.819/1.819. Paper thử trước và sau restart, mỗi lượt 3.271 mẫu trên 7 tuyến, cả 7 đến đúng đích. Dùng Player mô phỏng đi theo hạt ở Y cố định và tick giả lập. Chưa kiểm tương tác menu, quyền phiên, chiến đấu, độ dốc, va chạm hoặc hình ảnh bằng client thật. Cả 16 bảng giữ nguyên, hai lượt tắt sạch. DNS ngoài bị chặn, không lấy được khóa Yggdrasil.

### Lượt trước · Nhấp sao thủ công từng mốc

| Tầng | X Y Z đăng ký | Số điểm đã kiểm, gồm đầu và cuối |
|---|---|---:|
| Valthera | 480 74 472 | 8 |
| Sylvaris | 0 72 842 | 8 |
| Khazrund | 0 62 852 | 9 |
| Drak’Gor | 0 66 842 | 9 |
| Noctharis | 0 70 846 | 58 |
| Draconis | 0 82 846 | 10 |
| Aetherion | 0 110 865 | 9 |

JAR `314CAB7453545753A288C2E30173CAE1B4C311CCE8ECEEEEFB35D587871B2198`. Offline 502/502 và 1.819/1.819. [Paper](beacon-paper.json) · [Probe](probe/BeaconProbe.java) · [Đối chiếu](../../tools/m4/audit_beacon.py). 111 điểm và 7 vị trí ngoài tuyến mỗi lượt, lặp lại sau restart. Lore của sao trong inventory Paper khớp hướng gửi tới Player mô phỏng. Kiểm tra tọa độ từng hạt, không đo hiển thị client. 16 bảng không đổi. Cả hai lượt Paper dừng sạch, không lấy được khóa Yggdrasil do chặn DNS ngoài.

Các mốc là hình chiếu X/Z, chưa kiểm mặt cầu hay vật cản trên map thật. Chưa có người chơi đăng ký qua tuyến. Phố Noctharis nhiều ngã rẽ nên còn phải mở lại menu thường xuyên.

## Chỉ đường đến điểm chờ V4

### Dẫn đường liên tục từ thành và các bãi

Nhấp rìu vàng trong `/ashen hunt` trên mạng đường V4 để theo hạt tới mốc tiếp cận. Mỗi sân chỉ nối vào mạng ở một điểm. Đường đến sân B4 của Noctharis rẽ ở nút phố đông, 27 đường còn lại rẽ ở lối bãi 3–6. Tuyến bãi quái thường không dùng đường nhánh mini boss. Chọn lại cùng rìu để dừng. Rời tuyến 100 tick hoặc đứng yên 1.200 tick cũng dừng. Hệ thống dùng cơ chế dừng theo trạng thái phiên và giao tranh của tuyến Guardian.

**Mốc chờ nằm trong sân, có thể bị tấn công.** Hướng trong tooltip vẫn mô tả trạng thái lúc mở bảng. Nhấp rìu kiểm lại trạng thái sân và báo boss đang hiện diện hoặc ước lượng hồi nếu có. Khi bắt đầu ngoài sân, tuyến dẫn tới mốc chờ kể cả khi boss còn sống. Tới nơi, kiểm tra lại bằng menu. Đích không tự chạy theo boss. Đến đích cần cách mốc tối đa 1,5 khối theo X/Z và lệch Y tối đa 2 khối. Nếu đang trong sân có boss, đang ngay tại mốc, hoặc ngoài mạng đường, thao tác quay về chế độ chỉ hướng một lần. Thiếu dữ liệu sân thì không phát hạt.

[Kiểm thử 196 tuyến với ba độ dài bước](../../src/test/java/com/ashenrealms/rpg/gui/HuntDirectoryArenaTrailTest.java). 588 lượt từ thành hoặc tâm bãi 1–6 tới 4 sân của từng tầng, bước tối đa 1 / 2 / 2,8 khối. Không bước vào sân khác tại các vị trí mẫu. Kiểm thêm sai Y, sai khoảng chờ, thiếu trạng thái, sai đời và đổi mục tiêu.

### Paper · Tuyến mini boss

JAR `DB511885412068AD843DE8F863256DA4F4FEFAD8D0C2E16F5127802B2D5E09FD`. [Bằng chứng](approach-paper.json) · [Plugin đo](probe/ApproachProbe.java) · [Đối soát](../../tools/m4/audit_approach.py). Bản cuối giữ tọa độ ở dòng cuối của rìu. Đạt 5/5 ca tập trung và 1.821/1.821 trong 240 XML, không bỏ qua. Bản trước khi điều chỉnh thứ tự lore nằm riêng tại m4_arena_walk, không dùng trên Paper.

- Cả hai lượt Paper 1.21.4 build 232 đều đạt 196/196 tuyến. Mỗi lượt 102.175 mẫu chính và 806.719 yêu cầu hạt. Khớp từng tuyến sau restart, đúng X/Y/Z trong bản vẽ. Có kiểm menu Bukkit, đổi đích, từ chối sai đời, nhịp hạt và nội dung tin nhắn. Tin báo đang sống và còn 11 giây dùng trạng thái đầu vào tổng hợp.
- Tại 28 sân, dùng nền tạm trong bản sao phẳng, đặt người quan sát mô phỏng tại mốc. Gọi spawnLairs, xác minh entity thật đúng loài và world. Kích hoạt lại khi đang sống vẫn một boss. Gọi retire bằng công cụ QA, không giả định đã giết hoặc nhận thưởng. Cả 28 sân còn 12.000 tick lúc vừa thu hồi và 11.739 tick tại lần đọc sau restart. Không sinh lại trong lượt kiểm khi đang hồi. Các khối tạm được trả lại trong finally.
- 16 bảng SQLite V4 giữ nguyên qua cả hai lần dừng sạch. Không đăng nhập. DNS ngoài bị chặn nên hai lượt không lấy được khóa Yggdrasil. Chưa kiểm tương tác tay, giao tranh, trình bày client, đường đi trên địa hình thật hoặc sinh lại khi hết hồi. RELEASE HOLD.

### Hết hồi tự nhiên và quay lại sân

[Log đối soát từng loài](expiry-paper.json) · [Phép đo](probe/ExpiryProbe.java) · [Kiểm chứng](../../tools/m4/audit_expiry.py). Cùng JAR DB511885…09FD, bản sao mới tại `.runtime_sandbox/m4_arena_final/expiry`. Giữ thời gian thế giới tự chạy trên Paper 1.21.4 build 232. Không sửa đồng hồ, PDC, tỉ lệ hay thời gian hồi.

**Thời gian chờ tính từ khi sinh.** PaperValthera.spawnHost ghi mốc bằng ValtheraLairs.mark hoặc markUpper khi đăng ký host. Mỗi sân dùng khóa riêng trong PDC của world. ValtheraLairs.remaining so với World.getGameTime. PaperValthera.miniReady còn yêu cầu không có host trong sân. Mốc 12.000 tick tương ứng 10 phút ở 20 TPS. Hết thời gian chỉ mở điều kiện sinh, thời điểm thực tế còn phụ thuộc lần kiểm tiếp theo và người chơi trong vùng.

| Mốc sau lượt sinh đầu | Kết quả khi gọi spawnLairs trên Paper |
|---|---|
| 11.999 tick | 28/28 còn một tick. Không có boss mới dù có người quan sát phù hợp. |
| 12.000 tick, sân B1 và B3 | 14/14 sinh đúng một boss mới, đúng loài và world. |
| 12.000 tick, sân B2 và B4 | 14/14 vẫn trống khi không người, chưa được nhận vào trận, cao hơn 13 khối hoặc có người đứng quá gần tâm. |
| 12.001 tick, sân B2 và B4 | 14/14 sinh khi người quan sát hợp lệ trở lại. |
| Sau restart sạch | 14 sân còn 11.851 tick, 14 sân còn 11.852 tick. Khớp chênh lệch game time từng world, không sinh sớm. |

56 UUID thực thể khác nhau. Khi sinh lại, gọi lần nữa với hai bản ghi Viewer không làm tăng số host. Sau khi thu hồi ngay, cả 28 sân bắt đầu chu kỳ mới ở mức 12.000. Hai lần dừng sạch, 16 bảng SQLite V4 không đổi. Lỗi DNS khi yêu cầu khóa Yggdrasil được giữ trong bằng chứng.

Phạm vi là kiểm tra trực tiếp spawnLairs với Viewer tổng hợp và mob thật trên nền tạm. Không kiểm nhịp tự gọi của scheduler gameplay, chiến đấu, hạ boss, thưởng, người chơi đăng nhập hoặc trường hợp boss sống xuyên suốt 12.000 tick. RELEASE HOLD.

### Chỉ hướng từng mốc và phiên bản trước

[Sơ đồ 28 sân](ARENA_ROADS.html) · [Số đo Paper](roads-paper.json) · [Probe](probe/RoadsProbe.java) · [Đối chiếu](../../tools/m4/audit_roads.py)

Tại bước săn mini boss, dùng `/ashen quest` ngoài sân để tìm lối bãi hoặc nút phố. Tra lại khi tới chỗ rẽ để nhận mốc tiếp theo. Khi đi dọc đoạn cuối hoặc đã ở trong sân, lệnh chỉ tọa độ chờ X, Z và độ cao chân Y. Nếu boss đang hiện diện, lệnh chỉ tâm sân. Khi đang hồi, thông báo giữ ước lượng sớm nhất. Cách chọn sân vẫn phụ thuộc vị trí và thời gian hồi tại mỗi lần tra. Không tự khóa mục tiêu.

Ở chế độ chỉ hướng một lần, trong `/ashen hunt`, xem rìu vàng của từng sân. Khi nhấp, máy chủ kiểm lại trạng thái để hướng hạt sáng theo mốc mới nhất. Sân trống hoặc đang hồi dùng lối vào, chỗ rẽ hoặc điểm chờ. Boss đang sống dùng tâm sân. Nếu thiếu trạng thái, chỉ hiện thông báo và không phát hạt. Khi đứng đúng mốc, không vẽ hướng có độ dài bằng 0. Dữ liệu tuyến chỉ áp dụng cho preset V4 khi tầng, loài, tâm, bán kính và lối rẽ khớp. Nếu độ cao hoặc khoảng chờ không khớp, lệnh nhiệm vụ giữ hướng dẫn khoảng cách chung và rìu chỉ tâm. Không kiểm nền hay tải chunk khi tra cứu.

### Mốc rìu và nhiệm vụ

JAR `2FB477F6C9E90BFFA9D7D2677CBD0AE8864D011F44C9743F806BC9F32DEE8151`. Offline 501/501 và 1.818/1.818, không bỏ qua. [Đối chiếu](axes-paper.json) · [Probe](probe/AxesProbe.java) · [Kiểm tra log](../../tools/m4/audit_axes.py).

Paper kiểm đủ 28 sân trước và sau restart. Đối chiếu 112 + 84 hướng, gồm đứng đúng điểm chờ, và 28 + 28 trường hợp thiếu trạng thái. Kiểm lore thực, tin nhắn, thời gian hồi và từng tọa độ END_ROD gửi tới đối tượng Player mô phỏng. Kiểm quái thật qua spawnLairs với vị trí giả lập. Không có thao tác nhấp thật, không kiểm gói tin hoặc kết quả hiển thị client. Cả 16 bảng SQLite giữ nguyên. Hai lượt dừng sạch, DNS ngoài bị chặn nên không tra được khóa Yggdrasil.

### Phiên trước

JAR `D514D2D0A81FFA377FF96B4D2A1A11C90704B198939732D3FACA1319C5AF2F5B`, offline 501/501 và 1.818/1.818. Paper đọc tọa độ từ lore ItemStack trong menu và dùng Viewer mô phỏng tại chính tọa độ đó. 28/28 sân xuất hiện đúng loài trên nền tạm, không tạo thêm host khi gọi lại. Đã kiểm chỉ dẫn chờ, đang sống và đang hồi qua restart bằng questRoute với tiến độ mẫu và từng sân riêng. Giữ nguyên 16 bảng SQLite, dừng sạch cả hai lượt. Không có client, không đi bộ thật, chưa đo lệnh từ chat hoặc đợi hết 12.000 tick. DNS ngoài bị chặn nên không lấy được khóa Yggdrasil.

## Chọn sân mini boss theo trạng thái thế giới

Khi đã đủ tinh anh ở nhiệm vụ 4, `/ashen quest` tra riêng các sân đúng loài của tầng đang đứng. Ưu tiên sân có boss hoặc hết thời gian chờ, chọn sân gần nhất nếu bằng nhau. Nếu tất cả còn hồi, chọn sân có thời gian chờ ngắn nhất. Đồng hồ tính từ lần sinh, 12.000 tick, tương đương 10 phút ở 20 TPS. Đây là thời điểm sớm nhất có thể xuất hiện lại. Nếu đồng hồ không hợp lệ, bỏ qua sân đó. Chỉ dẫn không tự sinh quái.

**Khi dựng sân** · Chừa đường tới điểm đứng cách tâm khoảng 31 khối ở cao độ hiển thị. Áp dụng cho cấu hình 18–44 khối, lệch cao tối đa 12. Không đặt điểm chờ ngay giữa sân. Người khác đứng sát điểm sinh cũng chặn lần sinh đó. Cần nền chắc, đủ khoảng trống và chưa chạm giới hạn quái. Khi đã có boss, tọa độ chỉ tâm sân, không theo dõi vị trí di chuyển của boss.

**Phạm vi đo** · [DensProbe](probe/DensProbe.java) gọi đường sinh thật trên Paper localhost bằng vị trí giả lập. Lượt đầu kiểm tra 28 sân, loại vị trí chưa được phép, lệch cao 13 và có người tại tâm. Từng sân có một quái đúng mã khi người đủ điều kiện đứng cách 31 khối. Sau khi thu hồi quái bằng hàm retire, thử sinh lại ngay và sau restart sạch. [Đối chiếu](../../tools/m4/audit_dens.py) · [Bằng chứng](dens-paper.json). Không chờ hết 10 phút, không giết quái lấy thưởng, không kiểm đường đi của AI hoặc hiển thị client. Nền thử tạm được trả lại sau từng sân.

JAR `EE2695864041B974E8A4D1342D1CD67E506219423CE7322D8A97B2E614F4269E`. 479/479 tập trung, 1.806/1.806 hồi quy. Quy tắc chọn sân được kiểm ngoại tuyến trong HuntDirectoryQuestTest. Phần dưới ghi nhận các phiên bản trước khi bổ sung đồng hồ sân.

[Tọa độ và kích thước nền của từng sân](MINI_PADS.md)

## Kiểm tra 35 bước qua dịch vụ Paper và SQLite

[Kết quả hai lượt](journal-paper.json) · [Hồ sơ thử](probe/JournalFixture.java) · [Phép thử](probe/JournalProbe.java) · [Đối chiếu](../../tools/m4/audit_journal.py)

Dùng lại JAR A074F95E…30D5E của lượt kiểm tra bên dưới. Hồ sơ thử cấp 50, đời 1, đủ nguyên liệu, có một mũ T7 qua dịch vụ rèn và nâng trong fixture. Fixture dùng bộ nhận giả lập và kết quả nâng xác định. Khi bắt đầu chưa có bản ghi nhiệm vụ hoặc hạ quái. Không chỉnh SQL, không có vật phẩm trên client.

| Mốc | Bước đã trả | Biên nhận hạ quái | Ấn | Vàng |
|---|---:|---:|---:|---:|
| Trước Paper | 0 | 0 | 0 | 38.000 |
| Dừng sạch sau mini boss đầu tiên ở Aetherion | 33 | 137 | 6 | 91.952 |
| Đọc lại và gửi trùng sự kiện đầu | 33 | 137 | 6 | 91.952 |
| Sau mini boss thứ hai, Guardian và trả nhiệm vụ | 35 | 139 | 7 | 106.507 |

Mốc gửi trùng kiểm tra ngay trong dịch vụ bằng cùng mã biên nhận, số vàng và bộ đếm 1/2. Số bước, ấn và tổng biên nhận đối chiếu ở hai bản lưu khi dừng. Không ghi đè giao dịch cũ. 139 sự kiện duy nhất đều khớp một bản ghi nhiệm vụ và một biên nhận vật liệu. Các dòng đã giao có đúng chủ, đời và SHA-256 payload. Số dư vàng, vật liệu và đá khớp tổng phần thưởng. Trang bị không đổi. Mở đúng bảy tầng.

Chỉ dẫn lấy từ nhật ký đã lưu, gồm 37 lần tra. Sau restart, bước 4 tầng 7 vẫn báo còn một mini boss. Khi đủ số lượt, chỉ dẫn chuyển sang NPC. Vị trí tra là X/Z 0,0. Kịch bản chọn loài hợp lệ đầu tiên của mục tiêu, có thể khác loài gần nhất được gợi ý. Hai lần hạ Astral Sphinx có hai mã trận khác nhau. Quy tắc hiện tại đếm lượt, không yêu cầu hai loài khác nhau.

Phép thử gọi dịch vụ trên Paper với dữ liệu trận giả lập, không kiểm di chuyển, NPC được nhấp, sát thương, thời gian hồi hoặc đăng nhập lại bằng client. Mỗi log có lỗi khóa Yggdrasil trong sandbox ngoại tuyến. RELEASE HOLD.

## Cách dùng

Dùng `/ashen quest` khi ngoài giao tranh tại tầng đã mở. Nếu mục tiêu nhiệm vụ khác với bãi farm theo cấp của `/ashen hunt`, ưu tiên chỉ dẫn nhiệm vụ. Lệnh chỉ đọc nhật ký, không tự trả nhiệm vụ. Gọi lại để cập nhật sau khi hạ quái hoặc di chuyển.

- Bước 2 hiển thị số lượt hạ còn thiếu, tên các loài được tính tại bãi đã chọn và hướng tới lối vào. Khi đủ lượt, xem vật liệu còn thiếu hoặc quay lại NPC.
- Bước 4 ưu tiên tinh anh còn thiếu. Khi đủ tinh anh, chỉ tới tâm sân mini boss gần nhất có loài hợp lệ. Cả hai bộ đếm đủ thì về NPC. Không dự báo mini boss đang sống.
- Lọc theo loài trước, ưu tiên bãi có dải cấp gần nhất, sau đó chọn bãi đang đứng hoặc cổng vào gần hơn. Trong bãi hoặc cách cổng vào tối đa 8 khối, chuyển đích sang tâm bãi. Hướng thẳng theo X/Z chưa xét vật cản. Không dùng chung tiến độ giữa người chơi.

## Kiểm tra nhận ấn trên Paper

[Kết quả](sealroute-paper.json) · [Công cụ đo](probe/SealrouteProbe.java) · [Đối chiếu](../../tools/m4/audit_sealroute.py). Paper 1.21.4 build 232 đọc 7 hồ sơ đã mở thông hành × 7 tầng. Cả 49 kết quả trước và 49 sau restart khớp biên nhận và tọa độ. 16 bảng SQLite giữ nguyên. Hồ sơ đã mở không còn được chỉ tới chỗ nhận ấn. Để kiểm đường đi trước khi nhận, công cụ dựng Visit bước 4 từ biên nhận thật của hồ sơ thử. Chưa có người chơi di chuyển hoặc nhấp NPC trên client.

Lượt đầu công cụ đo thiếu dấu chấm cuối câu tọa độ nên dừng ở Valthera. Lưu log ở `.runtime_sandbox/m4_sealroute/play-probe-punctuation/paper.log`. Chỉ sửa phép so sánh của công cụ trước hai lượt trên. RELEASE HOLD.

## Bằng chứng tra bãi trước đây

[JAR, dữ liệu và kết quả](direction-paper.json) · [Probe](probe/DirectionProbe.java) · [Đối chiếu](../../tools/m4/audit_direction.py)

SHA-256 `A074F95EFE8813CC33C22ECA5029DD94A9815790E438C2B3C632629F94530D5E`. 477/477 tập trung, 1.804/1.804 hồi quy. Kiểm tra ngoại tuyến hai loại mục tiêu ở 7 tầng × 50 cấp, 28 sân mini boss, chuyển sang tâm bãi, thiếu nguyên liệu và bố cục ngoài V4.

Hai lượt Paper 1.21.4 build 232 cùng kết quả. Mỗi lượt đọc 11 trạng thái từ 5 hồ sơ thử qua ValtheraJournal.inspect. Valthera còn 8 lượt ở điểm (95,175) nhận Rừng thông, Ash Boar hoặc Ashen Wolf, lối vào (37,21). Khi đủ lượt và nguyên liệu, chỉ dẫn quay lại NPC. Hai yêu cầu cố ý sai đời và vào tầng khóa bị từ chối với đúng hai ngoại lệ SQLite dự kiến. 16 bảng giống trước và sau mỗi lượt. Lỗi khóa Yggdrasil do chạy offline.

21 trạng thái bước 4 mỗi lượt được dựng trực tiếp bằng Visit để kiểm chuỗi hướng dẫn của menu trên Paper. Chưa chạy bước 4 với nhật ký người chơi thật. Chưa kiểm gõ lệnh trên client, di chuyển hoặc hiển thị chat. RELEASE HOLD.
