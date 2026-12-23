# Summit130 · Ví Lò Rèn và nguyên liệu nhiệm vụ

**Sửa thông tin sai ở Summit128.** Số cuối trong `mat_floor_03` là mã vật liệu. Gỗ Cổ Thụ và Tinh Thể Linh Hồn đều ở Tầng 2. Dòng ví cũ khiến người chơi hiểu nhầm cần sang Tầng 3 và 4 để làm nhiệm vụ Sylvaris. Bảng mới lấy tên và tầng từ [items.yml](../../src/main/resources/config/items.yml), giữ riêng từng số lượng và chỉ hiện nguyên liệu đang có. Không chuyển đổi số dư, không thay tỉ lệ rơi hoặc yêu cầu nhiệm vụ.

**Tra nhanh.** Khi người chơi mở `/ashen hunt`, việc dựng bảng cục bộ từng chiếm lượt tra cứu trong hai giây. Bây giờ có thể chọn Ví đồ hoặc Thưởng ngay khi mở. Các lần đọc liên tiếp vẫn phải cách nhau hai giây. Sau khi mở bảng, kết quả cũ đến muộn không còn hợp lệ. Hai mốc thời gian đều được xóa khi kết thúc đời hoạt động của người chơi.

[Offline](materials130-offline.json) · 167/167 tập trung, 2.188/2.188 hồi quy. Đã thay kỳ vọng cũ ghi sai tầng trong ForgeWalletTest và thêm đối chiếu từng vật liệu với cấu hình. DirectoryRequestsTest kiểm nút ngay sau mở, giới hạn thời gian, phản hồi cũ và tách hai người.

[Kết quả Paper và restart](materials130-paper.json) · 14/14 vật liệu ở đúng tầng. 100/100 cặp cấp và nguyên liệu lập được tuyến, không phải 100 đường riêng biệt. Mỗi hàng sau là chi phí vật liệu nhiệm vụ thu thập đã đối chiếu với tooltip mẫu.

| Tầng | Cần 4 | Cần 2 |
|---|---|---|
| Valthera | Ashen Iron Shard | Mossy Stone Core |
| Sylvaris | Gỗ Cổ Thụ | Tinh Thể Linh Hồn |
| Khazrund | Hợp Kim Hắc Luyện | Lõi Cổ Ngữ |
| Drak’Gor | Ancient Beastbone | Primal Essence |
| Noctharis | Grave Metal | Soul Fragment |
| Draconis | Draconic Scale | Elemental Heart |
| Aetherion | Astral Alloy | Divine Essence |

[Đầu đo](../../tools/m6/Materials130Probe.java) dùng số lượng yêu cầu của nhiệm vụ thứ hai mỗi tầng làm dữ liệu hiển thị mẫu. Không ghi ví. Kiểm tên, tầng và số lượng sau khi tuần tự hóa vật phẩm giao diện. Với mỗi cấp trong dải của tầng, đối chiếu gợi ý nguồn rơi và khả năng lập tuyến từ tâm thành. Không đo tỷ lệ thực nghiệm, không đánh quái, không phát thưởng, chưa kiểm nhấp bằng client. RELEASE HOLD.
