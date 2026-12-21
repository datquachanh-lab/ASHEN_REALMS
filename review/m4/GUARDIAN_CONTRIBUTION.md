# M4 · Model riêng từng tầng và đóng góp Guardian

## Cảnh báo ra ngoài sân khi đang đấu

Khi đồng đội vẫn duy trì trận, người vượt biên nhận lời nhắc riêng. Sau khi trở lại hợp lệ 20 tick liên tục, người đó nhận một xác nhận. Khoảng chờ này chỉ áp dụng cho tin nhắn. Việc xét đóng góp và phát thưởng tiếp tục dùng trạng thái thực tế ngay khi hạ boss. Nếu không còn ai hợp lệ, trận đóng. Khi đội nhận được kết quả thắng và một người đang ngoài sân, người đó được giải thích vì sao không được xét thưởng.

Chỉ gửi trong đúng world, phiên, mạng sống và đời nhân vật còn online ở Survival. Không gửi cho toàn nhóm, không chuyển thông báo qua lần đăng nhập mới. Người ở trong sân nhưng chưa đủ điều kiện khác không bị báo nhầm là đã ra ngoài. Danh sách tham gia Guardian đã khóa lúc bắt đầu. Rời nhóm xã hội sau thời điểm đó và rời khu vực chiến đấu là hai hành vi khác nhau.

[Bằng chứng ngoại tuyến](boundary-offline.json) · [Đối chiếu](../../tools/m4/boundary_check.py) · [Kiểm thử cạnh sân](../../src/test/java/com/ashenrealms/rpg/listeners/GuardianBoundaryTest.java)

JAR `568624fd22cda30e3290eb86c40622204bad00a73cd82faaeed2fdc5588cf78a`. Lượt townwalk13 dừng ở biên dịch test vì tên EMPTY trùng nhau. Sau khi phân biệt tên, townwalk14 đạt 90/90 tập trung, 1.914/1.914 hồi quy, không bỏ qua. So với bản townwalk12 đã kiểm chỉ đường trên Paper, chỉ các lớp GuardianArena và GuardianBoundary cùng lớp con thay đổi. Chưa đo tin nhắn trên client, thao tác rời sân hoặc kết quả giao chiến thật trên JAR mới. RELEASE HOLD.

## Cách ly PvP khi đấu Guardian

[Bằng chứng hai lượt Paper](trialguard-paper.json) · [Kịch bản](probe/TrialguardProbe.java) · [Đối chiếu](../../tools/m4/audit_trialguard.py)

Trước và sau restart, mỗi lượt kiểm 7 tầng × 5 cỡ đội với hồ sơ thử đã có chìa. Mỗi lượt đủ 35 tổ hợp và 770 phép xét tiếp xúc, gồm cả đối chứng hai người ngoài. Xác minh từ chối sai phiên, sai đời và đóng góp của người ngoài. Chấp nhận đóng góp của thành viên rồi từ chối sau khi hủy trận. 16 bảng SQLite V4 giữ nguyên ở ba mốc, cả hai lượt Paper thoát mã 0. Không lấy được khóa Yggdrasil vì sandbox cô lập.

Phép thử dùng dịch vụ xác minh chìa thật trên Paper, truyền kết quả đối chiếu thành viên mô phỏng vào chính sách và bộ chọn mục tiêu. Không phát sự kiện sát thương Bukkit. Chưa xác minh luồng đăng nhập và xác định vị trí người chơi thật.

[Quy tắc sát thương](../../src/main/java/com/ashenrealms/rpg/combat/CombatHits.java) · [Xác định thành viên](../../src/main/java/com/ashenrealms/rpg/listeners/PaperCombat.java) · [Kiểm thử](../../src/test/java/com/ashenrealms/rpg/combat/GuardianIsolationTest.java)

Trước đây, `PaperCombat.policy` chỉ từ chối theo danh sách Guardian nếu bên đánh có đội đang đấu và bên nhận cũng thuộc đội đó. Khi máy chủ cho phép PvP hoặc có ngoại lệ đấu tay đôi, người ngoài và người đang đấu có thể qua được bước kiểm tra này. Đây là phát hiện qua mã nguồn.

