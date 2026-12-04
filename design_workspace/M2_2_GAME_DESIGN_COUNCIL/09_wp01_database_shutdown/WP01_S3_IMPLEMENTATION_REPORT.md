# WP01-S3 — Character Recovery Log v2 và Applied Recovery Ledger v2

**Kết quả nghiệm thu:** 63/63 subcase S3 đạt. Tổng WP-01 đạt 81/97. Maven chạy 202 test và trả mã 0. 16 subcase S4 chờ Owner duyệt. Việc gọi recovery từ `CharacterManager` và `AshenRPG.onDisable()` thuộc S4.

## Kết quả Maven và phạm vi kiểm chứng

| Nhóm | Chạy | PASS | Failures | Errors | Skipped |
|---|---:|---:|---:|---:|---:|
| M2.1 + WP-02 | 121 | 121 | 0 | 0 | 0 |
| WP01-S1 + S2 | 18 | 18 | 0 | 0 | 0 |
| WP01-S3 | 63 | 63 | 0 | 0 | 0 |
| **Tổng** | **202** | **202** | **0** | **0** | **0** |

Đối chiếu từng `testcase` trong XML Surefire của lượt `mvn -q test` với ID ở Mục 6 cho kết quả ánh xạ một-một dưới đây. Test replay sử dụng SQLite trong `@TempDir`, transaction thực và trigger đếm các lần ghi. Nhóm kiểm thử compaction dùng file thật, ghi/force qua NIO, với kết quả đồng bộ thư mục POSIX/NTFS và điểm dừng I/O được điều khiển trong test. Bằng chứng này bao phủ các trạng thái khởi động lại đã liệt kê. Khả năng chịu mất điện vật lý trên từng loại ổ đĩa chưa được đo.

## Quyết định Owner và hành vi trên đĩa

- `character_recovery.log.seq` chỉ phục vụ ARCR. Frame big-endian dài 19 byte gồm magic `ARSQ`, version 2, long sequence không âm, CRC32 trên byte 4–12 và marker `0x5AA5`. Header 41 byte, state 76 byte và các CRC/identity của MAIN vẫn dùng đúng phạm vi Revision 13.
- Khi mở log, sequence hiệu dụng là số lớn hơn giữa sidecar đã xác thực và frame cuối trong MAIN. Nếu thiếu sidecar, khởi tạo từ MAIN. Trước compaction, ghi và force file tạm, đọc kiểm chứng, move sang `.seq`, đọc lại rồi thử đồng bộ thư mục. `.seq.tmp` không có thẩm quyền. Nếu chỉ còn stage cũ, khởi tạo qua `.seq.init.tmp` để giữ stage cũ cho tới khi marker chính đã xác minh. Sidecar hỏng được quarantine, ghi sự kiện và dừng; overflow khi append báo UUID ở mức SEVERE.
- Export từ chối `guild_id` chỉ chứa đúng một ký tự NUL vì chuỗi byte này trùng sentinel SQL NULL. Kết quả trả `recoveryExportSucceeded=false` và ghi `[DATA_RECOVERY_UNSAFE]` kèm UUID.
- Recovery và ledger chia sẻ máy trạng thái có descriptor riêng cho magic và đường dẫn. Replay kiểm chứng ledger trước khi áp dụng bản ghi, so canonical payload với SQLite khi cần và ghi ledger sau commit. Khi rescan giữa log thành công, các frame đã chứng minh được replay và ledger ghi nhận kết quả. File nguồn có span hỏng được giữ để rà soát thủ công.
- Nếu chưa chứng minh được độ bền của directory entry, terminal state và backup được giữ trong phiên hiện tại. Các thao tác cần sửa log đó sẽ fail closed trong thời gian giữ. Khi mở ở phiên sau, engine kiểm tra lại MAIN và ownership của các artifact trước khi dọn.
- Không triển khai S4. Cổng Cross-Cutting còn T12 và T31. Schema, YAML, `pom.xml` và toàn bộ file test baseline khớp byte với backup S2.

## Mã production mới

Cả bảy file thuộc package `com.ashenrealms.rpg.character.recovery`. Kiểm tra mã S3 cho kết quả 0 import Bukkit và 0 lần xuất hiện `setQueryTimeout`.

