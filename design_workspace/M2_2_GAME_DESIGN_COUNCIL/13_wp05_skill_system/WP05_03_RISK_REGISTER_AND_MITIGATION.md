# WP05_03 · Sổ rủi ro và biện pháp kiểm soát

**ASHEN REALMS: THE ETERNAL TOWER · M2.2b Skill System & Kits · Revision 1.0 · 03/12/2026**

**LOCKED** áp dụng cho các hợp đồng kế thừa từ Blueprint, WP-01/02 và WP04_06 Rev 1.5. **PENDING_OWNER** áp dụng cho Q01..Q30. **DEFERRED** gồm WP-03, WP-06, M3, M6 và vận hành. Baseline của WP04-S5 là **279/279 PASS**. Hồ sơ WP-05 đang ở bước thiết kế.

## 1. Rủi ro và điều kiện đóng

P0 chặn bàn giao vì nguy cơ mất dữ liệu/đồ, sai ownership hoặc phá baseline. P1 chặn nghiệm thu hành vi liên quan. Cả 14 mục còn mở ở thời điểm lập kế hoạch. Số trong cột bằng chứng là hậu tố WP05-QA.

| Mã | Mức | Dấu hiệu và tác động | Kiểm soát dự kiến | Bằng chứng để đóng |
|---|---|---|---|---|
| WP05-R01 | P0 | YAML class đã ký làm đỏ oracle Vanguard rỗng trong một test M2.1. | S1 lưu inventory định danh, trình Owner cách cập nhật đúng assertion tài nguyên đóng gói, giữ nguyên test ID và các assertion race/STR/fallback. Kiểm fallback rỗng bằng fixture riêng nếu cần. Không bỏ test. | 01, 02 · XML S5 đối chiếu từng ID |
| WP05-R02 | P0 | Hit combat Tower rơi về vanilla hoặc cấp SessionKey giả cho mob (Q19). | Nhánh NON_PLAYER có EntityId/generation và pool riêng. Player sink giữ guard S4. Chỉ một owner commit hit. | 11, 12 · damage/Poise/CC của mob và boss |
| WP05-R03 | P0 | PDC guard nuốt F hoặc mất đồ thật lúc túi đầy (Q23). | Dispatcher chung F, hủy swap kể cả Dodge bị từ chối. Kiểm đích sơ tán, xác nhận nhận đủ mới thay slot bằng icon. | 13, 14 · số lần Dodge và bảo toàn stack/meta |
| WP05-R04 | P0 | Icon thoát qua inventory, death, frame hoặc craft. | Guard nguồn/đích và cursor, kiểm tay/offhand, container/hopper/bundle; quyền cast từ slot + CharacterData. Lọc drops và sync idempotent. | 13, 14 · ma trận thao tác và inventory trước/sau |
| WP05-R05 | P0 | Dodge, Stagger, commit, thiếu MP và quit tranh terminal (Q22). | Một token/quote, một settlement owner-thread, chống re-entry, invalidate epoch/life, chỉ phát effect sau commit. | 05, 06, 16 · ledger một charge hoặc một fizzle |
| WP05-R06 | P1 | Focus tiêu nhầm, hồi tố CD hoặc vượt −4 s/35% (Q16). | Ready/consume/expiry tách biệt, snapshot khi commit hợp lệ, deadline bất biến. | 04 · lịch deadline trước/sau |
| WP05-R07 | P1 | High Elf bị phụ phí MP trên bonus race (Q05). | Lấy pre-racial profile đã qua class ở nguồn tính giá. Chốt tie-round, kiểm hai phía ngưỡng 220. | 03 · cặp profile cùng preMP |
| WP05-R08 | P0 | Blink xuyên tường/đổi cao độ hoặc Veil tạo i-frame/ambush/reset boss (Q18/Q29). | Kiểm collision/LOS và deadline 0,8 s ở commit; lưu mốc Dodge thành công; bỏ targeting tạm của Veil theo oracle riêng. | 06, 09, 15 · biên hình học và log trạng thái boss |
| WP05-R09 | P0 | Extension mới mất duel/durability, grant cũ proc hai lần (Q24). | Composition có default tương thích, consume-once và stable event ID. Phân biệt break/expiry/replace. | 08, 10, 12 · đếm callback và source grant |
| WP05-R10 | P1 | Fixture chọn nhầm dị bản Final/Revised/model/CSV (Q01–Q15, Q30). | Gắn decision/version/phase cho mỗi fixture. Tách expected value theo tier khỏi hit thật có roll cố định. | 01, 03, 07–10 · 31 ID, 93 tham chiếu, fixture theo lựa chọn ký |
| WP05-R11 | P0 | Projectile/AoE trùng vanilla hoặc DoT tiếp tục tick sau đổi world/quit (Q20/Q21). | Dedupe impact theo cast/phase/ordinal/target, token world/đời. Dọn effect và bỏ nhịp lỡ. | 11, 12, 15, 16 · một HP delta, không pulse muộn |
| WP05-R12 | P0 | State và callback cũ rò sang phiên mới (Q28). | Kiểm SessionKey và generation đời trước materialize, compare-and-remove, prune deadline có hạn, detach observer khi đóng. | 15, 16 · reconnect/respawn/disable với queue chưa drain |
| WP05-R13 | P1 | Stun bị tính như Poise Break hoặc vượt trần slow (Q06/Q27). | Tách StaggerResult, HARD_CC/ROOT và slow. Boss theo conversion đã ký, cap slow boss 30% / thường 50%. | 05, 08, 11 · cùng chuỗi CC trên ba TargetKind |
| WP05-R14 | P0 | Logic skill lấn sang persistence, HUD, 20-heart hoặc deploy. | Giới hạn package/diff và quyền S5, không ghi temp state vào DB, route resource qua seam hiện có. Bàn giao runtime nhiều client cho WP-06. | 02, 16 · rà import, diff phạm vi, manifest và SHA ở S5 |