Với hai người chơi khác nhau trong world do Core quản lý, xét danh sách Guardian hiện hành của cả hai bên. Nếu một trong hai là thành viên hợp lệ, từ chối tiếp xúc gây hại kể cả khi được phép đấu tay đôi. Vẫn dùng phiên, đời nhân vật, điều kiện còn sống và vị trí trong sân của `GuardianArena.member`. Chỉ đứng trong sân hoặc đang ghi danh chưa đủ để kích hoạt bảo vệ. PvP giữa hai người ngoài giữ chính sách sẵn có. Đòn của boss và hỗ trợ trong đội đi qua quy tắc riêng.

Kiểm thử offline của JAR `C963D7F5F8975139F96E799526CE737C6C5C1BA041D0E787EE3FBD3CD1EA3756` đạt 271/271 ca tập trung và 1.883/1.883 ca hồi quy. Với cận chiến, đạn và sát thương theo thời gian, kiểm tra HP, Poise, đỡ đòn, liên kết bảo vệ và xử lý tử trận. Cùng đòn đó có hiệu lực khi cả hai ở ngoài trận và chính sách PvP cho phép. Kiểm riêng điều kiện chọn mục tiêu kỹ năng trước, trong và sau thời gian bảo vệ.

Phạm vi này không tạo bản sao world, không ẩn người ngoài, không xử lý va chạm vật lý và không cho nhiều đội mở nhiều trận đồng thời trong cùng sân. Chưa kiểm với hai client thật, đạn bay qua lúc bắt đầu trận, plugin PvP khác hoặc sát thương gián tiếp không xác định được người gây ra.

[Bản đồ xây dựng](MAP_BUILDER.html) · [Khu săn](HUNTING_ATLAS.md) · [Bằng chứng](contribution-paper.json) · [Đối chiếu](../../tools/m4/audit_contribution.py)

## Lên cấp khi đang đánh Guardian · 21/12/2026

[Bằng chứng](guardlevel-paper.json) · [Phép đo Paper](probe/GuardlevelProbe.java) · [Đối chiếu](../../tools/m4/audit_guardlevel.py)

Trước đây GuardianArena so cả cấp trong bản ghi thành viên. Khi nhận XP và lên cấp giữa trận, người chơi có thể biến mất khỏi danh sách hiện diện và trận có thể bị hủy nếu không còn ai khác. Sau khi bắt đầu trận, GuardianTrial quy sát thương và hỗ trợ về danh tính đăng ký ban đầu. Phải khớp UUID, phiên, đời nhân vật, lần sống và thế giới. Trước lúc bắt đầu vẫn yêu cầu khớp cả cấp.

Đòn kết liễu có thể được tung trước lúc lên cấp. Cấp lúc tung phải nằm giữa cấp đăng ký và cấp hiện tại. Mỗi người đủ điều kiện dùng cấp của mình khi kết thúc để tính thưởng. Không cộng tự hỗ trợ, không chuyển điểm qua hồi sinh và không xử lý kết thúc lần hai.

Kiểm thử tập trung 108/108, hồi quy 1.849/1.849. Paper 1.21.4 build 232 kiểm bảy tầng hai lần, trước và sau restart sạch. Hai thành viên tổng hợp tăng 49 → 50. Cấp đòn kết liễu là 49 ở phiên đầu, 50 ở phiên sau. Mỗi lần đều có hai người đủ điều kiện ở cấp 50. Ngưỡng thử 1% HP đội hai người từ tầng 1 đến 7 lần lượt là 88, 139, 219, 347, 547, 865 và 1.366. Đã kiểm chìa khóa qua Core, cả 16 bảng SQLite V4 giữ nguyên. Có lỗi lấy khóa Yggdrasil ở môi trường offline. Chưa đo nhận XP tự nhiên, HUD, chiến đấu hay phát thưởng cho người chơi thực trong ca này.

