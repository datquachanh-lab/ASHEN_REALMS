# 38 ca kỹ năng · Tổng hợp nhiều phiên sandbox

Mã ở hai cột cuối tham chiếu đợt kiểm thử cục bộ. Chi tiết gốc lưu riêng. CC-04 giữ PARTIAL, xem [kết quả BI và BM](../../SCALE_04B_REVIEW.md).

| Ca | Kết quả | Offline | Phạm vi và giới hạn |
|---|---|---|---|
|DMG-01|PASS|51|51–52. Tầm, góc, tường, có và tháo kiếm. ImpactId đo riêng ở 52.|
|DMG-02|PASS|—|52–54. Đổi hướng, rời tầm, tiêu ba tầng khi hụt, choáng và mark.|
|DMG-03|PASS|W|54. Mob DEF 10/30. AC đo PvP hai chiều DEF 57,81/16,8 trong và sau hạn giảm DEF.|
|DMG-04|PASS|—|30,52. Hai đích phụ cùng cast có tỷ lệ chí mạng/thường 1,5. Không suy phân phối RNG.|
|DMG-05|PARTIAL|—|52. Click nhanh, thiếu giữ phím và sweep.|
|DMG-06|PASS|51|51–52. Thứ tự, giới hạn đích, biên nón. Hoán vị đầy đủ chỉ offline.|
|CC-01|PARTIAL|AB|30,55–56. Thiếu ngắt cast thật của mob.|
|CC-02|PASS|AB, AM|55 và BD. Boss, break và đích miễn STUN riêng. Poise vẫn có thể vỡ.|
|CC-03|PARTIAL|56,U,AB|56–57. Một nguồn 1,2 → 0,6 → 1,2 s. Y2 đạt chuỗi đa nguồn, còn thiếu đúng hạn miễn và hành vi đích.|
|CC-04|PARTIAL|U,V|57. Caster thoát hai lần. BE–BF. Đích rời dọn cả hai trong tick. BF lệch khi nguồn rời, BI sửa khi nguồn rời, BM đồng bộ và giải trừ trong mẫu. Chưa kiểm đăng nhập lại trong hạn.|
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
|ADM-01|PARTIAL|X tĩnh|BA. Đủ 7 ô cũ trong LOADING và TICKET, gọi hàm input trên Paper. Thiếu click thật, đích và đo sát thương trực tiếp trong cùng mẫu.|
|ADM-02|PARTIAL|X|30. READY trong managed. Thiếu sai tay, safe và ngoài vùng trên Paper.|
|ADM-03|PARTIAL|44|46. Quit trong windup, hoàn STA. Không thấy callback muộn qua epoch trên Paper.|
|ADM-04|PARTIAL|AO (CD)|AZ. Bảy ô bị từ chối chéo đời trên Paper. Chưa đo quyền cast, custody và Weapon Power với người chơi thật.|
|ADM-05|PASS|—|30. Timeout tự nhiên 201 tick và vào lại, chưa đo liên tục HP.|
|ADM-06|PARTIAL|AF|30. Giải phóng ô ở phiên mới, thiếu cursor liên tục và cùng phiên.|
