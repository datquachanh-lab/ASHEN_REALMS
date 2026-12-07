# ASHEN REALMS – ĐÁNH GIÁ TÍCH HỢP MODEL TRÊN PAPER 1.21.4 (`MINECRAFT_MODEL_INTEGRATION_REVIEW.md`)

**Ngày đánh giá:** 2026-12-06  
**Nền tảng mục tiêu:** Paper `1.21.4` (`paper-api: 1.21.4-R0.1-SNAPSHOT`, Java `21`) — Plugin hiện tại `AshenRPG` chưa phụ thuộc plugin model bên thứ ba.  
**Trạng thái tài liệu:** `NEEDS REVIEW` (Nghiên cứu kiến trúc, chưa chọn hoặc cài giải pháp cuối cùng).

---

## 1. Phân loại nhu cầu hiển thị Model trong ASHEN REALMS

1. **Model trang bị & vật phẩm (Swords, Staves, Shields, Relics, Icon UI):** Hiển thị khi cầm trên tay (góc nhìn thứ nhất & thứ ba) hoặc gắn trên `ItemDisplay`.
2. **Model quái vật & NPC (Boss các tầng Eternal Tower, NPC thị trấn):** Cần hình khối đa phần, animation phức tạp (idle, walk, cast, hit, death) và hitbox rõ ràng.
3. **Model nhân vật người chơi & Skin:** Vanilla Minecraft quản lý skin người chơi qua Mojang texture/UUID (`Classic 4px` / `Slim 3px`), không cho phép server vanilla tự thay đổi mesh cơ thể người chơi ở góc nhìn thứ nhất nếu không có client mod.
4. **Bộ phận ngoại hình bổ sung (Tai, Sừng, Đuôi, Cánh theo Race):** Hiển thị gắn theo người chơi ở góc nhìn thứ ba (và cho người chơi khác nhìn thấy).
5. **Animation:** Khác biệt lớn giữa item tĩnh (Resource Pack `.json`), transform entity (`Display Entity`), và skeletal bone animation (`Custom Entity Model` / `BetterModel` / `ModelEngine`).
6. **Góc nhìn thứ nhất vs thứ ba:**
   - Góc nhìn thứ nhất: Item cầm tay hiển thị tốt nhất bằng Vanilla Resource Pack (`CustomModelData` / `item_model` 1.21.4). Nếu gắn `ItemDisplay` lên đầu/lưng người chơi ở góc nhìn thứ ba, cần ẩn hoặc xử lý để không che tầm nhìn thứ nhất.

---

## 2. So sánh các phương án tích hợp trên Paper 1.21.4

| Tiêu chí | Phương án A: Vanilla Resource Pack (`item_model` / `CustomModelData` + Armor/Equip) | Phương án B: Paper `ItemDisplay` / `BlockDisplay` (API 1.21.4 thuần trong `AshenRPG`) | Phương án C: Plugin Custom Entity Model (vd: **BetterModel** / **ModelEngine R4**) | Phương án D: Client Mod bắt buộc (vd: Figura / Customizable Player Models / GeckoLib) |
|---|---|---|---|---|
| **Tương thích Paper 1.21.4** | Rất cao (hỗ trợ sẵn `item_model` component 1.21.4) | Rất cao (API `Display` tích hợp sẵn trong Paper 1.21.4) | Cao (cần đúng bản build cho 1.21.4) | Thấp cho server public (phụ thuộc loader Fabric/NeoForge trên client) |
| **Yêu cầu Client Mod** | Không (chỉ cần nhận Server Resource Pack) | Không (dùng cùng Server Resource Pack) | Không (dùng Resource Pack + packet Display Entity) | **Có** (người chơi bắt buộc cài mod) |
| **Chi phí bản quyền** | Miễn phí (`0$`) | Miễn phí (`0$`) | BetterModel (MIT/Free) hoặc ModelEngine (Trả phí thương mại) | Miễn phí (nhưng rào cản UX cao) |
| **Hiệu năng Server** | Rất tốt (render phía client) | Tốt nếu kiểm soát số lượng entity / dùng packet | Trung bình–Tốt (tối ưu bằng packet-based Display Entity) | Rất tốt (client tự render) |
| **Hiển thị đa người chơi** | Có (mọi người chơi bật Resource Pack đều thấy) | Có | Có | Chỉ người cài mod mới thấy |
| **Hỗ trợ Animation** | Hạn chế (chỉ texture frame `.mcmeta` hoặc chuyển model) | Cơ bản (nội suy `Transformation` / `interpolationDuration` theo tick) | **Mạnh** (bone hierarchy, `.bbmodel`, blend, walk/attack/wing) | Rất mạnh |
| **Đổi ngoại hình theo Race** | Tốt cho mũ/vũ khí/trang bị; không tự thêm cánh/đuôi động | Rất tốt cho tai/sừng/đuôi/cánh gắn vào passenger hoặc bone giả | **Rất tốt** (gắn phụ kiện hoặc morph model theo Race) | Rất tốt |
| **Tích hợp với `AshenRPG`** | Trực tiếp qua `ItemMeta` / `NamespacedKey` | Trực tiếp bằng Java trong `AshenRPG` (không phụ thuộc plugin ngoài) | Qua API hoặc soft-depend với plugin ngoài | Khó đồng bộ trực tiếp với server Paper thuần |

---

## 3. Phân tích khuyến nghị sơ bộ (Chờ Owner phê duyệt)

- **Với Vũ khí, Khiên, Trang bị cầm tay & Vật phẩm (Góc nhìn 1 & 3):** **Phương án A (Resource Pack 1.21.4)** là chuẩn mực tối ưu, nhẹ nhất và tương thích 100% client vanilla.
- **Với Bộ phận Race (Tai, Sừng, Đuôi, Cánh) & Boss/Quái vật có Animation:**
  - **Lựa chọn 1 (Ưu tiên cân bằng chi phí & năng lực):** Kết hợp **Resource Pack + BetterModel (hoặc ModelEngine)** để dùng trực tiếp `.bbmodel` có bone animation cho Boss/NPC và phụ kiện Race.
  - **Lựa chọn 2 (Thuần nội bộ, không phụ thuộc plugin ngoài):** Dùng **Resource Pack + `ItemDisplay` trong `AshenRPG`** cho phụ kiện Race và quái đơn giản (giảm phụ thuộc ngoài nhưng phải tự viết bộ điều khiển animation Java).
- **Không khuyến nghị Phương án D** nếu server hướng tới người chơi Minecraft Java vanilla không cần cài mod.
