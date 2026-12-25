# M4 · Từ Valthera đến Aetherion

[Summit141 · Sân mở, nhiệm vụ Guardian và thưởng Warden](OPEN141.md) · Luật ghép mảnh 138–140 là lịch sử.

[Tra mảnh còn thiếu và tìm lô trên chợ](KEYBOARD140.md)

[Mảnh và hòm săn](FRAGMENTS138.md) · [Quyền mở sân và 28 điểm xuất hiện](LAIR139.md)

[Đối chiếu trao đổi, ký gửi và kho bang](ECONOMY_CONTINUITY.md) · Chín bản lưu thử sau hai lượt Paper của từng luồng.

[Kinh tế bộ T7](ARSENAL_COSTS.md) · Ở cấp 50, bốn hồ sơ dành 88,7% lượt hạ bổ sung cho đá T4 và T5.

[Tự rèn 12 vũ khí theo tầng](ARSENAL.md) · Bốn hành trình Core và SQLite V4. Đã kiểm 42.864 giao dịch mô phỏng, chưa kiểm túi đồ bằng client.

**Bắt đầu tại [Tầng 1 · Valthera](01-VALTHERA.html)** · [Phiếu dựng tầng 1](VALTHERA_BUILD_BRIEF.md) · [Cả bảy tầng](MAP_BUILDER.html) · [Cao độ](GRADE_BOOK.html) · [Mốc cổng](PORTAL_HANDOFF.md)

Mở các tệp HTML trong trình duyệt từ bản dự án trên máy. Người xây map giữ riêng mỗi tầng trong một world, đi qua cổng để đổi tầng. Bố trí đường từ thành đến bãi 1–2, tiếp theo là 3–4 rồi 5–6. Giữ đường ra sân mini boss và Guardian đủ rộng. Dùng [bảng model](MODEL_INDEX.md) để đối chiếu loài theo tầng.

## Kết quả có thể kiểm tra

| Phần | Bằng chứng | Giới hạn |
|---|---|---|
| Địa hình | [Nạp lại 9 world từ ZIP, 563 tuyến, 25 vị trí cổng và điểm đáp](../m5/nexus04/COLD_START.md) | Kiểm trên bản lưu sau Paper. Chưa đi xuyên cổng bằng client. |
| Bãi săn | [42 bãi × 3 cách xếp người](density-paper.json) · [Vị trí sinh](SPAWN_SITES.md) | Phép đo giới hạn số lượng trong một tick. |
| Nhịp sinh | [42 bãi, hai đợt mỗi bãi](HUNT_PACE.md) · [Số liệu](rhythm-paper.json) | Vị trí giả lập, tick thật. Cả 55 quái ở nhóm cuối được thu hồi sau 1.800 tick vắng người. |
| Mật độ trong `/ashen hunt` | [336 menu trên 42 bãi](activity-paper.json) · [Hướng dẫn](QUEST_ROUTE.md) | Đối chiếu 2.016 ô bản đồ trên Paper. Chưa đo độ vừa màn hình client. |
| Quái và boss | [Sổ tay từng loài](FIELD_GUIDE.html) · [Sân Guardian và viện binh](GUARDIAN_FLANKS.md) · [Nhận thưởng](GUARDIAN_RECEIPTS.md) | 23 model riêng mỗi tầng. Chưa xem đủ từng loài qua client. |
| PvP trong trận Guardian | [Quy tắc hai chiều](GUARDIAN_CONTRIBUTION.md) · [35 tổ hợp đội mỗi lượt](trialguard-paper.json) | Kiểm tra điều kiện PvP và chọn mục tiêu trên hai lượt Paper với thành viên mô phỏng. Chưa có đòn đánh từ client. |
| Tiến trình | [Đường nhiệm vụ](QUEST_ROUTE.md) · [Hành trình rèn kiếm](TOWER_JOURNEY.md) | Mẫu qua dịch vụ và SQLite. Mỗi hồ sơ ghi phiên bản JAR tại thời điểm đo. |
| Chia thưởng | [Đội 2–5 người](PARTY.md) · [14 biên nhận, tổng 100 XP](dividend-paper.json) | Dữ liệu nhân vật thử của Valthera, chưa có đội người chơi thật. |
| Chi phí rèn | [Ví đá và vàng](forgewallet-paper.json) | 28 tình huống dựng sẵn và một hồ sơ sandbox. Chỉ đọc, không bấm nâng cấp. |
| Giao diện và quái | [Grip09 cùng BetterModel](VALTHERA.md) · [Hai lượt Paper](packstack-paper.json) | Đã kiểm dữ liệu HTTP và phản hồi mô phỏng. Chưa xác minh hình ảnh trên client. |

