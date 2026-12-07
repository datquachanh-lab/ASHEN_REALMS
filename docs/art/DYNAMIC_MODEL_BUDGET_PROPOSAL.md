# ASHEN REALMS – ĐỀ XUẤT NGÂN SÁCH MODEL ĐỘNG (`DYNAMIC_MODEL_BUDGET_PROPOSAL.md`)

**Ngày lập:** 2026-12-06  
**Chính sách:** `OWNER-ART-03` — Ngân sách tham chiếu động theo dữ liệu benchmark (`MODEL_BENCHMARK_REPORT.md`), **không** phải giới hạn cứng tuyệt đối cho server production. Cần Owner phê duyệt trước khi khóa.

---

## Bảng đề xuất ngân sách theo nhóm Asset (`LOW / RECOMMENDED / HIGH`)

| Nhóm Asset | Texture (LOW / REC / HIGH) | Cuboid Count (LOW / REC / HIGH) | Bone Count (LOW / REC / HIGH) | Animation & Display Entity Notes |
|---|---|---|---|---|
| **1. Vật phẩm (Items)** | `16×16` / `16×16–32×32` / `64×64` | `4–8` / `8–16` / `32` | `0` (Static JSON) | Resource Pack 1.21.4 (`0` Display Entity server) |
| **2. Trang bị (Equipment)** | `16×16` / `32×32` / `64×64` | `6–12` / `12–24` / `48` | `0–2` | Resource Pack 1.21.4 / Armor trim |
| **3. Tai & Sừng** | `16×16` / `16×16–32×32` / `32×32` | `2–4` / `4–8` / `12` | `2–4` | Gắn `head`; ưu tiên nhẹ để không che góc nhìn 1 |
| **4. Đuôi** | `16×16` / `16×16–32×32` / `32×32` | `2–4` / `4–6` / `10` | `1–3` | Animation loop nhẹ |
| **5. Cánh** | `16×16` / `32×32` / `64×64` | `2–6` / `6–12` / `24` | `2–6` | Kiểm tra che góc nhìn 1 & 3 |
| **6. NPC thông thường** | `32×32` / `32×32–64×64` / `64×64` | `8–16` / `16–32` / `48` | `7–10` / `10–14` / `18` | `idle` + tương tác cơ bản |
| **7. Quái vật thông thường** | `32×32` / `32×32` / `64×64` | `8–16` / `16–32` / `48` | `7–10` / `10–14` / `18` | `idle`, `walk`, `attack`, `death` |
| **8. Elite Mobs** | `32×32` / `64×64` / `64×64` | `16–24` / `24–48` / `64` | `10–14` / `14–20` / `24` | Tối đa `10–25` đồng thời/khu vực (cần đo Client FPS) |
| **9. Dungeon Boss** | `64×64` / `64×64` / `128×128` | `32–48` / `48–80` / `128` | `14–20` / `20–30` / `40` | `1` Boss/phòng; `build.zip` tăng ~`37–68 KB`/model |
| **10. World Boss** | `64×64` / `64×64–128×128` / `128×128` | `48–64` / `64–128` / `160` | `18–24` / `24–36` / `48` | Cần benchmark Client FPS thực tế trước khi chốt |
| **11. Player Race Model** | `32×32` / `64×64` / `64×64` | `6` (base) + `4–16` (phụ kiện) | `7` + `2–8` | Chờ kết quả test `G09–G20` & `G24` từ Owner |

**Ngân sách Resource Pack mục tiêu:** Tổng `build.zip` + Resource Pack hiện đo được ~`2.58 MB` (rất nhẹ, còn dư địa lớn dưới ngưỡng khuyến nghị `20–30 MB` cho trải nghiệm tải nhanh).
