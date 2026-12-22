# Townwalk57 · Kỹ năng khi đi đội

## Điểm đáp Nexus đã đối chiếu

Ngày 22/12/2026, bản 57 dùng JAR `f909d86542db5ef167446337a925c6eb64df3667eb6b5a0cebdddf3aaf6a0bd1`. Bản sao Townwalk46 có hai hồ sơ ở Y=141 trước khi vào. Hai bản ghi `logged in with entity` của Paper xác nhận hai điểm đáp khác nhau trong `world_nexus`.

| Nhân vật | Giờ và tọa độ từ Paper | Đối chiếu ảnh F2 lưu cục bộ |
|---|---|---|
| Scale04A | 18:58:24 · (0.5, 100, 12.5) | `2026-12-22_18.58.26.png` · quảng trường có tuyết, không bật F3. |
| Scale04B | 18:58:30 · (2.5, 100, 12.5) | `2026-12-22_18.58.31.png` · F3 khớp ba tọa độ, biome taiga. |

Ảnh A có trước khi B vào. Không dùng hai ảnh này để xác nhận góc nhìn đồng thời ở cả hai phía, hành trình cổng hoặc hiệu ứng kỹ năng.

## Phiên bổ sung 19:13–19:15 ngày 22/12/2026 · PASS trong mẫu, riêng ngưỡng khoảng cách PARTIAL

Đã kiểm đúng JAR 57 nêu trên. Bốn đoạn game OBS 1280×720, khoảng 30 fps, góc A bên trái và B bên phải. Giải mã tuần tự 962 khung, dò màu trên vùng quan sát, kiểm trực quan chuỗi khung quanh đòn ở cả hai góc. Đếm từ 0 trong từng đoạn. Tiêu chí là dải chém riêng của A. Chuyển động tay, hạt và màu nền không đủ để tính là dải chém.

| Đoạn QA57 | Khung đối chiếu | Kết quả quan sát |
|---|---|---|
| baseline_party_setup · 398 | A có vệt 121–124 và 175. B được kiểm quanh hai đòn, gồm 117–131 và 169–184. | PASS trước đội. B thấy tay A vung, không thấy dải. |
| party_near_heavy · 333 | 45–49, 91–95. Trọng kích 112–123. | PASS trong đội ở gần. Dải ngang vàng cam hiện trên B. Cung cam Trọng kích hiện trên cả hai, A hiện ô 3 và CAST heavy_strike 0.5s ở khung 115. Không tính đòn đã bắt đầu khi clip mở. |
| party_far · 160 | A có vệt 63–66 và 109–112. Kiểm cả hai nhịp vung phía B tại 56–75 và 103–122. | B thấy vung tay, không thấy dải. Kiểm riêng giới hạn khoảng cách PARTIAL vì B đã vào vùng an toàn. |
| after_leave · 71 | A có vệt 23–24. B thấy vung tay trong đoạn 16–33, không thấy dải. | PASS một đòn sau rời đội. Loại đòn khung 70 vì clip kết thúc. |

Paper ghi A/B vào Valthera lúc 19:13:37/40, cách nhau khoảng 5,65 khối. A tạo đội 19:14:16, mời 19:14:17, B nhận 19:14:20, xem danh sách 19:14:23, rời 19:15:12. A/B thoát 19:15:22/24. Cự ly xa khoảng 17,94 khối theo tọa độ Skydive, không có phép đo khoảng cách từng tick. Không ghép thời gian clip cắt thành đồng hồ server liên tục.

Đối chiếu bản 57: `PaperSkills.trailViewers` và `PartyManager.supportLink` kiểm đội ngoài Guardian. `SpellDisplays.eligible` và `SpellAudience.Ticket.valid` yêu cầu tầm nhìn, liên kết, phiên hợp lệ và khoảng cách 3D ≤16 khối. `CastCue.tick` gọi `restrict` trong thời gian vệt tồn tại. Kết quả phù hợp với bộ lọc. Không suy ra vệt phải hiện đủ số khung tương ứng với 4 hoặc 10 tick.

