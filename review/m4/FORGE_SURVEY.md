# Chi phí săn để nâng một món

[Bảng số liệu](forge-survey.tsv) · [Mã mô phỏng](../../tools/m4/ForgeSurvey.java) · [Kiểm tra và xuất bảng](../../tools/m4/forge_survey.py) · [Lò Rèn](NEXUS.md)

## Đọc kết quả

Mỗi dòng là một khu với cấp nhân vật cố định ở đầu hoặc cuối dải cấp. Cột **Săn khu** tính quái thường và tinh anh theo trọng số sinh. Cột **Kèm mini** thay lần hạ thứ 26, 52, 78… bằng một mini boss chọn đều từ bốn sân của tầng. Đây là giả định để so sánh nguồn đồ. Mô phỏng không thay đổi tỷ lệ spawn. Không suy thời gian từ số lượt vì còn khóa sân 600 giây, tranh chấp, quãng đường và thời gian chiến đấu.

- Hai số mỗi ô là trung vị và phân vị 90 của số lần hạ để có đủ chi phí cho đến khi nâng thành công. P90 là mức mà khoảng 90% mẫu không vượt quá. Số 0 nghĩa là trợ cấp đủ, vẫn phải làm nhiệm vụ.
- Mô phỏng một món đã ở bậc tương ứng, chưa có điểm bảo hiểm. Ở tầng 1–6 chỉ cộng vàng và đá hai nhiệm vụ đầu, trừ giá Greatsword ở tầng 1. Không mang số dư tầng trước hay tính thêm loot lúc làm nhiệm vụ. Tầng 7 là phép đo tùy chọn nâng thêm một món T6 với ví rỗng. Người đã có bằng chứng T7 hợp lệ không phải nâng T8.
- Mỗi khu và cấp lấy 20.000 mẫu quái trong khu cùng 20.000 mẫu mini bằng quy tắc chọn cấp, bảng rơi và hệ số chênh cấp của Core. Lấy lại mẫu theo cặp vàng và đá, 2.000 hành trình cho mỗi phương án. Cùng hạt giống trong hai phương án. Không tính mua bán, ghép đá, sự kiện, Guardian, sửa đồ hoặc tăng cấp trong lúc săn.
- Cột đá/100 chỉ tính quái trong khu. **Nút thắt** ghi tài nguyên thường đạt đủ sau cùng trong phương án kèm mini. Mỗi dòng dựa trên cùng một tập mẫu, không dùng chênh lệch nhỏ để xếp hạng khu.

