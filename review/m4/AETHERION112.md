# Townwalk112 · Sân đấu và bốn đòn của Aetherion

**Kiểm thử offline đã đạt. Chưa mở trận trên Paper. RELEASE HOLD.**

Tại Eternal Nexus, tâm (0,5 / 100 / −33,5), bán kính 14. [Lưới di chuyển](../../src/main/resources/config/eternal_walk_v5.txt) thông 613 ô trong vòng. [Kiểm tra dữ liệu vùng](aetherion112-terrain.json) từ bản sao Summit110b đã dừng cho thấy 709 cột tính cả vành đệm, có nền Y99 và không khí Y100–105. Đèn tại (0,106,−43). Chạy lại bằng `python -B tools/m4/aetherion112.py` trên máy còn bản sao. Cổng và bàn thờ ở ngoài vòng.

| Pha | Đòn | Báo trước (tick) | Cách tránh |
|---|---|---:|---|
| 1 | Ấn thiên tinh | 36 | Đi ra ngoài bán kính 3,5 quanh vị trí đã khóa |
| 2 | Thập tự rạn vỡ | 32 | Đứng cách cả hai trục sáng hơn 1,5 khối |
| 3 | Lõi bùng nổ | 40 | Cách tâm hơn 7 khối |
| 3 | Nhật thực | 46 | Cách tâm dưới 7 khối |

Hai đòn cuối luân phiên. Mỗi pha có 20 tick chuẩn bị. Hình học báo đòn và kiểm tra vị trí khi trúng dùng chung Cast.covers. Cảnh báo chỉ gửi cho người tham gia. Các con số là thông số thử nghiệm.

[Kiểm chứng](aetherion112-offline.json) gồm thử né sau khi khóa vị trí, đổi người trúng, loại đòn cũ khi chuyển pha, tick bị trễ hoặc lặp, biên hình học và luân phiên hai đòn cuối. AetherionFight đã biên dịch, chưa đăng ký vào vòng chạy của server. Chưa xác minh hiệu ứng nhìn thấy, cân bằng hay sát thương thực tế.

Khi kết nối Paper cần đồng bộ HP logic với CombatTarget để một đòn không vượt pha, cô lập mục tiêu và PvP giữa người trong và ngoài đội, thu hồi host khi hủy trận và khôi phục vùng an toàn. Chưa thay đổi quyền hội đồng.
