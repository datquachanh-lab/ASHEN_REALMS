# ASHEN REALMS · Vũ khí T1 · Atelier 01

![Bảy tộc và mười hai dòng vũ khí](preview/all.png)

## Chọn một tộc

| Tộc | Đặc điểm | Góc nhìn |
|---|---|---|
| Human | Thép sáng, khung vàng cổ, rãnh lam và đá cắt hình thoi | [3/4](preview/human_studio.png) · [Trước](preview/human_front.png) · [Cạnh](preview/human_side.png) · [Sau](preview/human_back.png) |
| High Elf | Lá nhọn, cung cong, ngọc lục, đồng vàng | [3/4](preview/high_elf_studio.png) · [Trước](preview/high_elf_front.png) · [Cạnh](preview/high_elf_side.png) · [Sau](preview/high_elf_back.png) |
| Dwarf | Đầu búa bản rộng, đai đồng, khóa vuông, lõi hổ phách | [3/4](preview/dwarf_studio.png) · [Trước](preview/dwarf_front.png) · [Cạnh](preview/dwarf_side.png) · [Sau](preview/dwarf_back.png) |
| Drakari | Sừng, vảy lửa, thép đỏ và đồng nung | [3/4](preview/drakari_studio.png) · [Trước](preview/drakari_front.png) · [Cạnh](preview/drakari_side.png) · [Sau](preview/drakari_back.png) |
| Beastfolk | Nanh ngà, da nâu và ngọc xanh biển | [3/4](preview/beastfolk_studio.png) · [Trước](preview/beastfolk_front.png) · [Cạnh](preview/beastfolk_side.png) · [Sau](preview/beastfolk_back.png) |
| Umbrakin | Móc lưỡi liềm, thạch anh tím, kim loại tối | [3/4](preview/umbrakin_studio.png) · [Trước](preview/umbrakin_front.png) · [Cạnh](preview/umbrakin_side.png) · [Sau](preview/umbrakin_back.png) |
| Seraphim | Cánh bạc phân tầng, vàng nhạt và lõi sáng | [3/4](preview/seraphim_studio.png) · [Trước](preview/seraphim_front.png) · [Cạnh](preview/seraphim_side.png) · [Sau](preview/seraphim_back.png) |

## Tài sản đề xuất

Mỗi cột trong ảnh từng tộc ứng với một class. Vanguard gồm đại kiếm, trường kiếm, búa chiến. Arcanist gồm pháp trượng, cổ thư, đũa phép. Ranger gồm trường cung, nỏ, song đao. Warden gồm chùy tháp, kích, kiếm rune. Song đao là một model ghép đôi, chưa có cơ chế đánh hai tay. Màu sắc, tỷ lệ và hình dáng đang chờ duyệt. Không tự đổi chỉ số theo tộc.

- Model JSON chỉnh sửa được trong assets/ashen/models/item/atelier. Định nghĩa item ở assets/ashen/items/atelier. Texture pixel RGB 64×64 ở assets/ashen/textures/item/atelier. UV theo đơn vị 0–16. Khối đắp nổi hai mặt dùng chung hình chính, cạnh dùng các ô màu ở cuối atlas.
- [Manifest](manifest.json) ghi hash, kích thước theo block, số khối, số tam giác từ các mặt khai báo và thành phần liên thông từng mẫu. Tổng 7.955 khối, 66.376 tam giác cho cả thư viện. Các ảnh từ JSON và PNG xuất thật, tự căn theo từng mẫu. Không dùng ảnh để suy tỷ lệ tương đối trong tay. Phép so sánh 84 hình chiếu là so sánh tập ô chiếm chỗ, không đo mức độ khác biệt cảm nhận.
- [Trình dựng](atelier.py) dùng Python, NumPy, Pillow, PyYAML và font Windows. Chạy từ bản sao repo nếu cần tái xuất vì chương trình ghi lại đầu ra. Hình khối mới dựa trên 12 dòng Core và biểu tượng smith.png. Không chỉnh tài sản cũ hoặc xác nhận nguồn Drive.
- Chưa nạp vào Paper, chưa kiểm tay trái/phải, hướng cầm, chuyển động kéo cung, nạp nỏ, độ che màn hình hay tải nhiều người. Cần xem riêng các vật bất đối xứng và độ dày cạnh. Chưa gắn model vào stack, chưa bật pack, chưa nghiệm thu RC-19B. RELEASE HOLD.
