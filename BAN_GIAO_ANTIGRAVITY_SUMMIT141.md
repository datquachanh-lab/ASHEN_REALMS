# ASHEN REALMS — THE ETERNAL TOWER
## Bàn giao Codex → Antigravity · 25/12/2026 · Summit141

**Mục tiêu tiếp nhận** — Hoàn thiện MMORPG Vanilla-first cho Minecraft Java 1.21.4. Người chơi có thể dùng client không mod, Resource Pack nâng cao là tùy chọn. Đã phát triển tới M6. **RELEASE HOLD**. Mục tiêu 100 người đồng thời chưa được kiểm chứng.

**Việc đầu tiên** — Dùng bản sao sạch của nhánh `main` tại commit công bố Summit141, kiểm đầu vào ở mục 5 rồi đóng gói trên máy phát triển. Ưu tiên kiểm săn theo đội và hành trình tầng 2 Sylvaris. Không thay bản người chơi đang dùng.

### 1. Nhận đúng phiên bản

- Kho chung https://github.com/datquachanh-lab/ASHEN_REALMS · nhánh `main`. Commit nền trước bàn giao là `feca38079f6e67afcf63a07b1c29d02229f3b70a` (Summit133). Không dùng commit nền để build Summit141.
- Nếu máy còn worktree cũ có thay đổi chưa commit, giữ nguyên thư mục đó. Dùng thư mục trống để clone. Không reset, clean hoặc pull đè. Mọi đường dẫn tương đối tính từ gốc repo.
- Repo có mã nguồn, kiểm thử, công cụ và tóm tắt QA. Dữ liệu cá nhân, máy chủ thử, log thô và bản lưu không thuộc đợt bàn giao GitHub này.
- Đọc theo thứ tự `PROJECT_REVIEW.md` từ trên xuống → `review/m4/OPEN141.md` → `review/m4/open141-offline.json` → mục 8–9 của `ASHEN_REALMS_MASTER_GAME_DESIGN_V2.md` → `SCALE_04B_PROGRESS.md`. Khi tài liệu cũ khác luật hiện tại, đối chiếu source và hỏi Đạt trước khi thay đổi cân bằng.

### 2. Phân biệt playtest và bản phát triển

| Thành phần | Trạng thái lúc bàn giao |
|---|---|
| Playtest của người chơi | Máy chủ riêng của Owner · Paper 1.21.4, Java 21, BetterModel 2.2.0, chế độ `-Dvalthera.pack.manual=true`. Giữ riêng cổng của phiên chơi. Không dừng, ghi đè plugin, đổi cấu hình hoặc dùng làm sandbox của mình. |
| AshenRPG.jar trong playtest | SHA-256 `2D4083A866676585069D753E07F162EC87358DB21EC83A9509B4484C6657E960` |
| ValtheraVisuals.jar trong playtest | SHA-256 `D923352CB8A86E5AD0801ADCBB04B55BBFBFAC8A556C71F8C51F8804AE2EDB84` |
| Pack máy người chơi | `AshenExpedition132_mapfix.zip` · SHA-1 `0d46035d25bd34a7a20b85ac22b0fc719b696c17`. Khớp server.properties khi đối chiếu. |
| Summit141 | Source và test offline đã đạt. **Chưa đóng gói JAR mới, Paper NOT_RUN, client NOT_RUN.** Không gắn hash của playtest hay Summit140 cho bản 141. |
| Bằng chứng cuối | [Kết quả offline](review/m4/open141-offline.json) và [báo cáo Summit141](review/m4/OPEN141.md). Log gốc chỉ lưu cục bộ. |

Log playtest đã ghi 162 model, keepInventory trên 11 world, GPS NMinimap và Frame127. Đây là thông tin của lần khởi động đã xem. Nếu cần biết server còn chạy hay không, kiểm tra lại tại thời điểm tiếp nhận. Không sao chép thiết lập AuthMe, ngoại lệ pack thủ công hoặc keepInventory của playtest sang production.

### 3. Tiến độ và phần còn thiếu