## Thanh đóng góp cá nhân · 20/12/2026

[Bảng tra từng model](MODEL_INDEX.md) · [Kết quả](bosshud-paper.json) · [Phép đo](probe/BosshudProbe.java) · [Đối chiếu](../../tools/m4/audit_bosshud.py)

Khi bật `progression.guardian-minimum-contribution` (mặc định tắt), GuardianArena hiển thị một thanh riêng cho mỗi thành viên trong sân. Thanh vàng ghi số HP được tính, ngưỡng và phần còn thiếu. Hỗ trợ chờ được tách riêng đến khi đồng đội nhận hỗ trợ tự gây đủ sát thương. Thanh xanh nhắc ở lại trong sân. Nhận thưởng còn phụ thuộc vào xác nhận kết liễu, sự hiện diện, đúng phiên và đời nhân vật. Thanh dùng cùng phép tính với bước xét thưởng. Làm mới sau mỗi 5 lần gọi tick của sân, gỡ khi rời hoặc kết thúc trận.

JAR SHA-256 `C2D9E94480E04DDE5A2BE16A31B73872CF9CF084765F3FF3C211835914D328E0`. Đạt 460/460 tập trung và 1.790/1.790 hồi quy, đối chiếu 226 XML và 606 đầu vào. Paper 1.21.4 build 232 kiểm hai BossBar Bukkit chưa gắn người chơi. Một thanh còn thiếu 1 HP khi thanh hỗ trợ chuyển từ 0 sang đủ. Ngưỡng 2.980 trên 297.950 HP. Năm hồ sơ tổng hợp, lượng sát thương và hỗ trợ đưa trực tiếp vào GuardianTrial. Ba biên nhận mới, giữ nguyên 2.296 biên nhận cũ. Đối chiếu 16 bảng sau restart, không cấp trùng. Cả hai lần dừng mã 0. Lỗi lấy khóa Yggdrasil trong sandbox offline. Chưa đo hiển thị, chồng thanh, thao tác rời sân hoặc đánh thật trên client. RELEASE HOLD.

## Quy tắc khi xây map

Mỗi world có 12 loài thường, 6 tinh anh, 4 mini boss và 1 Guardian. Một loài thường có thể xuất hiện ở nhiều bãi của chính tầng đó. Không lấy model của tầng khác thay thế. Khi thiếu tệp, trùng tên hoặc sai SHA-256, bộ hiển thị từ chối gắn model. Giữ nguyên sáu khu săn, bốn sân mini boss và sân Guardian theo tọa độ của từng world.

[Danh mục khóa](../../src/main/resources/config/mob_models.sha256) gắn tầng với ID và SHA-256. [MobModels](../../src/main/java/com/ashenrealms/rpg/world/MobModels.java) kiểm world, loài và ID. [ValtheraVisuals](../../tools/m4/visuals/ValtheraVisuals.java) xác minh tệp khi bật plugin. Khi đổi tài sản phải kiểm lại từ đầu trong sandbox. Chưa xác minh thay model nóng.

## Chuyển thế giới trong lúc sinh quái

[Kết quả và UUID](boundary-paper.json) · [Phép đo Paper](probe/BoundaryProbe.java) · [Đối chiếu](../../tools/m4/audit_boundary.py)

Trước đây bộ lọc dịch chuyển chỉ tra danh sách chiến đấu. Trong lúc xử lý CreatureSpawnEvent và gắn model, quái chưa có trong danh sách đó. Nay [ValtheraHost](../../src/main/java/com/ashenrealms/rpg/world/valthera/ValtheraHost.java) đánh dấu thực thể trong bước khởi tạo của Bukkit, kiểm lại tầng trước khi gắn model. [PaperValthera](../../src/main/java/com/ashenrealms/rpg/listeners/PaperValthera.java) chặn cả sự kiện cổng và dịch chuyển sang world khác của thực thể đã đánh dấu hoặc đã đăng ký chiến đấu.

