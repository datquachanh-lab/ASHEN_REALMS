# M3_02 · Kiến trúc và hợp đồng tích hợp

**ASHEN REALMS: THE ETERNAL TOWER · M3-CR-001 · Revision 1.3 · 06/12/2026**

**DOCUMENTATION ONLY — NO IMPLEMENTATION / BUILD / TEST EXECUTION / PAPER BOOT / DEPLOY / GIT MUTATION.**

Baseline báo cáo: `f150f01` (`m2.2-wp03-complete`), 655/655 PASS, 58 suites. Chưa xác minh độc lập local. 9/9 lựa chọn Owner đã duyệt; hợp đồng kỹ thuật mới là PROPOSED, tham số chưa duyệt là PENDING_OWNER.

## 1. Tầng kiến trúc
Pure-Java items/database/stats/crafting → Paper adapter (hotbar, equipment, asset resolver, Blacksmith). Dùng key/string không import Bukkit/Paper trong domain. Tận dụng StatModifierProvider/EQUIPMENT, DatabaseManager serial worker, MigrationRunner, PaperCombat.Contributions, recovery hiện hữu. Không sửa V1/V2 hay tạo Combat/Death System thứ hai. Chi tiết chữ ký API cần đối chiếu local f150f01.

## 2. Schema V3 (PROPOSED, gate S1)
- item_instances: tier CHECK 1..7, durability 0..max, max>=1, revision>=0; giữ instance_id, owner_uuid, template_id, rarity, sockets/runes. enhancement_level chỉ là dữ liệu legacy: giữ giá trị lịch sử, item mới=0, không cộng bonus, không dùng làm tier. Chính sách ánh xạ legacy/invalid rows và bồi hoàn cần duyệt; không tự reset.
- player_equipment: unique owner+slot, unique instance, FK/ownership cùng owner; slot taxonomy gồm phụ kiện, set membership và rune eligibility phải chốt trước S1.
- item_tx_ledger: tx_id unique, owner, action, payload fingerprint, expected revision, immutable outcome, projection state.
- material_balances (đề xuất): owner+key unique, quantity>=0; đá có key theo Tier. Gold dùng authority hiện hữu; kiểm toán shared transaction port, WP03 cache/recovery và publish sau commit. Không nested blocking DB worker.
- pity_state: instance+target tier unique, count>=0. Death ledger: stable event token + instance unique. Không dùng high-watermark numeric nếu chưa chứng minh identity qua restart. FK/constraint, migration rollback, schema version và legacy data validation phải xác minh trên SQLite fixture.

## 3. FIX-01 — transaction / recovery
Đề xuất SQLite là authority của nguyên liệu/đá và item, inventory là projection, cần Owner chốt trước S1. Trong một transaction worker: xác minh owner, slot, unlock, revision, debit A/B/stone/Gold, lưu RNG outcome, cập nhật pity/tier/item, ghi ledger. Cùng tx_id+payload trả kết quả cũ; khác payload bị từ chối. Commit trước publish/cache. Nếu Gold không tham gia cùng connection, dừng và thiết kế port; không tuyên bố atomic. Không lấy Bukkit ItemStack làm authority thứ hai. Reconcile toàn bộ managed projection theo instance/owner/revision trước khi cho tương tác; loại duplicate managed projection, không chạm đồ Vanilla; thiếu projection tái tạo hoặc pending claim khi full. Chặn transfer/drop/storage không có authority tương ứng. Test crash trước commit, sau commit trước delivery, sau delivery trước ack, sau ack trước player save, restart, disconnect, retry, shutdown. Nếu Owner muốn material ItemStack vật lý cần custody protocol riêng; chưa được duyệt.

## 4. FIX-02 — durability
Tái sử dụng death claim/recovery hiện tại. Kiểm chứng stable death identity qua restart; nếu thiếu, đề xuất mở rộng existing recovery với token bền vững. Capture instance IDs tại death claim, ghi durable intent trước khi replay; dedup ledger và decrement cùng transaction, retry không áp dụng lại. Stale session không mutate. Chính sách mức mất, repair và trang bị BROKEN chờ duyệt.

## 5. FIX-03/04 — stat, weapon, preview
Rarity: Common 1.00, Uncommon 1.08, Rare 1.18, Epic 1.32, Legendary 1.50, Mythic 1.75. Tier multipliers đề xuất 1/1.15/1.32/1.52/1.75/2.02/2.35, chưa khóa. Weapon Power thay base slot 1, không đưa lần nữa vào EQUIPMENT; stat phụ riêng. LEGACY/TUTORIAL chỉ fallback trong context tương thích được kiểm chứng; UNEQUIPPED/BROKEN đề xuất chặn đòn phụ thuộc vũ khí trong M3 mode, INVALID chặn trước cost/cooldown/damage, EQUIPPED_VALID dùng power thực. Không bypass bằng chuyển mode; kiểm owner, class, unlock, slot, revision, durability. Snapshot stats/weapon cùng version tại cast commit, delayed impact theo contract hiện hữu. Unarmed/broken policy chưa duyệt. Preview dùng hypothetical immutable loadout, cùng calculator với equip thật, không mutate DB/cache/listener; reject stale quote. Audit API trước khi khóa signature.

## 6. Enhancement state machine
Validate tier<7, ownership, unlock, required stones, expected revision và policy; roll một lần cho tx_id (server-side); Pity có thể bảo đảm thành công theo threshold được duyệt. Success: tier+1, giữ instance/owner, cập nhật stat/model projection, reset pity theo policy. Failure: không tăng Tier; đề xuất chỉ mất đá, không vỡ/giáng cấp, tăng pity; hậu quả chính thức chưa chốt. Retry trả outcome đã commit, không roll lại. T7 reject trước debit/RNG. Giữ Rarity/rune/socket/set identity theo đề xuất cần duyệt. Fusion 5:1 adjacent tier, reject T8; gate tầng và stone tier đích là đề xuất. Cấu hình sáu transition rows, không có +10 path.

## 7. Asset contract
Tách Gameplay Template, Item Instance, Item Model, Equipped Armor Model, Gender Variant, Character Rig, Texture, Animation Binding. Stable template_id + tier → mapping metadata; Paper resolver chỉ resolve placeholderKey/modelKey. Không giả định item_model giải quyết custom armor/player rig. Không đổi asset LOCK; audit naming/slot/male-female mapping trước gộp. 12 dòng vũ khí là scope gameplay; 588 biến thể = 7×12×7 lý thuyết.