| File | SHA-256 |
|---|---|
| `src/main/java/com/ashenrealms/rpg/character/recovery/AppliedRecoveryLedger.java` | `A13364B680D6C0B09324C7D954877A9861D2300B9257CA849E6D023895848B3A` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/CharacterRecoveryLog.java` | `FBB2D0827D3E0331823B7AEFBE81BADD724E654F54A4AEDF4D69E99791DE2AE4` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/CompactionStore.java` | `0CA5D33F8B4E33931D71EB08F4E73207763DDADCEFB1E3DA2AF4024EABC0A589` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/LogImage.java` | `3590DE57A70CB6F69D242C9B4D1BE7A837F8B1A053633DA0935EFE5A8A2B4E86` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/Quarantine.java` | `272BD4EBE8A6DA18236F42EDE58BCF0252570437D40575D280715D1E4BE2208D` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/RecoveryFormat.java` | `2C1BD6B51526A3DEE98AF41BB38FB762FB2DC4E823DFE844912820E4515B0B35` |
| `src/main/java/com/ashenrealms/rpg/character/recovery/RecoveryStorageOps.java` | `F14F752A046C931509FCE3EEA559FF70BC5B1884CD1DD984D566BB6C188872D8` |

## Đối chiếu baseline

**54/54** file production có từ S2 khớp SHA-256 của `.backups/post_wp01_s2_20261202_224744/sha256.csv`.

| File được khóa | SHA-256 |
|---|---|
| `AshenRPG.java` | `767E1316F9F4A603B8F67783E67D1BF7B9C4302C94F8F12FB1041B7D29E69E02` |
| `CharacterManager.java` | `3C5486970DBEF053C66A5EBD7762F872864C7EF1E2E9E4812BA2FE451525E6F9` |
| `CharacterRepository.java` | `CF033BB28F39771E11A2FCB4828D35C63FB27CE57291B69200165BFBD1CDA435` |
| `DatabaseManager.java` | `41EFB1CB63BDD713A55C1894C07C4D43FAEC7B97DCBB6296C46E5DD33313C251` |
| `ResourceManager.java` | `82F3E2943C6C76F74C974592EF9EBA9C3A1BE0C41F58631544FC622031D03F50` |

Cả ba artifact sau khớp cả baseline M2.1 và bản sao S2.

| Artifact | SHA-256 |
|---|---|
| `server/plugins/AshenRPG.jar` | `00762C3F80281C5101FA1E60FF172EF13126D9B2AA2870BCBF45BE973724EDF2` |
| `target/AshenRPG.jar` | `A824B8CD91CB83CACE25DE557DF99280F831FAF605B1E80673B6B5196A34DB3E` |
| `test_runtime_server/plugins/AshenRPG/ashen_realms.db` | `796D227612C2B52CD464F25B75A98EAD2F4318838DDE86973D9050C78C317F0C` |

## Ánh xạ 63 subcase theo XML Surefire

| Subcase ID | ClassName.methodName | Kết quả |
|---|---|
| T13-1 | `RecoveryReplayTest.t13_1_invalidCrcIsQuarantined` | PASS |
| T14-1 | `RecoveryReplayTest.t14_1_partialTailReplaysPrefix` | PASS |
| T15-A | `RecoveryReplayTest.t15_a_repeatedReplay` | PASS |
| T15-B | `RecoveryReplayTest.t15_b_tiedAndDecreasingSequence` | PASS |
| T15-C | `RecoveryReplayTest.t15_c_preserveSequenceAndSidecarAcrossCompaction` | PASS |
| T18-1 | `RecoveryReplayTest.t18_1_exportFailureFlagsAffectedUuid` | PASS |
| T19-1 | `RecoveryReplayTest.t19_1_cleanupRequiresCommit` | PASS |
| T28-A-1 | `RecoveryReplayTest.t28_a_1_commitBeforeLedger` | PASS |
| T28-B-1 | `RecoveryReplayTest.t28_b_1_ledgerBeforeCleanup` | PASS |
| T28-C-1 | `RecoveryReplayTest.t28_c_1_successiveRestarts` | PASS |
| T29-1 | `RecoveryReplayTest.t29_1_equalTimestampDifferentPayload` | PASS |
| T30-A | `RecoveryReplayTest.t30_a_salvageOnlyVerifiedThirdFrame` | PASS |
| T30-N1 | `RecoveryReplayTest.t30_n1_noiseMarker` | PASS |
| T30-N2 | `RecoveryReplayTest.t30_n2_crcValidIdentityMismatch` | PASS |
| T30-N3 | `RecoveryReplayTest.t30_n3_invalidPayloadOrSequence` | PASS |
| T34-A1 | `ArcsMatrixTest.t34_a1_badHeaders` | PASS |
| T34-A2 | `ArcsMatrixTest.t34_a2_allocationGate` | PASS |
| T34-A3 | `ArcsMatrixTest.t34_a3_stageAbort` | PASS |
| T34-B1 | `ArcsMatrixTest.t34_b1_restore` | PASS |
| T34-B2 | `ArcsMatrixTest.t34_b2_stageAmbiguous` | PASS |
| T34-B3 | `ArcsMatrixTest.t34_b3_phaseTwoAbort` | PASS |
| T34-C1 | `ArcsMatrixTest.t34_c1_promoteNew` | PASS |
| T34-C2 | `ArcsMatrixTest.t34_c2_rollbackBoundaries` | PASS |
| T34-C3a | `ArcsMatrixTest.t34_c3a_published` | PASS |
| T34-C3b | `ArcsMatrixTest.t34_c3b_published` | PASS |
| T34-D1 | `ArcsMatrixTest.t34_d1_retention` | PASS |
| T34-D2 | `ArcsMatrixTest.t34_d2_terminalDamage` | PASS |
| T34-D3a | `ArcsMatrixTest.t34_d3a_quarantineCollision` | PASS |
| T34-D3b | `ArcsMatrixTest.t34_d3b_quarantineDedup` | PASS |
| T34-E1 | `ArcsMatrixTest.t34_e1_sameState` | PASS |
| T34-E2 | `ArcsMatrixTest.t34_e2_previousFallback` | PASS |
| T34-E3 | `ArcsMatrixTest.t34_e3_competingStates` | PASS |
| T34-E4 | `ArcsMatrixTest.t34_e4_previousIntegrity` | PASS |
| T34-F1 | `ArcsMatrixTest.t34_f1_phaseTwoAbort` | PASS |
| T34-F2 | `ArcsMatrixTest.t34_f2_restore` | PASS |
| T34-F3 | `ArcsMatrixTest.t34_f3_staleBackup` | PASS |
| T34-F4 | `ArcsMatrixTest.t34_f4_scenario` | PASS |
| T37-1 | `RecoveryReplayTest.t37_1_identicalLedgerDuplicates` | PASS |
| T37-2 | `RecoveryReplayTest.t37_2_conflictingLedgerEntries` | PASS |
| T37-3 | `RecoveryReplayTest.t37_3_orderIndependentLedgerAndClockAnomaly` | PASS |
| T37-4 | `RecoveryReplayTest.t37_4_orphanLedgerEntrySurvivesCleanup` | PASS |
| T37-5 | `RecoveryReplayTest.t37_5_partialTailAndCorruptMiddle` | PASS |
| T38-A1 | `ArlsMatrixTest.t38_a1_badHeaders` | PASS |
| T38-A2 | `ArlsMatrixTest.t38_a2_allocationGate` | PASS |
| T38-A3 | `ArlsMatrixTest.t38_a3_stageAbort` | PASS |
| T38-B1 | `ArlsMatrixTest.t38_b1_phaseTwoAbort` | PASS |
| T38-B2 | `ArlsMatrixTest.t38_b2_restore` | PASS |
| T38-B3 | `ArlsMatrixTest.t38_b3_restore` | PASS |
| T38-C1 | `ArlsMatrixTest.t38_c1_promoteNew` | PASS |
| T38-C2 | `ArlsMatrixTest.t38_c2_rollbackBoundaries` | PASS |
| T38-C3a | `ArlsMatrixTest.t38_c3a_published` | PASS |
| T38-C3b | `ArlsMatrixTest.t38_c3b_published` | PASS |
| T38-D1 | `ArlsMatrixTest.t38_d1_retention` | PASS |
| T38-D2 | `ArlsMatrixTest.t38_d2_terminalDamage` | PASS |
| T38-D3a | `ArlsMatrixTest.t38_d3a_quarantineCollision` | PASS |
| T38-D3b | `ArlsMatrixTest.t38_d3b_quarantineDedup` | PASS |
| T38-E1 | `ArlsMatrixTest.t38_e1_sameState` | PASS |
| T38-E2 | `ArlsMatrixTest.t38_e2_previousFallback` | PASS |
| T38-E3 | `ArlsMatrixTest.t38_e3_competingStates` | PASS |
| T38-E4 | `ArlsMatrixTest.t38_e4_previousIntegrity` | PASS |
| T38-F1 | `RecoveryReplayTest.t38_f1_compactedLedgerLookupByIdentity` | PASS |
| T38-F2 | `RecoveryReplayTest.t38_f2_compactedLedgerConflictsWithSource` | PASS |
| T38-F3 | `RecoveryReplayTest.t38_f3_compactedLedgerMiddleCorruption` | PASS |

## Backup sau S3

Mốc `.backups/post_wp01_s3_20261202_231805/` chứa toàn bộ `src/main/`, `src/test/`, `pom.xml`, bộ tài liệu WP-01 và ba artifact bảo vệ. File `sha256.csv` liệt kê từng đường dẫn tương đối và hash. Từng bản sao được đọc lại và so sánh với file nguồn.
