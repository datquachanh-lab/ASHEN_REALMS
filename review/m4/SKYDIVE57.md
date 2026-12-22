# Townwalk57 · Kỹ năng khi đi đội

Mục tiêu là xác minh hai góc nhìn trong cùng một trận. Chỉ chạy khi được báo đúng sandbox 57 sẵn sàng. Không dùng phiên 52R để đánh quái. Không cần mở thêm client ngoài hai nhân vật thử A và B.

## Một tuyến thử

1. **Nexus.** A vào trước và đứng yên, B vào sau. Chụp F3 cả hai. Kỳ vọng đáp xuống nền an toàn cạnh đồng hồ, không trùng ô. Ghi nhận trên bản 57 riêng với ca chưa chạy ở bản 53.
2. **Tới bãi 1.** Cả hai qua cổng Valthera theo `/ashen tower`. Từ Dawnwatch theo đường bắc hướng X=95, Z=60, rẽ về X=45, Z=52. Đây là các mốc X/Z theo [tuyến bãi quái](../../src/main/resources/config/farm_roads_v4.json), không phải tọa độ dịch chuyển. Chỉ dùng kỹ năng ở ngoài vùng an toàn. Không ép spawn quái hoặc giao dịch.
3. **Trước khi lập đội.** A đứng cách B 4–6 khối, hai người thấy nhau. A dùng đòn thường. Quay cả hai góc. B có thể thấy tay vung và hạt của game nhưng chưa thấy dải chém riêng của A.
4. **Trong đội.** A dùng `/ashen party create`, `/ashen party invite Scale04B`. B dùng `/ashen party accept Scale04A`. Xác minh 2/5. Lặp lại cùng đòn, sau đó thử Trọng kích khi sẵn sàng. Cả hai cần thấy cùng hướng vệt 3D. Tia xác nhận trúng đích vẫn riêng cho người đánh. Không dùng hiệu ứng để suy ra sát thương hoặc phần thưởng.
5. **Giới hạn hiển thị.** Nếu an toàn, B lùi ra 18–20 khối, A đánh lại. B không còn thấy dải sáng. B về gần, đòn mới được thấy lại. Sau khi B rời đội, cùng cự ly gần không còn thấy dải sáng của A. Không cần đi sâu vào bãi nếu gặp nguy hiểm.
6. **Kết thúc.** Chờ hết hiệu ứng rồi ngắt kết nối. Gửi giờ, thế giới, vị trí, tên kỹ năng, clip ngắn từ hai bên và các ca chưa đủ điều kiện. Không thấy hiệu ứng ở một ảnh tĩnh chưa đủ kết luận vì đòn thường chỉ kéo dài 4 tick.

## Phạm vi

- 16 khối tính cả chiều cao và tối đa hai đòn đồng đội đồng thời trên một người xem. Tầm nhìn trực tiếp, theo dõi thực thể, phiên nhân vật và liên kết tổ đội hoặc trận Guardian phải còn hợp lệ. Không chia sẻ khi ở vùng an toàn ngoài trận. Trạng thái thi triển định danh người xem ngay từ đầu, không phát lại đòn đang diễn ra cho người vừa vào.
- Chưa chứng minh đường truyền, hiệu ứng khi chiến đấu đông người hoặc giới hạn hai đòn bằng hai client. Các ca Guardian và class chưa có nhân vật phù hợp giữ NOT_RUN. [Kịch bản V01–V04](SKYDIVE55.md) còn giá trị cho phần ngoại hình. Bản 57 thay đổi chính sách nhìn thấy hiệu ứng so với 55–56.
