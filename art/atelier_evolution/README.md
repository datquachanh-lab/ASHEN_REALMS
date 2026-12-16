# Atelier · Vũ khí T1–T7

[So sánh](preview/comparison.png) · [Human](preview/human.png) · [High Elf](preview/high_elf.png) · [Dwarf](preview/dwarf.png) · [Drakari](preview/drakari.png) · [Beastfolk](preview/beastfolk.png) · [Umbrakin](preview/umbrakin.png) · [Seraphim](preview/seraphim.png)

Mỗi hàng là một loại vũ khí, đọc từ T1 đến T7. T1 giữ mesh và texture gốc. Các bậc sau thay đường viền, nẹp, đá khảm, họa tiết tộc và hình dáng theo class. Màu sáng trên đá là chi tiết texture. Không thêm chỉ số hay hiệu ứng chiến đấu.

| Class | Ba dòng |
| --- | --- |
| Vanguard | Greatsword, Longsword, Warhammer |
| Arcanist | Staff, Grimoire, Wand |
| Ranger | Longbow, Crossbow, Twin Daggers |
| Warden | Tower Mace, Halberd, Runic Blade |

## Cách dùng trên Java 1.21.4

- Bản cần dùng là [AshenRoyalAtelier.zip](../../ui/royal/AshenRoyalAtelier.zip), gồm UI Compact và 588 ngoại hình. SHA-1 `8ff4d943d24ea680bf4c6d6cdbe8919df9fcd555`. Đặt đường dẫn HTTPS trực tiếp ở `royal-ui.atelier-url` nếu muốn đề nghị pack tùy chọn. Sandbox dùng HTTP trên 127.0.0.1. Không tự yêu cầu pack thứ hai khi server đã có pack riêng hoặc bật R4.
- [Ashen_T1_T7.zip](Ashen_T1_T7.zip) là thư viện model riêng. Chạy `python -B art/atelier_evolution/evolution.py` rồi `python -B ui/royal/build_atelier.py <đường-dẫn-client-1.21.4.jar>` từ thư mục gốc để tái tạo. Đối chiếu lại SHA-1 trong RoyalUi nếu đổi ZIP.
- Lò Rèn dùng tộc hiện tại để xem bản vẽ T1 và tier thực của trang bị đã chọn. Vật phẩm thật mang khóa hình ảnh của chủ sở hữu, giữ nguyên khi người khác nhìn thấy. Chỉ số, quyền sở hữu và tier do Core quyết định. Cầm ở ô vật phẩm không tự kích hoạt bonus RPG. Ô đánh thường là biểu tượng kỹ năng riêng.
- Khi giao đồ, đối soát lúc vào game, trang bị hoặc cập nhật revision, Core đặt chuỗi `ashen:atelier/<tộc>_<class>_<loại>_t<bậc>` tại index 0 của custom model data. Không đè chuỗi của plugin khác. Không đổi material hay ép item_model lên stack thật. Không pack thì giữ hình Vanilla. Không đọc chuỗi này để quyết định nghiệp vụ.
- [KH](../../review/scale-04b/kh) ghi nhận lệch khung ban đầu. [KI](../../review/scale-04b/ki) kiểm lại 14 trang trong thư viện trưng bày sau căn chỉnh. Kiểm tra này chỉ bao phủ icon. Chưa xác minh mọi tư thế, hoạt ảnh kéo cung, góc nhìn người thứ hai hoặc xung đột pack ngoài.