| Mốc | Đã có | Còn phải xác minh |
|---|---|---|
| M1 | Core, SQLite V4, hồ sơ, UUID và đời nhân vật | Đăng nhập online, migration thật và vận hành công khai chưa được duyệt. |
| M2.1–2.2 | Chỉ số, tài nguyên, combat, kỹ năng. Owner đã đóng với ngoại lệ ADM-03 | Callback cũ chưa quan sát tự nhiên. Xem `review/m2-close/README.md`. |
| M3 và UX | Trang bị, rèn, nâng tier, rune, recovery, profile, skill bar. SCALE-04A được chấp nhận ở sandbox có ngoại lệ | RT-11 nhánh thất bại có commit chưa quan sát trên Paper tại mốc 04A. INT-02 PARTIAL, INT-05/08/09/10 PAPER NOT_RUN tại mốc đó. Xem hồ sơ 04B riêng. R4 nhiều người và fallback chưa đạt nghiệm thu production. |
| M4 | Bãi săn, mini-boss, Guardian, loot, nhiệm vụ, ví, giao diện /ashen hunt | Nhóm thật có Warden, chống trả trùng, kinh tế mảnh và tiến trình xuyên tầng. |
| M5 | Chín world đã thử nạp và restart. Bảy tầng riêng qua cổng, model riêng từng tầng | Theo báo cáo người chơi, hai người chơi đã hoàn thành Valthera và mở tầng 2 trên phiên trước. Chưa chứng nhận hết tầng 2–7, Sanctuary hay kết cục. Xem `review/m5/README.md`. |
| M6 | Party, guild, /trade, /ah, phe phái. Đã có mẫu giao dịch hai client | Kiểm tranh mua, hủy, offline, reconnect, đối soát tài sản và tải. Tài liệu ở `review/m4/{PARTY,GUILD,TRADE,AUCTION,COUNCIL}.md`. |

Thứ tự tầng — Valthera → Sylvaris → Khazrund → Drak’Gor → Noctharis → Draconis → Aetherion. Giữ bản sắc từng tầng, không dùng chéo model. Không suy số phần trăm hoàn thành từ số test.

### 4. Luật đang áp dụng và thay đổi mới

- **Sân mini-boss mở** trên 7 tầng, 4 sân mỗi tầng. Không tiêu mảnh. Vẫn phải đúng khu, đủ điều kiện nhân vật và không đứng sát điểm sinh. Hướng dẫn ghép bắt buộc Summit138–140 là lịch sử.
- **Guardian cần hoàn thành bước nhiệm vụ số 4** cùng điều kiện vào tầng. Không đồng nghĩa hạ bốn mini-boss khác nhau. Cấu hình tầng 1–6 yêu cầu 1 lượt, tầng 7 yêu cầu 2 lượt hạ mini-boss, kèm mục tiêu tinh anh. Chưa tự đổi sang điều kiện 4 loài. Xem ValtheraQuests.evaluate, ValtheraJournal và GuardianArena.
- Mảnh/hòm trước giảm theo cấp lần lượt 30%/3% với quái thường và 55%/10% với tinh anh. Mini-boss đủ điều kiện có 75% rơi phần chìa. Mảnh còn giao dịch được nhưng sân mở làm giảm nhu cầu tiêu mảnh. Đo cung cầu rồi đề xuất cách sử dụng, chưa tự khóa lại sân.
- Summit141 dùng LairPolicy.OPEN tại PaperValthera. /ashen hunt keys hiển thị số dư, /ashen hunt open mở hòm, /ah find t1 đến t7 tra chợ. Lệnh bind cũ không được trừ tài sản. Kiểm cả chat cũ lẫn GUI.
- Warden đủ điều kiện nhận XP ×3 trên phần được chia, vàng và mảnh/chìa/hòm phù hợp. Đồng đội thường chỉ hưởng phần XP. Không cấp thêm đá hoặc nguyên liệu rèn cho Warden theo nhánh này. Core ghi một lần, xác minh lịch sử qua biên nhận nguồn và cờ hỗ trợ. Không suy phần thưởng cũ từ class hiện tại, không bù tự động.
- Giữ hệ số Arcanist mới. Ví dụ Meteor Fall khi không có phần cộng thêm từ 58,8 xuống 45,15, giảm 23,2%. Không gọi mọi kỹ năng là giảm đồng loạt 12%. Không sửa thêm GPS hay đổi mỹ thuật giáp theo các đề xuất cũ.
- Mã chính dưới `src/main/java/com/ashenrealms/rpg/`. Bắt đầu từ `world/valthera/{HuntShare,ValtheraLoot,BossFragments,ValtheraQuests,ValtheraJournal}.java`, `listeners/{PaperValthera,GuardianArena,HuntKeyBoard,HuntMessages,HuntHistory}.java`, `gui/HuntDirectory.java`, `commands/AshenCommand.java`. Tài nguyên trong `src/main/resources/config/`.

