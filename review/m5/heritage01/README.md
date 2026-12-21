# M5 · Bảy tuyến di sản

[Bản đồ](../index.html) · [Điểm tương tác trên Paper](paper.json) · [Đường đi và mã SHA-256](manifest.json) · [Cơ chế](../../m4/HERITAGE.md)

Bộ thử Java 1.21.4. Mỗi ZIP chứa đủ 36 tệp region của một world. Giải nén vào thư mục riêng khi máy chủ thử đã dừng. Giữ đúng tên thư mục từng tầng. Cần môi trường M4 riêng để chạy nhiệm vụ. Không kèm level.dat, plugin hoặc dữ liệu người chơi. Không chép vào world đang dùng, không ghép với schematic cũ.

| Tầng | Map | Mốc | Tuyến đi | SHA-256 ZIP |
|---|---|---:|---:|---|
| 1 | [Valthera](floor_01_valthera.zip) | 3 | 78 | `e3134ca31635f7aceb82c3953b64e5a03aca911c2e984ead80362d3819d15d78` |
| 2 | [Sylvaris](floor_02_sylvaris.zip) | 3 | 75 | `3484eb350d3c06e5623611186048442d14eb62c4b908dafeeaf10144adb31c4f` |
| 3 | [Khazrund](floor_03_khaz_drumm.zip) | 3 | 75 | `cf9cdefa6feb5a772703ab72773d62548ef78cbad895d0427031eda4b5a53408` |
| 4 | [Drak’Gor](floor_04_drakgor.zip) | 1 | 75 | `4dad396f549f96ddc6b80b9fa2431c2dd8a59ef057874a9ef41ecbd6d3ee028c` |
| 5 | [Noctharis](floor_05_noctharis.zip) | 3 | 75 | `5be66c29315557b28ecbfb8fb07a1dbb4d8f8351baf2d5102259c3b1401b0324` |
| 6 | [Draconis](floor_06_draconis.zip) | 3 | 75 | `0ce2653661ab963686a5080da3a8e9b48bb9554128484c40c90a65f4429ef1a8` |
| 7 | [Aetherion](floor_07_aetherion.zip) | 3 | 75 | `dd4f13ace54cb1e33f21d07e0200ab1f91bbcf3163e1a4ba87db7529dd09a0ee` |

## Phạm vi kiểm chứng

Paper localhost đọc 19/19 mốc trên bảy world cùng phiên. Từ ô liền cạnh, tia ngắm cao 1,62 khối chạm đúng mốc. Sau khi dừng sạch, bộ dò đường tái hiện đủ 528 tuyến và các chặng di sản. Đây là phép tìm đường trên khối, chưa đo nhịp chạy 600 tick của Drakari hay thao tác nhấp thật. Tầng 4 có một bục nhận nhiệm vụ, chưa thử hạ Mammoth Brute bằng client.

Tầng 1, 3 và 4 có một ngoại lệ mỗi tầng ở vị trí bục nhận nhiệm vụ. Bục chiếm một ô thuộc khoảng trống quảng trường M4. Đường đi đã kiểm vòng qua bục. Các số đo hình học và sinh quái của bản cũ chỉ áp dụng cho bản cũ. Tầng 5–7 giữ nguyên nội dung region đã duyệt kỹ thuật.

Bản thử dùng JAR M4 trước thay đổi nhãn quê hương. Sandbox offline không lấy được khóa Yggdrasil. Chưa nghiệm thu online, tải hoặc production. RELEASE HOLD.

| Tầng | Khối | X Y Z | Ô đứng đã kiểm |
|---|---|---|---|
| 1 | lectern | 88 66 178 | 88 66 177 |
| 1 | red_banner | -156 70 96 | -156 70 97 |
| 1 | loom | -88 68 122 | -89 68 122 |
| 2 | lectern | -24 70 12 | -24 70 11 |
| 2 | water_cauldron | 144 78 -64 | 143 78 -64 |
| 2 | sea_lantern | 196 68 -112 | 195 68 -112 |
| 3 | lectern | -24 62 12 | -24 62 11 |
| 3 | chiseled_bookshelf | -178 54 54 | -179 54 54 |
| 3 | smithing_table | 88 62 36 | 87 62 36 |
| 4 | lectern | -24 66 12 | -24 66 11 |
| 5 | lectern | -24 70 12 | -24 70 11 |
| 5 | soul_lantern | 132 70 80 | 131 70 80 |
| 5 | bell | 132 94 80 | 131 94 80 |
| 6 | lectern | -24 80 12 | -24 80 11 |
| 6 | magma_block | 148 84 -46 | 147 84 -46 |
| 6 | lodestone | 218 98 -82 | 217 98 -82 |
| 7 | lectern | -24 108 12 | -24 108 11 |
| 7 | amethyst_block | -148 116 -42 | -148 116 -41 |
| 7 | beacon | -224 128 -74 | -224 128 -73 |