| Tầng | Khu | Cấp | Đá/100 | Săn khu P50 / P90 | Kèm mini P50 / P90 | Nút thắt |
|---:|---|---:|---:|---:|---:|---|
| 1 | Rừng thông | 1 | 4.97 | 0 / 26 | 0 / 26 | Đủ sẵn |
| 1 | Rừng thông | 8 | 2.31 | 0 / 72 | 0 / 26 | Đủ sẵn |
| 1 | Phế tích vịnh | 1 | 6.58 | 0 / 21 | 0 / 21 | Đủ sẵn |
| 1 | Phế tích vịnh | 8 | 2.98 | 0 / 56 | 0 / 26 | Đủ sẵn |
| 1 | Mộ cổ | 1 | 5.74 | 0 / 23 | 0 / 25 | Đủ sẵn |
| 1 | Mộ cổ | 8 | 3.94 | 0 / 35 | 0 / 26 | Đủ sẵn |
| 1 | Bến cảng | 1 | 6.79 | 0 / 21 | 0 / 22 | Đủ sẵn |
| 1 | Bến cảng | 8 | 4.47 | 0 / 29 | 0 / 26 | Đủ sẵn |
| 1 | Rừng tuyết | 1 | 7.52 | 0 / 18 | 0 / 21 | Đủ sẵn |
| 1 | Rừng tuyết | 8 | 5.25 | 0 / 27 | 0 / 26 | Đủ sẵn |
| 1 | Đèo cổ ngữ | 1 | 7.78 | 0 / 16 | 0 / 17 | Đủ sẵn |
| 1 | Đèo cổ ngữ | 8 | 5.42 | 0 / 20 | 0 / 24 | Đủ sẵn |
| 2 | Trảng đom đóm | 9 | 5.54 | 22 / 107 | 23 / 26 | Đá |
| 2 | Trảng đom đóm | 16 | 2.60 | 48 / 233 | 26 / 43 | Đá |
| 2 | Tán hoa | 9 | 5.88 | 23 / 103 | 23 / 27 | Đá |
| 2 | Tán hoa | 16 | 2.64 | 52 / 222 | 26 / 47 | Đá |
| 2 | Đầm bào tử | 9 | 6.75 | 20 / 94 | 19 / 26 | Đá |
| 2 | Đầm bào tử | 16 | 4.49 | 29 / 134 | 26 / 35 | Đá |
| 2 | Lạch rễ | 9 | 6.83 | 19 / 94 | 19 / 26 | Đá |
| 2 | Lạch rễ | 16 | 4.42 | 29 / 135 | 26 / 31 | Đá |
| 2 | Rừng thiêng | 9 | 7.10 | 18 / 84 | 19 / 26 | Đá |
| 2 | Rừng thiêng | 16 | 5.32 | 26 / 115 | 24 / 26 | Đá |
| 2 | Hốc cây mục | 9 | 7.39 | 17 / 80 | 17 / 26 | Đá |
| 2 | Hốc cây mục | 16 | 5.37 | 24 / 113 | 25 / 26 | Đá |
| 3 | Mỏ nhiệt | 17 | 5.45 | 60 / 226 | 26 / 74 | Đá |
| 3 | Mỏ nhiệt | 23 | 3.06 | 112 / 389 | 26 / 78 | Đá |
| 3 | Hang pha lê | 17 | 6.03 | 56 / 206 | 26 / 65 | Đá |
| 3 | Hang pha lê | 23 | 3.27 | 108 / 379 | 26 / 78 | Đá |
| 3 | Xưởng bánh răng | 17 | 6.50 | 50 / 187 | 26 / 58 | Đá |
| 3 | Xưởng bánh răng | 23 | 4.55 | 78 / 273 | 26 / 78 | Đá |
| 3 | Kênh xỉ | 17 | 6.08 | 56 / 207 | 26 / 61 | Đá |
| 3 | Kênh xỉ | 23 | 4.22 | 78 / 287 | 26 / 78 | Đá |
| 3 | Hầm cổ ngữ | 17 | 7.12 | 51 / 182 | 26 / 61 | Đá |
| 3 | Hầm cổ ngữ | 23 | 5.33 | 65 / 225 | 26 / 70 | Đá |
| 3 | Thành máy | 17 | 7.53 | 47 / 155 | 26 / 52 | Đá |
| 3 | Thành máy | 23 | 5.49 | 63 / 226 | 26 / 69 | Đá |
| 4 | Cồn bọ cạp | 24 | 5.62 | 134 / 428 | 52 / 130 | Đá |
| 4 | Cồn bọ cạp | 30 | 3.25 | 212 / 719 | 52 / 163 | Đá |
| 4 | Đồi hóa thạch | 24 | 6.11 | 112 / 391 | 52 / 123 | Đá |
| 4 | Đồi hóa thạch | 30 | 3.57 | 190 / 648 | 52 / 158 | Đá |
| 4 | Khe xương | 24 | 6.24 | 112 / 377 | 52 / 114 | Đá |
| 4 | Khe xương | 30 | 4.25 | 167 / 548 | 52 / 145 | Đá |
| 4 | Trại săn | 24 | 6.33 | 111 / 367 | 50 / 117 | Đá |
| 4 | Trại săn | 30 | 4.42 | 166 / 543 | 52 / 146 | Đá |
| 4 | Đất tế | 24 | 7.08 | 101 / 339 | 44 / 117 | Đá |
| 4 | Đất tế | 30 | 5.12 | 135 / 469 | 52 / 131 | Đá |
| 4 | Vách máu | 24 | 7.27 | 103 / 330 | 46 / 108 | Đá |
| 4 | Vách máu | 30 | 5.86 | 124 / 394 | 52 / 130 | Đá |
| 5 | Nghĩa địa chuông | 31 | 5.62 | 283 / 863 | 97 / 328 | Vàng |
| 5 | Nghĩa địa chuông | 37 | 3.17 | 465 / 1455 | 130 / 441 | Vàng |
| 5 | Mộ thất | 31 | 5.92 | 250 / 788 | 94 / 296 | Vàng |
| 5 | Mộ thất | 37 | 3.52 | 395 / 1267 | 130 / 429 | Vàng |
| 5 | Phố sương | 31 | 6.65 | 231 / 688 | 91 / 298 | Vàng |
| 5 | Phố sương | 37 | 4.30 | 364 / 1085 | 117 / 384 | Vàng |
| 5 | Hẻm linh hồn | 31 | 6.12 | 256 / 739 | 94 / 291 | Vàng |
| 5 | Hẻm linh hồn | 37 | 4.52 | 352 / 1070 | 120 / 416 | Vàng |
| 5 | Giáo đường | 31 | 7.30 | 198 / 631 | 84 / 273 | Vàng |
| 5 | Giáo đường | 37 | 5.36 | 300 / 870 | 104 / 338 | Vàng |
| 5 | Tháp tử thần | 31 | 7.41 | 211 / 614 | 84 / 266 | Vàng |
| 5 | Tháp tử thần | 37 | 5.38 | 293 / 850 | 104 / 364 | Vàng |
| 6 | Sườn dung nham | 38 | 5.65 | 662 / 1515 | 260 / 598 | Vàng |
| 6 | Sườn dung nham | 45 | 2.83 | 1319 / 3092 | 416 / 957 | Vàng |
| 6 | Hồ tro | 38 | 6.08 | 609 / 1420 | 260 / 593 | Vàng |
| 6 | Hồ tro | 45 | 3.08 | 1117 / 2793 | 390 / 936 | Vàng |
| 6 | Vách băng | 38 | 6.24 | 609 / 1401 | 249 / 572 | Vàng |
| 6 | Vách băng | 45 | 4.46 | 816 / 1925 | 329 / 757 | Vàng |
| 6 | Trụ sét | 38 | 6.22 | 615 / 1411 | 251 / 572 | Vàng |
| 6 | Trụ sét | 45 | 4.34 | 835 / 2021 | 328 / 754 | Vàng |
| 6 | Thung lũng lửa | 38 | 7.11 | 528 / 1202 | 236 / 547 | Vàng |
| 6 | Thung lũng lửa | 45 | 5.04 | 705 / 1723 | 304 / 702 | Vàng |
| 6 | Đỉnh bão | 38 | 7.42 | 487 / 1181 | 234 / 546 | Vàng |
| 6 | Đỉnh bão | 45 | 5.04 | 688 / 1704 | 250 / 700 | Vàng |
| 7 | Đảo sao | 46 | 5.51 | 722 / 1606 | 208 / 458 | Vàng |
| 7 | Đảo sao | 50 | 3.85 | 986 / 2301 | 260 / 572 | Vàng |
| 7 | Vườn thiên giới | 46 | 6.09 | 638 / 1447 | 208 / 446 | Vàng |
| 7 | Vườn thiên giới | 50 | 3.88 | 1040 / 2269 | 260 / 571 | Vàng |
| 7 | Đài quan sát | 46 | 6.56 | 557 / 1343 | 202 / 442 | Vàng |
| 7 | Đài quan sát | 50 | 4.53 | 820 / 1973 | 256 / 557 | Vàng |
| 7 | Thềm trăng | 46 | 6.57 | 601 / 1337 | 208 / 442 | Vàng |
| 7 | Thềm trăng | 50 | 4.29 | 853 / 2033 | 250 / 559 | Vàng |
| 7 | Vành hoàng đạo | 46 | 6.33 | 628 / 1406 | 208 / 442 | Vàng |
| 7 | Vành hoàng đạo | 50 | 5.26 | 755 / 1681 | 234 / 507 | Vàng |
| 7 | Cổng nhật thực | 46 | 6.69 | 581 / 1331 | 202 / 437 | Vàng |
| 7 | Cổng nhật thực | 50 | 5.39 | 717 / 1648 | 233 / 499 | Vàng |

