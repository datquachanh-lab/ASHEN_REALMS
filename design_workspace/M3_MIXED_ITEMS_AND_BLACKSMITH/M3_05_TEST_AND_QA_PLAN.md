# M3_05 · QA và nghiệm thu

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

| QA | FR | Chặng | Subcases và oracle |
|---|---|---|---|
| M3-QA-01 | 01 | S1 | **[PASS — Verified `#13`]** V2→V3 DB có legacy +level, bad rows, rollback/restart; bảo toàn V1/V2, integrity OK |
| M3-QA-02 | 01 | S1 | **[PASS — Verified `#13`]** CRUD, tier 0/8 reject, durability bounds, owner/slot unique, revision, ledger duplicate/payload mismatch, wallet nonnegative, WP03 coexistence |
| M3-QA-03 | 02 | S2 | **[PASS — Verified `#19`]** 28 race/class × 7 tier × 6 rarity, 12 weapon lines, rune/set/accessory; exact approved numeric oracle, no double stat |
| M3-QA-04 | 02 | S2 | **[PASS — Verified `#19`]** Equip/remove, stale epoch/revision, hypothetical preview equals committed calculation, no mutate/listener, CLAMP_CURRENT |
| M3-QA-05 | 03 | S2 | **[PASS — Verified `#19`]** 6 weapon states; all slot-1 profiles; invalid deny before side effects; no fallback exploit; same snapshot revision |
| M3-QA-06 | 03 | S2 | **[PASS — Verified `#19`]** PDC protected keys, owner/instance identity, fullbag, duplicate/stale projection, no managed transfer bypass, legacy tests unchanged |
| M3-QA-07 | 04 | S2 | **[PASS — Verified `#19`]** Stable death token, capture equipped IDs at claim, relog/restart, crash before/after commit, same death dedup, new death applies |
| M3-QA-08 | 04 | S2 | **[PASS — Verified `#19`]** BROKEN no benefit, durability bounds, repair domain restoration, rune/set eligibility follows approved policy |
| M3-QA-09 | 05 | S3 | **[PASS — Verified `#25`]** A+B craft T1 only; reject T2–T7; Gold/rarity gates; insufficient resources, crash before/after commit, rollback, fullbag, stale cache |
| M3-QA-10 | 05 | S3 | **[PASS — Verified `#25`]** Six transitions, deterministic injected RNG success/failure, Pity threshold/reset, retry no reroll/debit twice, Fusion 5:1, T7 reject before debit, no +10 path, rune/socket retention, rune/broken socket operations |
| M3-QA-11 | 06 | S3 | **[PASS — Verified `#25`]** GUI duplicate click, disconnect, delivery-before-ack/ack-before-save, restart reconciliation, repair, accessory slots, full set 2/4/6, asset mapping |
| M3-QA-12 | 06 | S4 | **[PASS — Verified `#29`/`#32`]** Exact 655 baseline identities + 36 M3 = 691/691 PASS across 65 suites, 0 fail/error/skip, 28 Race×Class balance validation (`84` `[M3-BALANCE]` rows), isolated Paper 1.21.4 headless sandbox boot/stop (`EXIT_CODE=0`), `target/AshenRPG.jar` ZIP CRC (`625` entries, `0` errors), `WP05-S5-EX-01` clean, protected `server/` & `test_runtime_server/` hashes unchanged. *(Real-client GUI click check remains manual Owner checklist.)* |

**12/12 QA PASS (`691/691 PASS` across `65` suites, `#32`).** JUnit 5 + `@TempDir` DB, `0` `Thread.sleep`; domain `0` Bukkit/Paper; no production DB touched. Live mob loot drop belongs to M4 (`P08`).
