# Sentinel · Giáp và phụ kiện M3

[Ảnh so sánh bốn class](preview/classes.png) · [Bảy tộc](preview/houses.png) · [Tải thư viện](Sentinel.zip)

Mỗi hàng ảnh đi từ T1 đến T7. Vanguard dùng giáp tấm và sao ngực, Ranger dùng da và mũ trùm, Arcanist dùng men màu và ấn tròn, Warden dùng thép sẫm và mặt nạ kín. Vành miện, lá, bậc thang, sừng, nanh, lưỡi liềm và cánh chim phân biệt các tộc theo thứ tự bên dưới. Chi tiết hai bên dùng chung quy luật tăng bậc nên một số dáng gần nhau ở kích thước nhỏ.

| Tộc | Vanguard | Ranger | Arcanist | Warden |
|---|---|---|---|---|
| Human | [T1–T7](preview/human_vanguard.png) | [T1–T7](preview/human_ranger.png) | [T1–T7](preview/human_arcanist.png) | [T1–T7](preview/human_warden.png) |
| High Elf | [T1–T7](preview/high_elf_vanguard.png) | [T1–T7](preview/high_elf_ranger.png) | [T1–T7](preview/high_elf_arcanist.png) | [T1–T7](preview/high_elf_warden.png) |
| Dwarf | [T1–T7](preview/dwarf_vanguard.png) | [T1–T7](preview/dwarf_ranger.png) | [T1–T7](preview/dwarf_arcanist.png) | [T1–T7](preview/dwarf_warden.png) |
| Drakari | [T1–T7](preview/drakari_vanguard.png) | [T1–T7](preview/drakari_ranger.png) | [T1–T7](preview/drakari_arcanist.png) | [T1–T7](preview/drakari_warden.png) |
| Beastfolk | [T1–T7](preview/beastfolk_vanguard.png) | [T1–T7](preview/beastfolk_ranger.png) | [T1–T7](preview/beastfolk_arcanist.png) | [T1–T7](preview/beastfolk_warden.png) |
| Umbrakin | [T1–T7](preview/umbrakin_vanguard.png) | [T1–T7](preview/umbrakin_ranger.png) | [T1–T7](preview/umbrakin_arcanist.png) | [T1–T7](preview/umbrakin_warden.png) |
| Seraphim | [T1–T7](preview/seraphim_vanguard.png) | [T1–T7](preview/seraphim_ranger.png) | [T1–T7](preview/seraphim_arcanist.png) | [T1–T7](preview/seraphim_warden.png) |

## Phạm vi duyệt

- Mũ, giáp thân, giáp chân, giày, nhẫn và dây chuyền. Dùng chung cho nhân vật nam và nữ. Hình trong túi được dựng từ khối có chiều sâu, chưa phải mô hình mặc trên người. Không ghi đè giáp Vanilla, không thay đổi quyền sử dụng vật phẩm. [KP](../../review/scale-04b/kp/README.md) đã ghép thư viện vào Lò Rèn và vật phẩm qua pack Sentinel tùy chọn.
- [Nguồn](sentinel.py) dùng bảng màu và bộ render của Atelier T1. Chạy `python -B art/atelier_sentinel/sentinel.py` từ gốc dự án trên Windows với Pillow, NumPy và PyYAML. ZIP chứa manifest và tài nguyên rời, chưa phải pack cài trực tiếp.
- SHA-256 ZIP `efcd05422b8aae34fa9896a4ba74a38614aa6a9bdc9b349033492ef20228a2f9`. Đã đọc lại đủ 1.176 định nghĩa, model và texture 64×64 tương ứng. Đối chiếu hash, đường dẫn, UV, khối không chồng nhau và liên thông, giày gồm hai phần. Có 1.164 giá trị hash cho phần elements gồm cả UV, 1.176 texture khác nhau. Tối đa 521 khối/món. Chưa đo thời gian nạp, bộ nhớ hoặc độ rõ trong ô 16 px trên client.
