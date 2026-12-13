# M3-VF-01A · OFFLINE_LOCALHOST · SERVER_SMOKE_PASS

Một lần cold start và stop sạch, 0 người chơi. Console: .runtime_sandbox/m3_vf_01/evidence/OFFLINE_LOCALHOST-server-smoke-console.txt. Sandbox, log và DB sau stop được giữ tại chỗ.

| Kiểm tra | Kết quả |
|---|---|
| Đường dẫn và binary | Kiểm tra ancestor/cây server không có reparse point, nguồn và bản sao AshenRPG cùng SHA-256 974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154. Paper bootstrap 5EE4F542F628A14C644410B08C94EA42E772EF4D29FE92973636B6813D4EAFFC, runtime 9CD431F4B77D66A3BD565C01720DAE617843684A363C4D9AD2EAB590F8450819. |
| Khởi động | Java 21.0.13.1, Paper 1.21.4-232 @12d8fe0; Done (20.953s). Dùng cache Paper đã có. Paper remap server/plugin cục bộ trong cold start. |
| Listener | Netstat theo PID 25876 chỉ thấy TCP LISTEN 127.0.0.1:25641. online-mode=false, max-players=2, pack rỗng, query và RCON tắt. Console list trả 0/2. |
| Plugin | Paper khởi tạo đúng một Bukkit plugin, AshenRPG 1.0.0-SNAPSHOT; Core ghi enabled successfully. Không có BetterModel hoặc companion. spark là profiler đi kèm Paper. |
| SQLite | Core báo áp dụng migration v1–v3 và sẵn sàng với schema v3. Sau stop, mở plugins/AshenRPG/ashen_realms.db bằng SQLite mode=ro: integrity_check = ok; schema_migrations chứa 1,2,3; 11 bảng, gồm players, character_resources, player_equipment, item_tx_ledger; players = 0. Không sửa SQL hoặc tạo profile. |
| Khởi tạo các miền | Log xác nhận trực tiếp Stat & Resource Foundation, CLAMP_CURRENT, 30s. Với các miền không ghi dòng riêng, dùng mốc enable thành công kết hợp bytecode onEnable của đúng JAR: CharacterManager.open @344, EquipmentManager @560, BlacksmithGui @853, PaperCombat @877, PaperSkills.open @894. Bằng chứng về khởi tạo; không thử cast, craft hay transaction. |
| World và combat | World mới vf01_world cùng hai dimension phụ được lưu. File plugins/AshenRPG/combat.yml ghi chính xác combat-worlds gồm vf01_world; PaperCombat.managed dùng danh sách này khi không rỗng. Xác minh cấu hình và world thực, chưa chạy một combat event. |
| Warning/exception | Cảnh báo build cũ và offline/insecure mode. spark dùng Java engine trên Windows. Lệnh console version kích hoạt PaperVersionFetcher, báo ConnectException: Connection refused khi tra bản cập nhật qua proxy loopback chặn HTTP(S). Build thực đã được xác minh từ bootstrap. Không phát hiện lỗi lifecycle Core. |
| Shutdown/flush | Console stop lúc 18:18:40; AshenRPG báo disabled cleanly, resources released. Paper ghi đã lưu cả ba dimension. PID thoát mã 0, sau stop không còn listener 25641. SQLite đọc lại được schema hoàn chỉnh. Không có người chơi hoặc dirty character để kiểm flush dữ liệu nhân vật. |

Đã tạo eula.txt trong sandbox theo xác nhận Owner, đặt offline mode và khai báo managed world. JVM dùng proxy HTTP(S) loopback không phục vụ và system property Paper.DisableClassPrioritization=true; các thiết lập chỉ áp dụng tiến trình này. Không thử launcher, client, restart hay load test.

Ngân sách VF-01 cộng dồn: 1/2 Paper, 0/2 client, 0 build/download/retry. Ma trận 12 ca giữ nguyên. Gameplay, multiplayer, persistence nhân vật và production NOT_TESTED. Dừng tại Owner Gate.