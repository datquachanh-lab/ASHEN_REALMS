# BÁO CÁO TIẾN ĐỘ KIỂM THỬ CLIENT QA83 — ASHEN REALMS

> [!IMPORTANT]
> **Trạng thái phát hành:** **`RELEASE HOLD`** · **Không phải bản release**
> **Sandbox QA:** `Summit82 + Core 83` · **`127.0.0.1:25755`** · MOTD: `Ashen QA Client83 (Summit82+Core83)`
> **Core JAR:** `AshenRPG.jar` (`SHA-256: c50d30e498a9a9fa2fec24d3d7e646043064d56f1420a107927edfae653a93fa`)
> **Base:** `origin/main` commit [`708ae97`](https://github.com/datquachanh-lab/ASHEN_REALMS/commit/708ae97) (`2026-12-23 01:07 +07:00`)

---

## 1. Tài khoản QA & nhân vật trong sandbox

| Vai trò | Tên nhân vật | UUID offline | Chủng tộc / Giới tính / Lớp | Cấp / XP / Vàng / Tầng | Trạng thái Fixture Guardian T1 |
|---|---|---|---|---|---|
| **Client A** | `Scale04B` | `6d9ecccf-2bb2-3bd6-b969-c24f858bee5c` | Human / Male / Vanguard | Lv 1 · 12 XP · 770 vàng · `stone_t3 x6` · Tầng 1 | Fixture Guardian T1 (step 1–4) + fixture kinh tế (`+10 stone_t3, +500 vàng`) · OP `level: 2` tạm |
| **Client B** | `QAClient83B` | `db01c688-2ea3-309c-9822-43e295982a8b` | Human / Male / Arcanist | Lv 1 · 13 XP · 242 vàng · `stone_t3 x14`, `stone_t1 x1` · Tầng 1 | Fixture Guardian T1 (step 1–4) + fixture kinh tế (`+10 stone_t3, +500 vàng`) · OP `level: 2` tạm |

> [!WARNING]
> **Lưu ý về fixture:** Cả 8 biên nhận (`VALTHERA_QUEST_V1` step 1–4 cho A và B, gồm `proofs: ["challenge_key_world_01"]` ở step 4) được cấp trực tiếp qua `ValtheraLoot.atomic` + `ItemTransactionLedger` của Core 83 trong bản sao cô lập `.runtime_sandbox\c83` **theo yêu cầu của người dùng** để bỏ qua cày nhiệm vụ và kiểm thử tiếp sân Guardian.
> - **KHÔNG** cộng vàng/đá vào ví (`gold=0`, `material_balances=0`).
> - **KHÔNG** tính đây là `PASS` cho đường quest tự nhiên.
> - Bản sao DB trước khi cấp fixture: `.runtime_sandbox\c83\backups\ashen_realms.db.pre_key_fixture` (`SHA-256: db96d162f6e59370e5f673e1e1875c1a3142c3f78b565cb2f3e173084f222c63`).
> - Dữ liệu gốc (`Summit82-private.zip`, `m4_townwalk83`, `m4_summit82`, `m4_forgewallet`) hoàn toàn nguyên vẹn.

---

## 2. Kết quả kiểm thử đã ghi nhận (`PASS` chỉ trong phạm vi đã quan sát)

| Nhóm | Nội dung đã kiểm thử & quan sát | Bằng chứng (F2 / log / DB) | Trạng thái |
|---|---|---|---|
| **Kết nối & R4 HD** | Cả A và B vào đúng MOTD, chọn Human/Nam, nhận thông báo nạp R4 HD (`SUCCESSFULLY_LOADED`). | Log `01:56:20`, `02:12:03`; F2 `01:56–02:17`. *(Ghi nhận bất thường: B timeout 35s lần đầu lúc `02:08:45` khi chưa tải xong pack, kết nối lại OK; mỗi lần người chơi vào/ra, R4 phát lại pack ~74,9 MB khiến cả 2 client hiện màn Mojang ~19s.)* | **PASS** (phạm vi kết nối & nạp slot) |
| **Tutorial & Lớp** | Cả 2 qua cổng Tầng 1, né `F` & đánh trúng quái thường hoàn thành tutorial; A chọn `Vanguard`, B chọn `Arcanist`; A reconnect vẫn giữ đúng profile và chọn lớp lần 2 bị chặn; A qua cổng về Hub. | Log `02:01:34–02:02:09`, `02:15:39–56`; DB `tutorial_completed=1`, `unlocked_floors=[1]`. | **PASS** |
| **GUI & Blacksmith** | `/ashen profile gui` và `/ashen skills` mở; Blacksmith từ chối rèn `Greatsword T1` khi thiếu vàng/nguyên liệu. | Log `01:58:01` `REJECTED_INSUFFICIENT_RESOURCES msg=Insufficient material A: mat_floor_01`. | **PASS** (chỉ ca từ chối thiếu tài nguyên) |
| **Chợ trống (`/ah`)** | `/ah`, `/ah find`, bộ lọc `stone_t3`, `/ah wallet`, `/ashen hunt wallet` hiển thị trống. | Log `02:05:02–12`. | **PASS** (chỉ trạng thái trống) |
| **Chợ có dữ liệu & nút cũ (4.2)** | Dùng fixture kinh tế: `Scale04B` tạo hai phiếu bán `3 stone_t3/120`; xác nhận phiếu cũ (`74e34535-…`) báo mã không khớp, phiếu mới (`453ea739-…`) đăng lô **`b7a9dfa4-b241-4d07-a35b-a6c42154a7c6`**. `QAClient83B` tìm và mua; ví Scale `650/8` → `770/5`, B `362/12 (+1 t1)` → `242/15 (+1 t1)`. `/ah history` hai bên khớp `120 vàng, 3 stone_t3`. | Log `03:00:57–03:01:20`; SQLite `integrity=ok`, khớp số dư; F2 Scale `03.00.57`, `03.01.05`, `03.01.07–08`, `03.01.19`, `03.01.21`; B `03.01.11–12`, `03.01.14–15`, `03.01.17`. | **PASS** (phạm vi 1 lô & nút cũ) |
| **Chợ — chặn ngoài Nexus (4.3 một phần)** | Scale tạo phiếu mới tại Nexus (`56af1a6c-…`), sang `floor_01_valthera`, bấm xác nhận trong hạn 20s → báo **`“Đến Nexus ngoài giao tranh và đợi nhân vật sẵn sàng”`**; ví Scale giữ `770/5`, B tìm `stone_t3` tại Nexus thấy trang trống. | Log `03:02:18–45`; F2 Scale `03.02.19`, `03.02.38–39`; B `03.02.46`. | **PASS** (riêng chặn ngoài Nexus) |
| **Chợ — nút cũ sau quay lại Nexus (4.3 hẹp)** | A mở `/ah sell stone_t3 1 120` (phiếu `a5665832-9b94-4f3d-87d5-66cb3c2951a5`, hạn 20s, F2 `03:16:51`), đi cổng sang `floor_01_valthera` rồi chạy về `world_nexus`, bấm nút cũ sau ~13s → **`“Phiếu không còn hiệu lực”`**; history theo mã không thấy lô; ví A trước/sau giữ **`770 gold`, `stone_t3 x6`**. | F2 `03:16:44`, `03:17:04`, `03:17:06`, `03:17:08`. | **PASS hẹp** (nút cũ sau đổi world; **không** phải PASS toàn AH) |
| **Chợ — phân trang danh sách, bộ lọc & lịch sử** | `QAClient83B` đăng **7 lô** `stone_t3 x1` giá `1 vàng/lô`. `/ah find stone_t3`: trang 1 có 6 lô + `Trang sau`; trang 2 có 1 lô + `Trang trước`; tiêu đề giữ bộ lọc `stone_t3`, đơn giá tăng dần; quay trang 1 thành công. Rút cả 7 qua xác nhận riêng; `/ah mine` trống; ví B giữ **`242 vàng`, `stone_t3 x14`**. `/ah history` hiện 5 phiếu đã rút → `Xem giao dịch cũ hơn` thấy 2 phiếu rút còn lại + giao dịch mua cũ → `Mới nhất` quay lại 5 phiếu đầu. | F2 `03:19:24`, `03:19:26–27`, `03:19:46–47`, `03:19:49–50`, `03:19:53`. | **PASS hẹp** (phân trang danh sách/bộ lọc & điều hướng lịch sử; **chưa** test mua từ trang 2, không kết luận toàn AH hay release) |
| **Bang hội (`TestGuild`)** | Tạo bang (`1/30`), kho trống, đóng góp `stone_t3` khi ví rỗng bị từ chối; giải tán bang rỗng thành công, tạo lại rồi xác nhận phiếu cũ (`11eac8c6-…`) bị từ chối, bang mới còn `1/30`; mời B (`2/30`), chặn A rời khi còn thành viên, B rời còn `1/30`. | Log `02:06:42–07:03`, `02:20:00–10`; DB A giữ `TestGuild`, B `guild_id=None`; F2 `02:06–07`, `02:20:01–12`. | **PASS** (phạm vi bang rỗng & rời bang) |
| **Kho bang có tài sản (`TestGuild`)** | B góp `2 stone_t3` (kho `0→2`, ví B `15→13`); A cấp B `1` (kho `2→1`, ví B `13→14`); history B có 2 phiếu `b77237da-96dc-47e0-92a8-26bad08a9869` và `9e26410b-7bbd-4c2e-a916-d684d6237833`. A `leave` bị chặn khi còn B; B rời; A `leave` bị chặn khi kho còn `1`. A rút `1` cho mình → hiện xác nhận giải tán, **chưa bấm**. | F2 `03:10:42–03:11:04`. | **PASS** (phạm vi góp/cấp/chặn rời khi còn thành viên hoặc còn kho; **không** kết luận giải tán) |
| **Trade (chặn khoảng cách)** | B `/trade` tới A khi cách > 5 khối bị từ chối đúng điều kiện khoảng cách. | Log `02:19:38`; F2 `02:19:43`. | **PASS** (riêng ca chặn khoảng cách) |
| **Trade hợp lệ (5.1)** | Sau fixture kinh tế (`+10 stone_t3, +500 vàng`/người, **không** tính là tiến trình tự nhiên) và TP hỗ trợ đưa gần ở `floor_01_valthera`: `Scale04B` gửi `QAClient83B` **`2 stone_t3` đổi `150 gold`**, cả hai xác nhận cùng mã **`c6c70637-aa8e-4806-adb9-e9a8d946f6dc`**. Ví Scale `500/10` → `650/8`; B `512/10/1` → `362/12/1`. `/trade history` hai bên khớp chiều chuyển. | Log `02:58:31–42`; SQLite `DIRECT_TRADE_V1` (`DELIVERED` cả 2 bên), `integrity=ok`; F2 `02.57.47`, `02.58.26`, `02.58.37–42`. | **PASS** (phạm vi 1 giao dịch) |
| **Trade nhánh Hủy (5.2)** | Đề nghị mới (`31ea5c9c-…`) bị Scale bấm Hủy trước xác nhận; hai bên báo đề nghị đã đóng. Ví B giữ `362/12/1`, Scale giữ `650/8`. Khi B gửi `/trade confirm 31ea5c9c-…` lúc `02:58:57` hiện hướng dẫn cú pháp `/trade` (vị trí bấm chưa chắc nên **không** kết luận nút cũ). | Log `02:58:45–02:59:03`; F2 `02.59.00`, `02.59.02`, `02.59.04`. | **PASS** (riêng nhánh hủy) |
| **Trade nhánh đổi thế giới (5.2)** | Phiếu `b46e6064-8ea4-4e33-8e3b-28e8000d30be` (B đưa `1 stone_t3` lấy `10 gold`); B qua cổng `overworld → floor_01_valthera`, A nhận thông báo hủy do đổi thế giới/chết/rời phiên. History cả 2 không thấy phiếu; ví B trước/sau giữ **`242 gold`, `stone_t3 x14`**. Không có baseline A riêng cho lượt này; nút cũ trade **chưa kết luận**. | F2 `03:14:21–03:15:37`. | **PASS hẹp** (hủy khi B đổi thế giới; không kết luận nút cũ hay phía A) |
| **Party cơ bản (Hub)** | Trước khi B chọn lớp: A mời B bị từ chối, B tạo party bị yêu cầu chọn lớp. Sau khi B sẵn sàng: `invite`/`accept` (`2/5`), `party chat`, `rally`, `ready` tại Hub (nhắc kiểm tra tại tầng Guardian). | Log `02:12:28–34`, `02:19:02–17`; F2 `02:19:03–16`. | **PASS** (phạm vi cơ bản tại Hub) |
| **Party `promote` / `kick` (6.2)** | `promote` B → list hiện `★B` và `A`; A `kick` B bị chặn; B `kick` A thành công; A `rejoin` bị từ chối; B mời lại & A `accept` thành công. | Log `02:20:18–30`; F2 `02:20:18–26`, `02:20:30`. | **PASS** (ngoài giao tranh & ngoài Guardian) |
| **Party `rejoin` (6.3)** | A disconnect ngoài giao tranh (`02:20:31`), reconnect (`02:20:38`), `rejoin` trong hạn 2 phút thành công: `QAClient83B` vẫn trưởng, `2/5`; lặp `rejoin` không nhân đôi. | Log `02:21:15–17`, `02:24:00–02`; F2 `02.21.15`, `02.21.16`, `02.21.19`, `02.24.01`, `02.24.37`. | **PASS** |
| **Guardian countdown (6.4)** | Khi `Scale04B` đang đăng ký Guardian `1/2` (trước trận): `QAClient83B` thử `promote` và `kick` `Scale04B` đều bị chặn, list vẫn `2/5`, `QAClient83B` trưởng. | Log `02:33:13–18`; F2 `02.33.15`, `02.33.17`, `02.33.19`. | **PASS** (nhánh countdown) |
| **Guardian `BUSY` trong trận (6.4)** | Sau restart, lập lại đội (`2/5`, `QAClient83B` trưởng, F2 `02.45.10`), `/ashen hunt join` đạt `2/2` (F2 `02.45.15`), trận **Fallen Guardian** bắt đầu (`8778 HP`, 2 người). Với **fixture key**, `QAClient83B` thử `promote` và `kick` `Scale04B` trong trận đều trả **`“Đợi trận Guardian kết thúc để đổi đội”`**, list giữ `2/5` (`QAClient83B` trưởng). Cả hai chết khi đứng thử lệnh (`02:45:29`, `02:45:38`, `state=NO_WEAPON`) rồi respawn; **không** khẳng định thắng Guardian hay nhận thưởng. | Log `02:45:04–38`; F2 `2026-12-23_02.45.10.png`, `02.45.15`, `02.45.25`, `02.45.26`, `02.45.28`, `02.45.32`, `02.45.39`. | **PASS** (riêng nhánh `BUSY` trong trận; **không** tính fixture là PASS quest/chìa tự nhiên) |
| **Guardian key check (không key)** | Trước khi cấp fixture: hai người `join` đạt `2/2` tại `X480 Y74 Z473`, nhưng bị từ chối đúng thiết kế do chưa có chìa khóa (`Warden Captain Vance`). | Log `02:32:25–41`; F2 `02.32.28`, `02.32.36`, `02.32.38`. | **PASS** (riêng ca chặn thiếu chìa khóa) |
| **Săn 2 client & chia XP đội (6.5)** | Sau **TP hỗ trợ** (không tính PASS đường đi tự nhiên), hai client cùng Phế tích Vĩnh, `/ashen hunt party` báo trong tầm & hợp cấp; ví trước đều Lv 1, 0 XP, 0 vàng, không vật liệu/đá. `QAClient83B` hạ **Ash Cultist Lv 1** (`#8b0efd37`), `Scale04B` đứng gần không gây sát thương. B nhận `+13 XP, +12 vàng, stone_t1 x1` (`VALTHERA_MATERIALS_V1`, receipt `6a2b7bc9-…`); Scale nhận `+12 XP, 0 vàng, 0 vật liệu/đá` (`PARTY_HUNT_XP_V1` cùng `#8b0efd37`). `/ashen quest guide` hai bên hiện `4/5, cấp 1/8` (sau fixture Guardian; không chứng minh quest tự nhiên). | Log `02:50:47–02:52:30`; DB `integrity=ok`, khớp XP/vàng/`stone_t1`; F2 `02.50.51–56`, `02.52.04–16`, `02.52.26`, `02.52.31`. | **PASS** (chỉ 1 ca chia XP đội cho thành viên không gây sát thương; **không** suy rộng ngoài tầm/khác bãi/khác cấp) |

---

## 3. Hạng mục còn `BLOCKED` / `NOT_RUN` (KHÔNG tính `PASS`)

| Hạng mục | Trạng thái | Lý do / Ghi chú |
|---|---|---|
| **Mục 8.1 / 8.2 / 8.3 — Hội đồng Elarion** | **`BLOCKED`** | 4 bục nằm ở **`world_eternal_nexus`** (sau cổng `ETERNAL` `0, 100, -50` của Hub), **không** phải `world_nexus`. Yêu cầu cấp 50, 7 ấn và `Celestial Sigil`; hiện hai tài khoản mới cấp 1. |
| **Mục 6.5 — Các nhánh ngoài tầm / khác bãi / khác cấp** | **`OWNER_PASS` (chưa xác minh runtime)** | Chủ dự án quyết định cho `PASS` lúc `03:08 +07:00` (không yêu cầu đối chiếu bổ sung). Chưa có bằng chứng log/DB/F2 cho các nhánh ngoài tầm, khác bãi, khác cấp. |
| **Thắng trận Fallen Guardian & nhận thưởng** | **`OWNER_PASS` (chưa xác minh runtime)** | Chủ dự án quyết định cho `PASS` lúc `03:08 +07:00` (không yêu cầu đối chiếu bổ sung). **Lưu ý bằng chứng:** trên sandbox `c83` tại thời điểm ghi nhận, `qa_server.log` chưa có trận thắng mới sau `03:02:45`, F2 chưa có ảnh mới, SQLite V4 vẫn ghi `obtained_seals=[]`, `unlocked_floors=[1]`, chưa có biên nhận thưởng Guardian. |
| **`/ah` mua từ trang 2 & kiểm thử toàn diện AH** | **`NOT_RUN`** | Đã PASS hẹp 4.2 (1 lô & nút cũ), 4.3 (chặn ngoài Nexus & nút cũ sau khi quay lại Nexus) và phân trang danh sách/bộ lọc/lịch sử. |
| **`/trade` nút cũ sau hủy/đổi world & baseline phía A** | **`NOT_RUN`** | Đã PASS 5.1 (1 giao dịch), 5.2 nhánh hủy và nhánh hủy do B đổi thế giới (chưa có baseline A riêng lượt đổi thế giới). |
| **Kho bang — xác nhận giải tán sau khi rút sạch kho** | **`NOT_RUN`** | Đã hiện phiếu xác nhận giải tán sau khi A rút `1 stone_t3`, **chưa bấm xác nhận**. |
| **`ready` / `endless` tại tầng Guardian** | **`NOT_RUN`** | Mới test nhắc kiểm tra `ready` tại Hub. |
| **Đường quest tự nhiên Tầng 1 (`q_world_01_01..04`)** | **`NOT_RUN`** | Không được tính là PASS từ fixture key. |
| **Ngoại hình đầy đủ trên các tầng cao, kiểm thử tải, `online-mode`** | **`NOT_RUN`** | Giữ **`RELEASE HOLD`**. |

*(Không tính lỗi đối với `/dawnwatch` sai cú pháp hay `/ashen quest` ở `world_nexus`.)*

---

## 4. Trạng thái sandbox để tiếp tục sau

- **Địa chỉ:** `127.0.0.1:25755` (`MOTD: Ashen QA Client83 (Summit82+Core83)`) · Paper PID **`24076`** · hết hạn tự dừng `2026-12-23T04:48:30+07:00`
- **Thư mục cô lập:** `.runtime_sandbox\c83` (gitignored)
- **Tắt an toàn:** tạo `stop.signal` trong `.runtime_sandbox\c83` (hoặc chạy `STOP_QA_CLIENT83.ps1` với `-ExecutionPolicy Bypass`).
- **Quyền tạm đang bật:** `ops.json` cấp OP **`level: 2`** (`bypassesPlayerLimit: false`) cho `Scale04B` & `QAClient83B` chỉ để TP hỗ trợ test (kèm `ashenrpg.admin` theo `default: op`). Cần thu hồi về `[]` sau khi xong QA.
- **Tổ đội hiện tại:** `2/5` (`QAClient83B` trưởng, `Scale04B`).
- **Lưu ý nếu restart tiếp:** trạng thái tổ đội chỉ nằm trong bộ nhớ nên cần lập lại đội (`invite`/`accept`).

---

## 5. Quyết định phê duyệt của chủ dự án (`2026-12-23 03:48 +07:00`)

- Chủ dự án xác nhận đã tự chơi và **duyệt đạt toàn bộ (`OWNER_APPROVED`)**, không yêu cầu kiểm chứng bổ sung cho lượt QA83 này.
- **Ghi chú minh bạch kỹ thuật (giữ lại để đội dev theo dõi sau):**
  - Các mục có bằng chứng runtime (log/DB/F2) được giữ nguyên ở mục 2; các mục chưa chạy/chưa có bằng chứng runtime trên sandbox được ghi nhận theo quyết định **`OWNER_PASS`** của chủ dự án (không giả mạo thành bằng chứng runtime).
  - Snapshot cuối `c83_combat2` (`integrity=ok`, `ledger_count=85`): `Scale04B` (`Lv 30, 2969 vàng`, đã rèn/nâng **`wpn_vanguard_greatsword` T5** `130/140`), `QAClient83B` (`Lv 30, 11883 vàng`).
  - **2 phát hiện kỹ thuật cần ghi nhớ trước production:**
    1. **Core 83 `PaperWeapons.requestCheck` (`PaperWeapons.java:1089-1097`):** khi người chơi chết với `keepInventory=false` làm mất ItemStack vũ khí đang trang bị, sau khi server restart cả hai bị timeout 200 tick (10s) và kick ở bước `verifyJoin` (`“Chưa xác minh được trang bị”`).
    2. **R4 HD pack reload:** mỗi lần người chơi vào/ra, R4 phát lại gói ~`74,9 MB` khiến các client còn lại hiện màn Mojang tải lại (~`19s` trên localhost).