JAR `bdb94a1bb5fc3062907df47245addc220163d5b1025910179fca667e27b718da`. Đạt 341/341 ca tập trung và 1.772/1.772 hồi quy, 220 XML. Paper 1.21.4 build 232 và BetterModel 2.2.0 chạy trong bản sao localhost. Hai lượt thoát mã 0. Mỗi lượt tạo mới 161 Husk có model, kiểm từng con trước khi đăng ký chiến đấu. Cả 322 UUID khác nhau. Đối chiếu 16 bảng SQLite trước chạy, sau lần dừng đầu và sau restart không thấy thay đổi.

| Phép đo trên bảy tầng | Lượt đầu | Sau restart |
|---|---:|---:|
| Sự kiện cổng do công cụ phát trong lúc sinh, hủy sang sáu tầng khác | 966/966 | 966/966 |
| Gọi teleport thật của Bukkit sang sáu tầng khác, hủy và giữ đúng thực thể tại nguồn | 966/966 | 966/966 |
| Từ chối tạo loài ở sai tầng | 966/966 | 966/966 |
| Dịch chuyển trong cùng tầng thành công | 161/161 | 161/161 |
| Sự kiện cổng đối chứng của Husk Vanilla được phép | 42/42 | 42/42 |

Kiểm tracker tồn tại, đúng ID khi tạo và giữ liên kết sau khi từ chối dịch chuyển. Không còn liên kết sau khi dọn quái. Chưa đo việc tự đi qua cổng tự nhiên, can thiệp của plugin khác hoặc hình ảnh từ client. Không kiểm đăng nhập online, sandbox không lấy được khóa Yggdrasil. RELEASE HOLD.

### Đo tiếp xúc cổng Nether thật

[UUID và SHA-256](crossing-paper.json) · [Phép đo](probe/CrossingProbe.java) · [Đối chiếu](../../tools/m4/audit_crossing.py)

Dùng lại đúng JAR của phép đo trên, cùng Paper, BetterModel và ValtheraVisuals. Trên bản sao riêng, mỗi world có một cổng Nether ở Y 165. Đặt một quái thường bản địa đã gắn model và một Husk Vanilla đối chứng vào cổng. Tắt hành vi tìm đường ở cả hai để chỉ đo cơ chế cổng. Paper tự phát sự kiện. Công cụ không gọi teleport hoặc phát sự kiện thay Paper.

| Quan sát | Lần đầu | Sau restart |
|---|---:|---:|
| Thực thể có sự kiện tiếp xúc cổng | 14/14 | 14/14 |
| Quái bản địa bị chặn, đúng UUID và liên kết model ở tầng nguồn | 7/7 | 7/7 |
| Husk Vanilla rời tầng nguồn, tìm thấy cùng UUID trong world_nexus_nether | 7/7 | 7/7 |

28 UUID khác nhau. Đã dọn các thực thể thử, cả hai lượt dừng mã 0. Dữ liệu 16 bảng SQLite giữ nguyên qua hai lần dừng. Vẫn ghi nhận lỗi lấy khóa Yggdrasil trong mạng cô lập. Chỉ đo tiếp xúc cổng Nether của một loài mỗi tầng. Chưa đo quái tự tìm đường tới cổng, người chơi qua cổng tiến trình, cổng End hoặc hình ảnh client. Các cổng thử không phải yêu cầu xây map.

## Quy tắc thử thách chung cho bảy tầng

Xem [lập đội riêng và ghép công khai](PARTY.md) trước khi đăng ký.

Thành viên phải thuộc nhóm đã xác nhận, đúng đời nhân vật, phiên, mạng sống, cấp và world, còn hợp lệ trong sân lúc hạ boss. Quy mô trận vẫn theo số người đã đăng ký. Sổ thưởng riêng theo trận và người nhận.