## 2. Bằng chứng riêng cho R01

**Kiểm kê test đọc YAML.** Trong src/test chỉ thấy **StatFoundationTest.yamlConfigsLoadCleanlyAndFallbackSafelyOnInvalidValues** mở trực tiếp cả config/classes.yml và config/races.yml (dòng 142–165). Test đọc thêm stats.yml, kiểm STR=10, đúng hai modifier resource cho High Elf và `VANGUARD.isEmpty()` trên danh sách stat modifier. Assertion ở dòng 165 chắc chắn xung đột khi parser nạp đúng DEC-03. Phần fallback config hỏng cuối method vẫn có giá trị. RaceAndClassModifierTest dùng blueprintDefaults() với map class rỗng trong Java. Wp04StatConfigReaderTest.packagedCombatDefaultsMatchOwnerSignOff chỉ mở config/stats.yml. Các fixture StatManager dùng blueprintDefaults() trong AshenCommandTest, Milestone21IntegrationTest, ResourceFoundationTest, nhóm ResourcePersistence/PostPatch, PlayerConnectionListenerHardeningTest, StatManagerHardeningTest và Wp01S4WiringTest không trực tiếp đọc hai YAML này. [Test đóng gói](../../../src/test/java/com/ashenrealms/rpg/StatFoundationTest.java) · [Test mặc định](../../../src/test/java/com/ashenrealms/rpg/RaceAndClassModifierTest.java) · [Reader WP-04](../../../src/test/java/com/ashenrealms/rpg/stats/Wp04StatConfigReaderTest.java)

Khi S1 được mở, việc chấp thuận DEC-03 xác định được giá trị đúng của dữ liệu sản phẩm. Cần ghi rõ phạm vi điều chỉnh test harness với Owner trước khi sửa assertion cũ. Nghiệm thu yêu cầu định danh cũ vẫn chạy, kiểm các modifier Vanguard đúng giá trị cụ thể và các test khác giữ ý nghĩa cũ. Nếu chưa được phép thì báo gate S1 chưa đạt. Thiết kế hiện tại chưa chỉnh test và chưa có kết quả hồi quy mới.

## 3. Xử lý phát hiện

Lưu decision, test ID, input, clock/roll, expected/actual và đường commit gây lỗi. Người phụ trách chặng đối chiếu [QA](WP05_05_TEST_AND_QA_PLAN.md) trước khi bàn giao. Với sai khác giữa các nguồn, chuyển đúng mã sang [WP05_06](WP05_06_OWNER_DECISION_REGISTER.md); giữ nguyên oracle đã ký ở WP-04.