## Mốc kiểm thử và phần còn lại

Bản mới nhất [đăng ký khi đầy túi](PARTY.md) `CEA2B0D9B3C05758CDC7EC1DD1D51A62A6DD644A8020ACD119701FE93BD611A5` đạt 292/292 tập trung và 1.892/1.892 hồi quy. [Hai lượt Paper](rallyjoin-paper.json) kiểm tra nền tại mốc đăng ký, lời nhắc trong menu, quyền gợi ý lệnh và từ chối đăng ký sai. Chưa xác minh đăng ký thành công từ client.

Bản [m4_trialseal](GUARDIAN_RECEIPTS.md) `27EA3000ACE44BEB020C3C34ABE7FDF6AE1E923E6D240514DEF3119E0A469F6A` đạt 290/290 tập trung và 1.890/1.890 hồi quy. [Đối chiếu Paper](trialseal-paper.json) xác nhận API cũ ở tầng 1 chỉ đọc thưởng Guardian sau khi có biên nhận. Đã thử trước chiến thắng và sau restart bằng hồ sơ mô phỏng.

Bản [bảo vệ thưởng Guardian](GUARDIAN_RECEIPTS.md) `785D2776848F3AD385293803FBD26EA8640A77E0BD6FA53C714931A0198264FF` đạt 282/282 ca tập trung và 1.889/1.889 hồi quy. [Hai phiên Paper](triallock-paper.json) từ chối 28/28 yêu cầu săn thường dùng mã Guardian. Có 14 biên nhận hợp lệ, giữ nguyên 16 bảng sau khi khởi động lại. Hai ca thoát khi đang chờ thưởng được kiểm riêng bằng SQLite ngoại tuyến.

Bản [tìm vị trí Guardian khi có vật cản](GUARDIAN_FLANKS.md) `518CC200A7E9238737F58E871D3E1D72C5950F420EC4E77B2CC4D6ED17356DD8` đạt 274/274 ca tập trung và 1.886/1.886 hồi quy. Trên nền thử, giữ nguyên 14/14 kết quả tìm chỗ. Tầng 4–7 cần để trống tâm sân.

Bản cách ly PvP Guardian `C963D7F5F8975139F96E799526CE737C6C5C1BA041D0E787EE3FBD3CD1EA3756` đạt 271/271 ca tập trung và 1.883/1.883 ca hồi quy. Cần kiểm tra lại với hai người thật khi mở client M4.

Bản bổ sung thông tin bãi săn `08E4E6FDC155474867AD80C03641D90E06A276DA43370B3849AE24B28B97CDF6` đạt 259/259 ca tập trung, 1.880/1.880 hồi quy. [Đối chiếu](../../tools/m4/audit_activity.py) xác nhận giữ đủ 1.877 ca cũ. Kết quả về nhịp sinh và hai gói tài nguyên bên dưới thuộc bản trước.

JAR dùng cho ví rèn và kiểm tra hai gói có SHA-256 `D99AFB12229528AB65FBF464221ED08F0783F2F69763AC1E0B0219F8DEF81002`. Kết quả offline của bản này gồm 252 ca tập trung và 1.877 ca hồi quy. Không cộng hai nhóm thành tổng số ca riêng biệt. [Công cụ đối chiếu](../../tools/m4/audit_packstack.py) kiểm tra mã nguồn, lớp trong JAR, XML, ZIP, log và 16 bảng SQLite.

1. Trên mỗi bản nhập mới, đối chiếu UID riêng và xác minh lại điểm đáp, vùng an toàn, vị trí NPC và cổng theo [quy trình bàn giao](MAP_HANDOFF.md).
2. Khi được duyệt mở client M4, kiểm đăng nhập, nhận hai gói, hiện đúng quái từng tầng, HUD và trang bị ở cả hai góc nhìn. Kiểm thêm khi thiếu một gói và khi người thứ hai vào cùng world.
3. Đo nhịp săn với người chơi di chuyển và hạ quái thật, đánh boss theo đội và thử tải trong ngân sách riêng. Chưa nghiệm thu production.

**RELEASE HOLD** · Chưa có phê duyệt phát hành.
