# ASHEN REALMS – BÁO CÁO CÀI ĐẶT BLOCKBENCH (`BLOCKBENCH_INSTALLATION_REPORT.md`)

**Ngày thực hiện:** 2026-12-06  
**Trạng thái:** **PASS** (Cài đặt & khởi động thành công) / **UNSUPPORTED** (Headless CLI batch export)

---

## 1. Nguồn chính thức & Xác minh gói cài đặt

- **Nguồn chính thức:** `https://github.com/JannisX11/blockbench/releases/tag/v5.2.4` (`https://www.blockbench.net/`)
- **Phiên bản:** `v5.2.4` (*The Screen-Space Update [Patch 4]*, phát hành `2026-11-30T12:13:53Z`)
- **Tệp cài đặt:** `Blockbench_x64_5.2.4.exe` (`116,157,112 bytes`)
- **SHA-256:** `b4b33778defb2062d491b028f4502f44db02aaf80ef3b9892c1cb09358350728` (Khớp 100% với digest trên GitHub Release)
- **Chữ ký số (Authenticode):** `Valid` — `CN=Jannis Tobias Petersen, O=Jannis Tobias Petersen, S=Schleswig-Holstein, C=DE`

---

## 2. Kết quả cài đặt & Kiểm tra khởi động

- **Đường dẫn executable:** `C:\Users\Admin\AppData\Local\Programs\Blockbench\Blockbench.exe`
- **FileVersion / ProductVersion:** `5.2.4` / `5.2.4.0`
- **Kiểm tra khởi động thực tế:** **PASS** (`PID=23320`, `MainWindowTitle='Blockbench'`, `Responding=True`), đã đóng sạch sau khi kiểm tra.
- **Plugin bên thứ ba:** Không cài thêm bất kỳ plugin bên thứ ba nào.

---

## 3. Khả năng tự động hóa & Định dạng hỗ trợ

- **Định dạng Minecraft hỗ trợ gốc:** `.bbmodel` (JSON), Minecraft Java Block/Item (`.json`), Minecraft Bedrock Entity (`.geo.json`), OptiFine JEM/JPM, glTF/GLB, OBJ, FBX (import).
- **Headless CLI / Batch Export:** **UNSUPPORTED** — Blockbench 5.2.4 là ứng dụng Electron desktop (`resources/app.asar`), không cung cấp CLI chuyển đổi headless.
- **Giải pháp tự động hóa đã xác minh:** Vì `.bbmodel` và Minecraft Java `.json` là định dạng JSON chuẩn, pipeline có thể xuất trực tiếp từ Blender Python sang `.bbmodel` (`format_version: "4.10"`, `model_format: "bedrock"`) và Java `.json` (`pack_format: 46`), sau đó mở kiểm tra/tinh chỉnh thêm trong Blockbench GUI nếu cần.