### 5. Tiền kiểm và đóng gói

Codex đã đối chiếu lại 793 tệp src + pom.xml và ba log đúng hash trước khi bàn giao. 386/386 test tập trung, 2.239/2.239 hồi quy, 339 XML hồi quy, 0 lỗi hoặc bỏ qua. Không cộng hai lượt thành số ca riêng biệt. `tools/m4/Warden141Probe.java` kiểm 48 lần hạ quái tổng hợp, 48 lần gửi lại, 96 ví trên SQLite thử. Kết quả không thay thế kiểm thử Paper.

Tiền kiểm PowerShell từ thư mục clone mới. Để giữ nguyên byte như bản thử, dùng `git -c core.autocrlf=false clone https://github.com/datquachanh-lab/ASHEN_REALMS.git ASHEN_REALMS_Summit141` trong thư mục cha, rồi chuyển vào thư mục vừa tạo. Kiểm tra lịch sử nếu main đã có bản mới hơn. Manifest SHA-256 được tạo lại từ src và pom.xml đã đối chiếu. Không cần thư mục sandbox cũ.

```powershell
$ErrorActionPreference = 'Stop'
git rev-parse HEAD
git status --short --branch
$manifest = 'review/m4/summit141-inputs.json'
if ((Get-FileHash $manifest).Hash -ne '8DFE4D70B16EF660DEFA6EAF93ED6A83EDE8A7988E787B085D81C4CF92BBC210') { throw 'Sai manifest' }
$inputs = (Get-Content $manifest -Raw | ConvertFrom-Json).PSObject.Properties
if (@($inputs).Count -ne 793 -or @(Get-ChildItem src -File -Recurse -Force).Count -ne 792) { throw 'Khác số đầu vào' }
foreach ($entry in $inputs) {
    if ((Get-FileHash -LiteralPath $entry.Name -Algorithm SHA256).Hash -ne $entry.Value) { throw "Khác tệp $($entry.Name)" }
}
'793 tệp khớp Summit141'
```

Nếu khác, lưu danh sách chênh lệch, phân biệt sửa mới của người chơi với lỗi đồng bộ. Không khôi phục đè. Nếu khớp, trên Java 21 và Maven có cache, có thể tạo bản build riêng như sau. Đừng dùng tên thư mục đã tồn tại.

```powershell
$build = Join-Path $env:TEMP 'ashen-handoff141-build01'
if (Test-Path -LiteralPath $build) { throw 'Đã có thư mục build' }
New-Item -ItemType Directory -Path $build -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath 'src','pom.xml' -Destination $build -Recurse
Push-Location $build
try {
    mvn -o -B -DskipTests package *> package.log
    if ($LASTEXITCODE -ne 0) { throw 'Xem package.log' }
    Get-FileHash -LiteralPath 'target\AshenRPG.jar' -Algorithm SHA256
} finally { Pop-Location }
```

Chỉ bỏ qua test khi đóng đúng baseline đã đối chiếu. Nếu thay code, dùng bản sao mới, chạy kiểm thử tập trung rồi hồi quy offline trước khi đóng gói. Ghi hash mới, phiên bản Java, log và đường dẫn. Build không đồng nghĩa triển khai.

### 6. Thứ tự làm tiếp và tiêu chí chốt