**Chưa chứng minh bằng clip** đòn mới sau khi từ xa quay lại gần mà vẫn cùng đội, ngưỡng chính xác 16 khối và việc rút quyền giữa một đòn. **NOT_RUN** cho tia trúng đích, sát thương, phần thưởng, giới hạn hai đòn đồng thời, Guardian và class khác. Không dùng kết quả này nghiệm thu bản 58–60. Không đưa video lên kho mã.

### Đối chiếu ranh giới Dawnwatch

Đọc lại layout V4 bằng `Valthera.load` của JAR 57. Tâm thành X/Z (95, 175), bán kính 120. A cách tâm 130,28 khối, B gần 125,67, B xa 115,51. `TowerSanctuary.safe` trả về đúng trong thành. `PaperSkills.fieldSupport` và `PaperParty.supportLink` loại người trong thành dù còn trong đội. Hai cơ chế đều có thể giải thích clip xa. Phép đo không tách riêng được giới hạn 16 khối.

Để kiểm riêng cự ly, giữ A ở X=46,13 Y=66 Z=54,23. B đứng cùng X/Y, thử Z=48,23 rồi 36,23 rồi trở lại 48,23. Đó là 6 → 18 → 6 khối, ngoài thành cả ba lần. Kiểm bản lưu thấy nền ở Y=65 và khoảng trống Y=66–68 dọc cột X=46, Z=36–54. Cần kiểm tầm nhìn thực tế trước khi đánh. Đây là tuyến đề xuất, chưa chạy. Các điểm này nằm ngoài bãi chia XP. Bãi 1 thực tế có tâm X/Z (20, −50), cấp 1–3.

### Sau khi Paper tự dừng

19:27:39, mã thoát 0. SQLite kiểm toàn vẹn đạt, SHA-256 `137e74b8bfd54d7f380467a306377443c84cc9de50eb8d00eade87ab0331fefc`. So với bản sao nguồn 46, hai hồ sơ chỉ khác updated_at. Đời nhân vật, số dư vật liệu, ba biên nhận và danh sách chợ giữ nguyên. Cả hai là Vanguard cấp 1, đã qua hướng dẫn, XP 0. Hai playerdata lưu tại Valthera. Chưa kiểm chia XP khi hạ quái thật.

## Phiên đầu ngày 22/12/2026 · PARTIAL tại thời điểm kiểm

Các mốc giờ Việt Nam dưới đây thuộc bản 57. Hai client đánh vào không khí. Lệnh trong log chứng minh thời điểm gửi yêu cầu. Phản hồi 2/5 và hiệu ứng động dựa trên quan sát trực tiếp của Skydive.

| Hạng mục | Kết quả và giới hạn |
|---|---|
| Điểm đáp | PASS trong mẫu A vào trước, B vào sau theo tọa độ Paper ở trên. |
| Valthera | F2 lúc 19:05:37, 19:05:40 và 19:06:19 cho thấy khu thử ở `minecraft:floor_01_valthera`. Ảnh cuối có Scale04A và thanh xanh ghi Scale04A 100%. |
| Tổ đội | A tạo đội 19:05:50, mời B 19:05:52, B nhận 19:05:55, xem đội 19:05:57, rời 19:06:43, được mời lại 19:06:59 và nhận 19:07:01. Skydive thấy 2/5. |
| Đòn thường gần | B thấy vệt cam ở khoảng 5,3–5,7 khối khi cùng đội và thấy lại khi trở về gần. Chờ đối chiếu hướng và thời điểm hai góc. |
| Trước đội, ngoài tầm, sau rời đội | PARTIAL. B không thấy vệt trong các khung quan sát. Hai vị trí X/Z (46,130 / 54,232) và (60,700 / 64,700) cách nhau khoảng 17,94 khối nếu A đứng yên. Hai ảnh cách nhau 39 giây, không xác nhận cự ly lúc đánh. Vệt chỉ kéo dài 4 tick. Chưa kết luận bộ lọc hoạt động đúng hay sai. |
| Trọng kích | Sau khi vào lại đội, A dùng ô 3 bằng chuột phải. Skydive thấy hiệu ứng ở cả hai góc, A hiện `CAST heavy_strike 0.5s` và STA 94. Chưa xác minh riêng tia trúng đích hoặc chi phí từ một số dư. |
| Kết thúc | Paper ghi A rời lúc 19:07:17, B lúc 19:07:20. |