Core kiểm đội hình khi chờ, khi nhận kết quả xác minh chìa khóa và ngay sau khi tạo Guardian để phòng thay đổi từ sự kiện sinh thực thể. Đăng ký thiếu người hoặc đổi danh sách sẽ yêu cầu đăng ký lại. Khi trận đã bắt đầu, người rời sân không làm giảm HP hoặc sát thương boss. Người vắng lúc kết thúc không nhận thưởng. Nếu tất cả đều vắng khi kiểm tra, Core đóng trận. Ra rồi quay lại trong cùng mạng sống và phiên khi đồng đội vẫn giữ trận không tự xóa đóng góp.

### Tùy chọn thử nghiệm đóng góp tối thiểu

`progression.guardian-minimum-contribution` mặc định tắt. Bật trong sandbox để thử ngưỡng 1% HP Guardian sau điều chỉnh số người và chặng Tháp Vô Tận, làm tròn lên. Đây là đề xuất để đo cân bằng. Người chơi thấy ngưỡng lúc bắt đầu. Không đổi HP, sát thương, chi phí và các bảng rơi.

- Cộng HP thực đã trừ của Guardian. Đòn kết liễu chỉ tính phần HP bị trừ, không tính sát thương vượt máu. Thiếu chứng cứ đòn kết liễu hợp lệ thì không phát thưởng.
- Cộng HP đã hồi, khiên tăng thực và HP đã chịu thay cho đồng đội có **sát thương trực tiếp** đạt ngưỡng. Người hỗ trợ có thể cộng dồn sát thương và hỗ trợ. Không nối tiếp qua người chỉ đủ điểm nhờ hỗ trợ. Người chịu đòn thay vẫn phải ở sân khi kết thúc. Hỗ trợ trước đó cho đồng đội đã đủ sát thương vẫn tính nếu đồng đội rời sân.
- Mốc tính theo tổng cả trận. Người chạm ngưỡng rồi ngừng đánh vẫn có thể hưởng thưởng nếu đủ các điều kiện khác. Chưa có phép đo trên client về độ khả thi của mốc này với từng lớp.

[Kết quả và biên nhận](minimum-paper.json) · [Phép đo trên Paper](probe/MinimumProbe.java) · [Đối chiếu](../../tools/m4/audit_minimum.py).

JAR `C966548C27B38500566CB97AEA7945A5BFB4582C737D80F1F5946BCA47FEF37F`. Đạt 458/458 ca tập trung và 1.788/1.788 hồi quy. Paper localhost, Aetherion, năm thành viên tổng hợp, 297.950 HP, ngưỡng 2.980. Công cụ gọi dịch vụ Guardian và truyền lượng sát thương, hỗ trợ mô phỏng.

| Thành viên | Đóng góp HP | Nhận thưởng |
|---|---:|---|
| Kết liễu | 2.979 + 1 | Có |
| Gây sát thương | 289.011 | Có |
| Hỗ trợ người gây sát thương | 2.980 | Có |
| Thiếu một điểm | 2.979 | Không |
| Đã rời sân | 2.980 | Không |

Giữ 2.296 biên nhận cũ, thêm đúng ba biên nhận. Lặp cùng mã trận sau restart không cấp lại, đối chiếu cả 16 bảng SQLite khớp lần dừng đầu. Hai lượt tắt mã 0. Sandbox không lấy được khóa Yggdrasil. Chưa đo sự kiện đổi đội trong lúc sinh boss, đăng ký trực tiếp, chiến đấu vật lý hoặc hình ảnh client. RELEASE HOLD.

### Khi tắt ngưỡng tối thiểu