1. **P0 — Kiểm tra bản đóng gói.** Dùng sandbox biệt lập, world và SQLite thử riêng. Chỉ localhost, chọn cổng trống khác 25755, ví dụ 25757 sau khi kiểm tra. Không nhân bản server đang ghi DB. Dùng snapshot đã tắt sạch và không mang theo thông tin đăng nhập hay cấu hình phát ra mạng. Kiểm đúng plugin, SHA, SQLite V4, startup và shutdown sạch.
2. **P1 — Sân mở và Guardian.** Nhân vật sạch chưa ghép gì. Kiểm sân không trừ mảnh, bind cũ bị từ chối, mở 1 hòm chỉ trừ 1, trước khi xong bước 4 chưa được vào Guardian. Sau bước 4 và đủ điều kiện khác, đăng ký không cần ghép chìa. Đối chiếu số dư, số lượt hạ và nhiệm vụ qua restart.
3. **P1 — Warden.** So người kết liễu, Warden và thành viên thường. Kiểm cùng bãi, trong/ngoài 32 khối, chênh cấp 5/6, rời đội và login lại. Ghi UUID, generation, encounter ID, XP/vàng/ví trước sau, /ashen hunt history, thông báo và ledger. Một lần thưởng hợp lệ không phát sinh ghi lại khi đọc lịch sử. Nếu không quan sát được hòm hoặc mảnh thì ghi NOT_RUN cho nhánh đó. Không ép RNG.
4. **P2 — Hành trình tự farm.** Dùng probe offline mới từ nhân vật mới qua 7 tầng với luật mở sân. Không dùng ca đã cấp sẵn ấn, vàng hay nguyên liệu để chứng minh tự farm. Sau đó ưu tiên Sylvaris từ trạng thái hoàn thành tầng 1 trên bản sao. Kiểm cổng hai chiều, vị trí sau reconnect, NPC, bãi theo cấp, loot đủ rèn, mini-boss, Guardian và mở tầng 3. Lặp lại theo tầng khi đủ điều kiện.
5. **P3 — Kinh tế và nghiệm thu.** Kiểm mua bán mảnh/hòm, tranh mua, bên bán offline, số dư trước/sau phí. Tổng hợp ngoại lệ M3–M6 và đề xuất kiểm tải riêng. Không tự chạy kiểm tải 100 người.
6. **Bàn giao lại Đạt.** Ghi bản đã thử, SHA-256, dữ liệu đầu vào, PASS/PARTIAL/FAIL/NOT_RUN, bằng chứng, lỗi còn mở và việc tiếp theo. Bổ sung mục đầu PROJECT_REVIEW.md, giữ tài liệu cũ. Không gọi dự án hoàn thành khi chỉ có test offline.

### 7. Giới hạn vận hành

- Không tự dùng Computer Use hoặc điều khiển client. Đạt đã yêu cầu ưu tiên hoàn thiện trước, bỏ qua client. Chuẩn bị checklist cho Skydive/Antigravity khi Owner yêu cầu chơi thử. Chỉ xem clip game đã cắt được chỉ định. Không mở hoặc chia sẻ bản ghi thô.
- Không sửa database thật, SQL trực tiếp, schema, PDC, owner/generation/revision, công thức hoặc tỷ lệ để làm test đạt. Giữ hai Greatsword gốc, 14 model V5, 28 texture R4 và bằng chứng cũ.
- Nếu phát hiện sai chủ/đời, mất hoặc nhân đôi vật phẩm, commit mơ hồ, dừng luồng liên quan và lưu bằng chứng. Không retry giao dịch mơ hồ, không tự cấp bù, không cấp lại delivered. Chưa có chứng nhận exactly-once hoặc crash-safe toàn diện.
- Không tự gỡ HOLD, triển khai production, đổi firewall/AuthMe, mở xác thực công khai, tích hợp Split01 hoặc BetterModel Player Disguise. BetterModel cho quái là phạm vi riêng. Các lần push tiếp theo cần theo chỉ đạo của Owner. Không đưa DB, backup, token, log riêng tư hoặc ZIP sandbox lên GitHub.