## Kiểm tra chi phí và bảo hiểm

Tỷ lệ áp dụng cho từng lần thử trước bảo hiểm. Khi đủ số lần trượt liên tiếp ở bậc đích, lần tiếp theo thành công. Chi phí tối đa trong bảng là tổng cho một lần lên bậc, trước khi trừ trợ cấp.

| Bậc | Thành công | Lượt tối đa | Đá tối đa | Vàng tối đa | Đá hỗ trợ | Vàng hỗ trợ ròng |
|---|---:|---:|---:|---:|---:|---:|
| T1 → T2 | 85% | 4 | 8 | 800 | 2 | 300 |
| T2 → T3 | 70% | 5 | 15 | 2000 | 2 | 900 |
| T3 → T4 | 55% | 6 | 24 | 4800 | 2 | 1350 |
| T4 → T5 | 40% | 7 | 35 | 10500 | 2 | 1800 |
| T5 → T6 | 25% | 9 | 54 | 27000 | 2 | 2250 |
| T6 → T7 | 15% | 11 | 88 | 66000 | 2 | 2700 |

## Đề xuất kiểm chứng

Ở Đỉnh bão cấp 45, đá đạt đủ sau cùng trong 1963/2.000 mẫu chỉ săn khu. Khi kèm mini, vàng đạt đủ sau cùng trong 1838/2.000 mẫu. Cần đo riêng thời gian đi lại, chờ sân và thời gian hạ quái ở Draconis trước khi đổi chi phí. Việc thêm mini có thể giảm số lượt nhưng chưa chứng minh giảm thời gian thực.

Đã chạy hai lượt độc lập cùng hạt giống 763144059, kết quả trùng từng byte. Kiểm cấu hình và lớp Core tại bản m4_supply. Mô phỏng ngoại tuyến, không xác nhận tỷ lệ quan sát trên client. RELEASE HOLD.

- JAR đối chiếu `c637057ff5d8a189134a6c8a6336475d861c4362b008f3104eb59db3610c7ff2`
- Mã đo `49a8affb733868518c0f760ebf4962ae2ec5a4326b2aab0d9ec5d81c91e3e30a`
- TSV `01d971bd2a80f43f06ba32c7f7831727321947335ed5580e5cf9a0f9684330ab`
