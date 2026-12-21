# Grip07 · Dựng lại Resource Pack offline

Gói nguồn dùng Foundry, dữ liệu giáp Slate và mã tạo tư thế cầm vũ khí. Không cần thư mục sandbox cũ, Paper, Maven, Minecraft hay kết nối Internet. Không chứa plugin hoặc dữ liệu người chơi.

Môi trường đã kiểm tra gồm Python 3.12.10, zlib 1.3.1, NumPy 2.5.5, Pillow 13.0.0. Giải nén nguyên cây thư mục trên NTFS, chạy tại thư mục chứa ui. Chọn đường dẫn đầu ra mới trên ổ hỗ trợ hard link.

~~~powershell
python -B ui/royal/armature/rebuild_grip07.py out/AshenRoyalRegalia.zip
Get-FileHash out/AshenRoyalRegalia.zip -Algorithm SHA256
~~~

SHA-256 phải là `eb305504a5d7abb46db28f24b3e0b12266b2fee7474236e69553b2962e02e1c7`. Công cụ từ chối ghi đè và chỉ xuất bản khi khớp byte. Không chuẩn hóa xuống dòng trong slate_source. Đổi phiên bản thư viện có thể làm kết quả nén khác đi.

Tệp sentinel.rgba.xz chứa các dòng PNG RGBA8 đã giải nén, có byte bộ lọc 0 đầu dòng, theo thứ tự từ điển của đường dẫn texture trong ZIP. Gồm 196 ảnh humanoid 1344 × 672 và 196 ảnh humanoid_leggings 704 × 352. Công cụ đọc lần lượt từng ảnh, tạo 196 định nghĩa equipment, giữ nguyên ba tệp shader và áp dụng tư thế cho 588 mẫu vũ khí.

Phạm vi kiểm chứng là dựng lại gói bằng byte. Hình ảnh Grip07 trong client chưa kiểm tra. RELEASE HOLD.
