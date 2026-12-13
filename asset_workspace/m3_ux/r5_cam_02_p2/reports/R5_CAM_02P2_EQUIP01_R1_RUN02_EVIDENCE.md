# EQUIP01-R1-RUN02 — CONFIRMED_FOR_OBSERVED_EVENT

**P0-01 PARTIAL; S5 HOLD; không có gameplay fix.** Kiểm chứng hậu nghiệm ngày 09/12/2026 chỉ từ hai latest.log và ảnh được chỉ định trong `env_equip01_r1_run01`, cùng EquipmentTrace.java R1 để giải nghĩa scalar row. Không khởi chạy lại, sửa source/config, build/test hoặc thay stage.

## Phạm vi phiên và provenance

Đây là RUN02 được duyệt riêng, một lần mở/join loopback/disguise theo bàn giao của Dot, khác lượt trước bị firewall chặn chưa join. Dot xác nhận Loader0.16.9/Minecraft1.21.4, R1 SHA `A82DB0A79096D5E6D3459A534D1C4A73C64750F402DB5D97FF644F7F81587B1E`, hai flags bật, shutdown và phục hồi Directory/Release1.21.4; lượt kiểm này không đọc lại binary/launcher để xác minh các thao tác đó. Command server có thêm `-Dpaper.disableChannelLimit=true` theo bàn giao, không giả định flags giống các phiên trước hoặc suy ra kết quả tổng quát. Không thay firewall trong RUN02; không manual sync theo biên bản phiên.

## Cặp trước/sau xác nhận được

Client dòng154: C3 cuối generation1 có kiếm/khiên, selected0, revisions4/4, mono_ns53387612966400. Dòng155: lifecycle chuyển generation2 tại53387794556600.

Dòng206 có đúng31 scalar theo schema source R1: invocation1, epoch1, tracker2, status1 COMPLETE, presenceMask3. Mask3 xác nhận **cả hai hand entries có mặt**; input MAINHAND và OFFHAND đều rawID−1/count0/damage0, tức EMPTY tường minh, không phải ABSENT.

| Quan sát trong cùng invocation | Giá trị |
|---|---|
| E0 time | 53387911159000 ns |
| E0 inventory thật | main rawID864/count1/damage0; offhand rawID1214/count1/damage0, tương ứng ngữ cảnh kiếm/khiên trong C3 |
| E0 selected/revisions | 0 /4 /4 |
| E1 time | 53387911234700 ns |
| E1 inventory thật | main và offhand rawID−1/count0/damage0 |
| E1 selected/revisions | 0 /4 /4, không đổi |

E0→E1 dài75.7µs trong phép đo này; đây không phải benchmark overhead hay thời gian mạng. Cặp hoàn tất chứng minh **equipment handler được quan sát nhận hai hand entries EMPTY và trạng thái inventory local đổi từ có đồ sang EMPTY qua chính invocation đó**. Đây là bằng chứng mutation trước render của sự kiện này, không chỉ suy từ khoảng trống C0–C2 hoặc ảnh. Không mở rộng thành nguồn phát packet, lỗi logic server, hay nguyên nhân historical B9 corrected failure.

## Đối chiếu với mẫu theo sau và ảnh

- Lifecycle gen2 ở dòng155 trước E1 khoảng116.6781ms.
- C3 trống đầu tiên dòng157 ở53387913380500, sau E1 **2.1458ms**; main/offhand và player slots36/45 đều EMPTY, selected0/revisions4/4.
- C4 MAIN_HAND dòng158 sau E1 **102.8108ms**; C4 OFF_HAND dòng159 sau E1 **103.1977ms**, đều EMPTY. Đây là đầu vào renderer, không phải pixel.
- Dòng181 ghi F2 `2026-12-09_15.09.44.png`. Ảnh được xem cục bộ cho thấy hotbar trống, tay trống và không thấy khiên. Cùng phiên, khoảng7 giây sau chuyển trạng thái; **không phải cùng frame hay bằng chứng thời điểm chính xác E1**. Không upload ảnh/log thô.

Phải xếp theo mono_ns của observation; dòng206 được flush lúc15:09:53 không có nghĩa mutation xảy ra lúc disconnect.

## Tính đầy đủ và giới hạn

Dòng207 EQUIP01_END: epoch1, pairs1, overflow0, incomplete0, invalid0, rejected_joins0, capacity64. Cặp COMPLETE duy nhất nằm trong cap; không chứng minh mọi loại packet/nhánh đều được đo. P1TRACE_END dòng569 recorded112/dropped0. HUD01_END dòng567 stored35/frames3325, partial0/abnormal0/drop0/overwrite0/throttled3290; HUD chỉ bổ trợ, caveat publication HUD cũ không được nâng thành đã kiểm chứng bởi counters này.

Tìm đúng markers trong server log: correction=false có2 lần; slot36 kiếm và slot45 khiên mỗi marker có2 lần; một harness disguise và một owner generation2; có loopback127.0.0.1 và stopping server. P0SYNC=0; ClientboundSetEquipmentPacket=0; các tên class container full/slot được tìm cũng0. **Không thấy tên equipment trong logger giới hạn không chứng minh packet vắng mặt.** Client record đã xác nhận invocation nhưng server markers không xác định emitter, gói gốc/trước biến đổi hoặc ordering đường server của chính packet đó. Không có corrected auto-sync trong phiên này, nên không gọi đây là tái hiện B9 sau correction. Không có snapshot Paper đồng thời tại E0/E1 để xác nhận inventory server lúc đó.

## Một bước tiếp theo được đề xuất, chưa thực hiện

Rà chỉ đọc có mục tiêu **provenance phía server của EntityEquipmentUpdate gửi tới owner lúc disguise** trong đúng bridge/BetterModel đang dùng, để xác định điểm tạo/chuyển tiếp và điều kiện chọn recipient/local entity. Không broad packet dump, không chạy thêm runtime hoặc implementation trong lượt này. Kết luận CONFIRMED_FOR_OBSERVED_EVENT chỉ áp dụng sự kiện client đã đo; P0-01 vẫn PARTIAL, S5 HOLD.