- Đòn kết liễu hợp lệ hoặc sát thương thực lên chính Guardian được tính. Đánh lính không đủ.
- Hồi HP hoặc tăng lượng khiên thực của đồng đội có đánh boss được tính, kể cả hỗ trợ trước đòn đầu của người đó. Hỗ trợ lẫn nhau khi cả hai không đánh boss, tự hồi, hồi vượt trần và thay khiên không tăng dung lượng đều không đủ.
- Danh sách đồng minh chỉ dùng người cùng trận đang hợp lệ. Chặn PvP giữa họ. Guardian Bond hết hiệu lực khi mất liên kết với trận. Giữ điều kiện gốc về khoảng cách, thời lượng và HP.
- Guardian Bond được tính khi người bảo vệ mất HP thay cho đồng đội đã đánh Guardian. Hai phần sát thương phải cùng mã đòn, cùng Guardian và đúng phiên của từng người. Nếu khiên hấp thụ hết phần chuyển sang, riêng lần đỡ đó không tính. Chưa tính riêng giải hiệu ứng hoặc khiêu khích. Chưa đặt ngưỡng sát thương hay thời hạn đóng góp. Người đánh một lần rồi đứng yên đến cuối vẫn có thể nhận thưởng.

## Guardian Bond · 18/12/2026

[Bằng chứng](protection-paper.json) · [Phép đo](probe/ProtectionProbe.java) · Chạy lại đối chiếu bằng `python -B tools/m4/audit_contribution.py --protection` sau khi sandbox dừng.

JAR `e2f76bd8d022dadcdc3d33d25b51e1542445847919345a1790922059468d45fd`. 294/294 tập trung, 1.712/1.712 hồi quy. 563 đầu vào khớp bản đóng gói. Offline dùng kỹ năng thật trong CombatSkillBridge, kiểm đòn trực tiếp, đạn, sát thương theo thời gian, khiên hấp thụ hết và ngắt quan sát.

Trên Paper localhost, nhóm năm hồ sơ tổng hợp có người kết liễu, người gây sát thương, người bảo vệ, người không đóng góp và người rời sân. Probe cấp liên kết thử qua hook của CombatHits, đo đòn 20 thành 15 HP trên đồng đội và 5 HP trên người bảo vệ. Từ chối nguồn khác boss, ghép sai hai đòn và sai phiên. Ba người đầu nhận đúng ba biên nhận mới. Kiểm lại ví, vàng, 2.296 biên nhận cũ, 161 model và 181.286 kết hợp bị chặn. Server dừng mã 0. Lỗi khóa Yggdrasil do môi trường offline. Chưa có client thật kích hoạt Guardian Bond và chưa đo đường nối qua PaperSkills với hai người đang chơi.

## Đợt trước khi bổ sung Guardian Bond · 18/12/2026

Lượt đầu có hai lỗi SoloKitsTest vì thay đổi mục tiêu làm mất liên kết bảo vệ. Đã chuyển sang đối chiếu mã trận và giữ nguyên hai kiểm thử. Lượt cuối 292/292 tập trung và 1.710/1.710 hồi quy. 563 tệp trong src và pom.xml khớp bản đóng gói. JAR SHA-256 `1cf6d07ac1c967e82beb77d36997e6818bbca6e95ae0a027272656f686bb864b`.

Paper localhost kiểm 7 × 161 × 161 tổ hợp qua hàm kiểm quyền sử dụng model. 161 tổ hợp đúng và 181.286 bị chặn. Đã đối chiếu tệp BBMODEL thực với danh mục, phân khu và dữ liệu quái trong JAR. Chưa kiểm hiển thị, chuyển động hay pack trên client.

[Probe](probe/ContributionProbe.java) thử tầng 7 với năm thành viên tổng hợp. Truyền trực tiếp lượng hỗ trợ và sát thương vào GuardianTrial. Người kết liễu, người gây sát thương khác và người hỗ trợ nhận ba biên nhận. Người không đóng góp và người đã rời sân không nhận. Gọi xử lý lại không cấp thêm. Sau shutdown mã 0, SQLite giữ nguyên 2.296 biên nhận cũ, vàng và ví khớp phần thưởng. Lỗi lấy khóa Yggdrasil trong môi trường offline được giữ trong bằng chứng.

Đã kiểm kỹ năng qua CombatSkillBridge offline. Chưa kiểm trận thật với nhiều người chơi, thao tác di chuyển ra vào sân và nhịp kỹ năng trên client. RELEASE HOLD.