**NOT_RUN** cho sát thương thật, tia xác nhận khi trúng, Guardian, class khác và giới hạn hai đòn đồng thời. Không có giao dịch theo báo cáo. Chưa đối chiếu video. Chỉ dùng đoạn game đã cắt, giữ trọn nhịp trước, trong và sau mỗi đòn ở hai góc.

## Kịch bản Skydive

Mục tiêu là xác minh hai góc nhìn trong cùng một trận. Chỉ chạy khi được báo đúng sandbox 57 sẵn sàng. Không dùng phiên 52R để đánh quái. Không cần mở thêm client ngoài hai nhân vật thử A và B.

## Một tuyến thử

1. **Nexus.** A vào trước và đứng yên, B vào sau. Chụp F3 cả hai. Kỳ vọng đáp xuống nền an toàn cạnh đồng hồ, không trùng ô. Ghi nhận trên bản 57 riêng với ca chưa chạy ở bản 53.
2. **Tới đường dẫn bãi 1.** Cả hai qua cổng Valthera theo `/ashen tower`. Từ Dawnwatch theo đường bắc hướng X=95, Z=60, rẽ về X=45, Z=52. Đây là mốc đường theo [tuyến bãi quái](../../src/main/resources/config/farm_roads_v4.json), ngoài vùng chia XP. Chỉ dùng kỹ năng ở ngoài vùng an toàn. Không ép spawn quái hoặc giao dịch.
3. **Trước khi lập đội.** A đứng cách B 4–6 khối, hai người thấy nhau. A dùng đòn thường. Quay cả hai góc. B có thể thấy tay vung và hạt của game nhưng chưa thấy dải chém riêng của A.
4. **Trong đội.** A dùng `/ashen party create`, `/ashen party invite Scale04B`. B dùng `/ashen party accept Scale04A`. Xác minh 2/5. Lặp lại cùng đòn, sau đó thử Trọng kích khi sẵn sàng. Cả hai cần thấy cùng hướng vệt 3D. Tia xác nhận trúng đích vẫn riêng cho người đánh. Không dùng hiệu ứng để suy ra sát thương hoặc phần thưởng.
5. **Giới hạn hiển thị.** Nếu an toàn, B lùi ra 18–20 khối, A đánh lại. B không còn thấy dải sáng. B về gần, đòn mới được thấy lại. Sau khi B rời đội, cùng cự ly gần không còn thấy dải sáng của A. Không cần đi sâu vào bãi nếu gặp nguy hiểm.
6. **Kết thúc.** Chờ hết hiệu ứng rồi ngắt kết nối. Gửi giờ, thế giới, vị trí, tên kỹ năng, clip ngắn từ hai bên và các ca chưa đủ điều kiện. Không thấy hiệu ứng ở một ảnh tĩnh chưa đủ kết luận vì đòn thường chỉ kéo dài 4 tick.

## Phạm vi

- 16 khối tính cả chiều cao và tối đa hai đòn đồng đội đồng thời trên một người xem. Tầm nhìn trực tiếp, theo dõi thực thể, phiên nhân vật và liên kết tổ đội hoặc trận Guardian phải còn hợp lệ. Không chia sẻ khi ở vùng an toàn ngoài trận. Trạng thái thi triển định danh người xem ngay từ đầu, không phát lại đòn đang diễn ra cho người vừa vào.
- Chưa chứng minh đường truyền, hiệu ứng khi chiến đấu đông người hoặc giới hạn hai đòn bằng hai client. Các ca Guardian và class chưa có nhân vật phù hợp giữ NOT_RUN. [Kịch bản V01–V04](SKYDIVE55.md) còn giá trị cho phần ngoại hình. Bản 57 thay đổi chính sách nhìn thấy hiệu ứng so với 55–56.
