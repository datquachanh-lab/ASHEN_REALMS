# M3-VF-01 · Manifest của lát cắt hai client

| Thành phần | Danh tính và căn cứ |
|---|---|
| VERIFIED · Source | HEAD khi kiểm: 3381a9ea06dd7c5144768bf8d6f074ece86930d7. Commit cuối chạm src hoặc pom.xml: b9c2613acd88ae458a2af4236db7368bcf3d29da. git status cho hai đường dẫn đó sạch tại thời điểm đọc. |
| VERIFIED · Binary chọn để thử | target/AshenRPG.jar, 15.160.247 byte, SHA-256 974171BC745F5754EDDB6C1C49AD9E6B42323322DCDAAE43C8C973500DBF4154. Khớp M3_RUNTIME_REGRESSION_REPORT.md và M3_REAL_CLIENT_ACCEPTANCE_CHECKLIST.md trong design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH. JAR đóng gói khai báo AshenRPG 1.0.0-SNAPSHOT, entry com.ashenrealms.rpg.AshenRPG, API 1.21.4. |
| UNKNOWN · Commit tạo binary | Manifest trong JAR ghi Java 21 và Maven JAR Plugin, không ghi Git SHA. JAR không được Git track. HEAD và commit mã cuối là mốc đối chiếu source; chưa có attestation buộc hash binary vào một trong hai commit. Tiêu chí thực nghiệm là đúng hash binary trên. |
| VERIFIED · Java và Paper | JDK sẵn có tại C:/Program Files/Eclipse Adoptium/jdk-21.0.13.10002-hotspot/bin/java.exe. Paper 1.21.4 build 232 theo hồ sơ sandbox. Từ asset_workspace/m3_ux/r5_cam_02_p2/env_equip01_r1_run01/paper_sandbox: paper-1.21.4.jar (bootstrap) SHA-256 5EE4F542F628A14C644410B08C94EA42E772EF4D29FE92973636B6813D4EAFFC; versions/1.21.4/paper-1.21.4.jar (runtime) 9CD431F4B77D66A3BD565C01720DAE617843684A363C4D9AD2EAB590F8450819. |
| VERIFIED · Dependency | pom.xml: paper-api 1.21.4-R0.1-SNAPSHOT provided, SQLite JDBC 3.49.1.0 compile; org/sqlite/JDBC.class có trong JAR chọn. JUnit thuộc test. Không dùng original-AshenRPG.jar làm plugin. |
| PROPOSED · Allowlist | Một plugin duy nhất: plugins/AshenRPG.jar. Paper và thư viện bootstrap là nền server. Hai client Minecraft Java Edition Release 1.21.4 nguyên bản. Không đưa BetterModel, bridge, harness, Fabric Loader/API, companion hoặc profile launcher của sandbox cũ vào đích. Không cài plugin JDBC riêng. |
| UNKNOWN · Phụ thuộc khi chạy | Chưa thử cold start Paper từ cache cô lập, tính đủ fixture hoặc hai tài khoản thử được xác thực. Thiếu vật tư thì dừng trước lượt tương ứng. Không tải mới hay tự build. |

PROPOSED — Dùng lại đúng binary trên, **0 build**. Kiểm lại cả hash nguồn và bản sao trước lần khởi động và restart. QA cũ nhận diện baseline và gợi ý ca thử; kết quả VF-01 bắt đầu là NOT_RUN.

### Điều chỉnh kế hoạch theo quyết định mới nhất của Owner
Owner không có hai tài khoản Java chính thức để thử. Thay yêu cầu tài khoản của phương án online trước đây bằng đề xuất hai danh tính tổng hợp cố định trong sandbox loopback Offline Mode. Client vẫn phải là Release Vanilla 1.21.4; launcher tương thích đã có (bao gồm TLauncher) cần được kiểm độc lập với bản game thực nạp. Hash Core/Paper và allowlist plugin giữ nguyên. Preflight đã đối chiếu 84 artifact thư viện có rule Windows theo version JSON với cache, không phát hiện thiếu hoặc lệch SHA-1; khả năng khởi chạy hai client từ cache vẫn UNKNOWN. Không suy ra xác thực production.
