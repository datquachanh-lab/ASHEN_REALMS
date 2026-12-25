# ASHEN REALMS: THE ETERNAL TOWER
## Thiết kế gameplay tổng hợp V2

**16/12/2026 · Minecraft Java 1.21.4 · Paper 232 · Java 21 · SQLite V4 · RELEASE HOLD**

> **Cập nhật 22/12/2026.** [Tiến độ hiện hành](PROJECT_REVIEW.md). Đã kiểm trên hai client mẫu [tổ đội, bang, trao đổi](review/m4/SKYDIVE52.md) và trên một hồ sơ [cổng Nexus đến Dawnwatch](review/m4/QA12_SKYDIVE.md). [Townwalk57](review/m4/SKYDIVE57.md) bổ sung hiển thị kỹ năng cho đồng đội. Hình khối đã có phép đo trên Paper ở bản trước. Chưa nghiệm thu client của 57, hành trình đủ bảy tầng và tải nhiều người.

> **Cập nhật phát triển 20/12/2026.** Các nhãn kế hoạch và “Chờ mở M4” phía dưới ghi mốc 16/12. Đạt đã mở M4 cho Paper sandbox. Xem [bản đồ bảy thế giới](review/m4/MAP_HANDOFF.md), [quái từng tầng](review/m4/HUNTING_ATLAS.md), [điều kiện Guardian](review/m4/GUARDIAN_CONTRIBUTION.md), [Nexus](review/m4/NEXUS.md) và [Hội đồng](review/m4/COUNCIL.md). Các chức năng [đội](review/m4/PARTY.md), [bang](review/m4/GUILD.md), [trao đổi](review/m4/TRADE.md), [đấu giá](review/m4/AUCTION.md) và [danh vọng](review/m4/REPUTATION.md) có bằng chứng thử riêng. Chưa nghiệm thu toàn bộ M4–M6, tích hợp plugin ngoài, cân bằng trên client hay tải 100 người. Mỗi phép đo chỉ áp dụng cho bản ghi trong hồ sơ tương ứng.

**Lời hứa với người chơi.** Từ Nexus, người chơi xây dựng một nhân vật bằng lựa chọn tộc, lớp chiến đấu và trang bị. Mỗi tầng của tháp đặt ra một thử thách mới. Các Thánh Tích thu được trên đường đi dẫn đến quyết định chung về số phận Elarion.

**Đọc nhanh.** [Hành trình đầu game](#1-hành-trình-đầu-game) · [Bảy tầng](#2-elarion-và-bảy-tầng) · [Nhân vật](#3-nhân-vật) · [Chiến đấu](#4-chiến-đấu) · [Thợ Rèn](#5-trang-bị-và-thợ-rèn) · [Quyết định còn mở](#9-quyết-định-còn-mở)

V2 tổng hợp bản cập nhật của Đạt ngày 16/12 với [Blueprint lịch sử](MASTER_BLUEPRINT.md), [quyết định M3](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_06_OWNER_DECISION_REGISTER.md), [kiến trúc Vanilla-first](design_workspace/M3_VANILLA_FIRST_RESET/04_VANILLA_FIRST_ARCHITECTURE.md) và nhánh `codex/scale-04b-review` tại `6c110c0` cùng lần đăng nhập lại GQ. Khi có khác biệt, quyết định Owner mới hơn chi phối thiết kế. Cấu hình cho biết giá trị hiện có. Mỗi kết quả QA chỉ áp dụng cho mẫu đã đo.

| Nhãn | Cách hiểu |
|---|---|
| **Đã duyệt** | Owner đã chọn quy tắc hoặc hướng kiến trúc. |
| **Đã triển khai** | Có đường xử lý trong Core. Nếu chỉ có dữ liệu, ghi **Cấu hình**. |
| **Đã kiểm thử** | Có kết quả ngoại tuyến hoặc Paper nêu rõ phạm vi. **Một phần** nếu còn thiếu bằng chứng. |
| **Chờ Owner** | Chưa khóa quy tắc, thông số, hình ảnh hoặc quyền phát hành. |
| **Kế hoạch** | Chưa mở triển khai hoặc chưa xác nhận chức năng chơi được. |

## 1. Hành trình đầu game

| Bước | Người chơi làm gì | Kết quả và mức bằng chứng |
|---|---|---|
| 1 | Vào Nexus, chọn tộc và giới tính | **Đã triển khai.** Người mới có thể dùng menu. Khi chưa xác nhận giới tính, Core giữ giá trị trống. |
| 2 | Xem `/ashen profile`, thử `/ashen class` | **Đã kiểm thử Paper.** Chưa hoàn thành hướng dẫn thì chưa được chọn lớp. |
| 3 | Từ Nexus dùng `/ashen valthera` | **Đã kiểm thử trong sandbox.** Cần bật hướng dẫn và cổng, đã mở Tầng 1, hai thế giới đã nạp, điểm đến an toàn. Đích bị lấp thì từ chối. |
| 4 | Đánh trúng quái bằng kiếm ô 1 và né bằng F | **Đã kiểm thử Paper.** Làm đủ hai bước trong cùng lượt sống, thế giới và phiên. Khi mới đạt 1/2, hệ thống nhắc bước còn thiếu. |
| 5 | Chọn lớp, xem giá tại `/ashen blacksmith cost` hoặc thêm mã trang bị | **Đã kiểm thử Paper.** Tab gợi ý mã trang bị. Giá xem trước không giữ chỗ hay trừ tài nguyên. |
| 6 | Mở `/ashen blacksmith`, chọn công thức, xác nhận rèn. Chọn ô chứa kiếm rồi dùng `/ashen equip` | **Đã kiểm thử trong mẫu Human nam Vanguard.** Cầm kiếm và kích hoạt trang bị RPG là hai thao tác riêng. Tháo bằng `/ashen unequip weapon`. |
| 7 | Làm nhiệm vụ, đánh Boss, lấy Ấn Tầng, mở cõi tiếp theo | **Kế hoạch M4–M5.** Nguồn nguyên liệu lặp lại và điều kiện tiến tầng còn cần nghiệm thu. |

**Mẫu đã chơi.** [GO](review/scale-04b/go.json) ghi nhận 61/61 ca tập trung và 1.272/1.272 ca hồi quy. [GP](review/scale-04b/gp.json) bắt đầu từ số dư 0. Tùy chọn thử `progression.valthera-smith-grant` cho [150 vàng, 4 Ashen Iron Shard và 2 Mossy Stone Core](review/scale-04b/gp-ready.png) sau khi tập luyện. Nhân vật rèn một lần, [trang bị kiếm ở ô 8](review/scale-04b/gp-equipped.png), số dư trở về 0. Cổng, hướng dẫn và thưởng **mặc định tắt**. Mức thưởng chờ Owner, không dùng làm bảng rơi đồ.

GateQA tạo môi trường thử và phát năm sự kiện chọn ô trên menu thật. Client thực hiện lệnh, đánh golem đứng yên, né và chọn ô 8. Chưa xác minh toàn bộ bằng thao tác chuột thủ công. [GQ](review/scale-04b/gq.json) nạp lại bản sao cùng JAR, chỉ có AshenRPG. Sau khi phiên sẵn sàng, một kiếm đúng ID có Weapon Power 18, STR +6 và VIT +3 mỗi hiệu ứng xuất hiện một lần. Không phát sinh cấp lại. Màu tên đổi cách viết `#d4af37` thành `#D4AF37`, cùng giá trị RGB. GQ chưa thử tháo và trang bị lại.

## 2. Elarion và bảy tầng

**Thiết kế gốc · Kế hoạch nội dung.** Bảy vị thần Aetherion, Solarius, Sylphara, Ignar, Noctyra, Thalor và Elysara khai sinh Elarion. Aetherion muốn hủy diệt thế giới để tái tạo nó. Sáu vị thần còn lại phong ấn Aetherion trong The Eternal Tower. Khi phong ấn suy yếu, The Chosen mang Divine Mark đi tìm bảy Thánh Tích.

| Tầng | Cõi | Tộc gắn với cõi | Cấp | Boss gác tầng | Thánh Tích |
|---|---|---|---|---|---|
| 1 | Valthera | Human | 1–8 | The Fallen Guardian | Solar Heart |
| 2 | Sylvaris | High Elf | 9–16 | Ancient Forest Warden | Verdant Seed |
| 3 | Khaz Drumm | Dwarf | 17–23 | The Iron Colossus | Tidal Crown |
| 4 | Drak’Thar | Drakari | 24–30 | Crimson Dragon Lord | Ember Core |
| 5 | Fenrir | Beastfolk | 31–37 | Ancient Beast King | Soul Prism |
| 6 | Noctharis | Umbrakin | 38–45 | The Veiled Prophet | Moon Fragment |
| 7 | Aurelion | Seraphim | 46–50+ | Celestial Sentinel | Celestial Sigil |

**The Nexus** là trung tâm an toàn, dự kiến có giao dịch và hoạt động cộng đồng. Để mở vĩnh viễn tầng kế tiếp, từng nhân vật phải đủ cấp, hoàn tất chính tuyến, đánh bại Boss và có Floor Seal hợp lệ. Ấn Tầng kiểm soát quyền đi tiếp. Thánh Tích phục vụ Divine Mark và cốt truyện. **The Eternal Nexus** là điểm cuối sau Tầng 7 với trận Aetherion ba giai đoạn và bốn kết cục cấp server. Chưa chốt điều kiện phân nhánh trong V2.

## 3. Nhân vật

**Đã duyệt và triển khai ở Core.** UUID gameplay giữ nguyên. SQLite quản lý tộc, giới tính và lớp. Đời nhân vật phân biệt các lần tạo lại cùng UUID. Dữ liệu ngoại hình chỉ đọc trạng thái đã xác nhận. Không tự nhập giới tính từ PDC cũ hay kế thừa tài sản đời trước. Có 7 tộc × 4 lớp = 28 tổ hợp theo thiết kế. Hai ngoại hình mỗi tộc tạo 14 mẫu, không nhân số lớp chiến đấu.

| Tộc | Nội tại theo thiết kế | Kỹ năng ô 6 |
|---|---|---|
| Human | DEF, CRIT, RES +3% | Human Resolve |
| High Elf | MP tối đa +5%, HP tối đa −2% | Elven Focus |
| Dwarf | DEF +5%, tốc chạy giảm nhẹ | Mountain Stance |
| Drakari | Sát thương lửa +4%, kháng băng −3% | Dragon Roar |
| Beastfolk | Tốc chạy +4%, DEF −2% | Predator Instinct |
| Umbrakin | Né tốn 22,5 STA, nhận hồi máu chủ động −3% | Veil of Shadow |
| Seraphim | RES +4%, hệ số sát thương chí mạng 1,47 so với 1,50 | Celestial Blessing |

**Cấu hình và mã.** [races.yml](src/main/resources/config/races.yml) có cả ghi chú hiệu ứng. [RaceModifierResolver](src/main/java/com/ashenrealms/rpg/skills/RaceModifierResolver.java) thể hiện các hệ số chiến đấu. Seraphim giảm 0,03 điểm hệ số. Không suy thành giảm tương đối 3% trên mọi sát thương. Chưa chứng nhận từng hiệu ứng cho đủ 28 tổ hợp.

| Lớp | Vai trò và ưu tiên | Ba dòng vũ khí |
|---|---|---|
| Vanguard | Chống chịu, phản đòn, cận chiến · STR, VIT, DEF | Greatsword, Longsword, Warhammer |
| Arcanist | Sát thương phép, khống chế diện rộng · INT, WIS | Staff, Grimoire, Wand |
| Ranger | Bắn xa, bẫy, cơ động · DEX, AGI, CRIT | Longbow, Crossbow, Twin Daggers |
| Warden | Hồi phục, khiên, thanh tẩy · WIS, VIT, RES | Tower Mace, Halberd, Runic Blade |

**Đã duyệt M3-Q06 · Cấu hình.** [classes.yml](src/main/resources/config/classes.yml) và [items.yml](src/main/resources/config/items.yml) tách hiệu ứng lớp và điều kiện dùng trang bị.

## 4. Chiến đấu

**Đã triển khai · [stats.yml](src/main/resources/config/stats.yml).** STR, INT, VIT, AGI, DEX, WIS, DEF và RES có nền 10, CRIT có nền 5. Tăng trưởng thường 2 mỗi cấp, riêng CRIT 0,10. STR, INT và DEX phục vụ sát thương theo đòn. AGI chi phối cơ động, VIT sinh lực, WIS năng lượng, DEF phòng thủ vật lý, RES kháng phép, CRIT chí mạng.

| Tài nguyên | Nền | Đóng góp từ chỉ số | Vai trò |
|---|---:|---|---|
| HP | 150 | VIT × 10 | Sinh lực |
| MP | 50 | WIS × 4 | Năng lượng phép |
| STA | 100 | AGI × 1 | Thể lực |
| Poise | 50 | DEF × 1,5 | Chống gián đoạn |

Đây là giá trị nền trước các bổ trợ. `CLAMP_CURRENT` giữ lượng hiện tại khi trần tăng, chỉ hạ lượng vượt trần đã xác nhận. Trong lúc chờ xác minh quyền giữ trang bị, Core phải khóa hành động phụ thuộc và tránh ghi HP theo trần tạm.

**[HR · Sổ kỹ năng theo cấp](review/scale-04b/hr.json).** Chi phí tại cấp hiện tại lấy từ SkillCostCalculator. Nhịp đánh ô 1 theo AGI khi có chỉ số đã xác nhận. Kiểm ngoại tuyến 588 lượt độc lập trên 28 tổ hợp, mỗi tổ hợp đủ bảy ô ở cấp 1, 17 và 46, không trang bị và không có mục tiêu. Chưa chứng nhận trúng đích hoặc hiển thị thực tế trong client.

**[HE · Xem trước thanh kỹ năng](review/scale-04b/he.json).** Menu chọn lớp hiển thị thao tác chuột mặc định, kỹ năng lớp ở ô 2–5, kỹ năng của tộc đã chọn ở ô 6 và tuyệt kỹ ở ô 7. Đối chiếu ngoại tuyến đủ 28 tổ hợp. Chưa kiểm hiệu ứng chiến đấu hoặc khả năng đọc tooltip của từng tổ hợp bằng phép thử này.

**[HF · Kiểm tra trên Paper](review/scale-04b/hf.json).** Đã dựng và đối chiếu nội dung 28 tổ hợp với hai trạng thái giá rèn. Một client thử Seraphim Ranger có đủ bảy ô đúng chủ và kỹ năng. [Ô 6](review/scale-04b/hf-seraphim.png) hiện Celestial Blessing. Ở bản HF, các ô 2–7 còn dùng chung hình tinh thể. Chưa kiểm trực quan tooltip của 28 tổ hợp.

**HM · [Kết quả client](SCALE_04B_PROGRESS.md).** Đã quan sát ba màn hình trên một Seraphim Ranger, chuyển sáu thẻ Lò Rèn và dùng Phước lành thiên giới. Chưa xác minh khi nhấp đã bị hủy. Các ảnh thuộc bản HL.

**HL · Sổ kỹ năng.** Mỗi ô có mô tả tác dụng. Ô 1 hiển thị nhịp đánh gốc, thay đổi theo AGI. Ô 2–7 ghi thời gian hồi cơ bản khi có. Xem [sổ ngoại tuyến](review/scale-04b/skills.html). Phạm vi nghiệm thu hình ảnh còn giới hạn trong mẫu HM.

**HI · Giao diện Vanilla.** Dùng `/ashen skills` để xem bảy ô theo lớp và tộc. Sổ hiển thị chi phí và thời gian cơ bản từ cấu hình. Thanh nhanh phản ánh hồi chiêu trong trận. Tám hình hạt màu phân biệt tín hiệu bắt đầu của 31 kỹ năng theo hình và màu. Chỉ người thi triển nhìn thấy. Tín hiệu này không chứng minh đánh trúng, hồi máu hay nhận buff.

**Hồ sơ.** `/ashen profile gui` lấy ảnh chụp trạng thái tại lúc mở. Rê chuột để xem số hiện tại, trần tài nguyên, chỉ số gốc và hiệu lực. Khi đang kiểm quyền sở hữu, chờ đối soát xong rồi mở lại. `/ashen profile` vẫn trả kết quả qua chat.

**[HG–HH · Biểu tượng Vanilla](review/scale-04b/hg.json).** Ô 2–7 có sáu hình khác nhau trong mỗi bộ kỹ năng. Tên hiển thị kèm số ô. Dùng 27 model có sẵn trên Java 1.21.4 cho 20 kỹ năng lớp và 7 kỹ năng tộc. Vật phẩm nền vẫn là AMETHYST_SHARD, giữ nguyên cơ chế xác thực và hồi chiêu. [Ảnh trong Minecraft](review/scale-04b/hh-ready.png) xác nhận bộ Seraphim Ranger. Các hình này là lựa chọn thử nghiệm, chưa duyệt mỹ thuật cuối.

**[31 định nghĩa](src/main/resources/config/skills.yml)** gồm 4 đòn thường, 20 kỹ năng lớp và 7 kỹ năng tộc. Ô 1 dùng chuột trái. Ô 2–7 dùng chuột phải, ô 6 luôn theo tộc. Ô 8–9 dành cho vật phẩm người chơi.

| Lớp | Ô 2 | Ô 3 | Ô 4 | Ô 5 | Ô 7 |
|---|---|---|---|---|---|
| Vanguard | Shield Bash | Heavy Strike | Iron Wall | Counter Stance | Unbreakable |
| Arcanist | Arcane Bolt | Flame Burst | Frost Nova | Arcane Shield | Meteor Fall |
| Ranger | Precise Shot | Rapid Volley | Hunter Trap | Shadow Step | Rain of Arrows |
| Warden | Healing Light | Sacred Shield | Purifying Wave | Guardian Bond | Divine Sanctuary |

**Né chủ động, đã triển khai.** Trong thế giới chiến đấu hợp lệ với thanh chiến đấu, nhấn F hoặc hai lần Shift trong 300 ms. [CombatLife](src/main/java/com/ashenrealms/rpg/combat/CombatLife.java) dùng 25 STA, riêng Umbrakin 22,5. Hồi chiêu tính bằng giây theo `max(1.10, 1.20 × (1 − 0.18 × AGI / (AGI + 180)))`. Miễn sát thương 0,4 giây. Loại bỏ né ngẫu nhiên của Umbrakin. Kỹ năng di chuyển riêng có thông số riêng.

**Tử trận.** [XpProgression](src/main/java/com/ashenrealms/rpg/character/XpProgression.java) lấy phần nguyên của 10% XP trong cấp nếu không được miễn, không tụt cấp. Core quản lý hao mòn RPG. Cần đối chiếu từng instance, chủ, đời, revision và biên nhận trước khi phục hồi bonus. Sanctuary thuộc kế hoạch thế giới. Chưa chứng nhận mọi tình huống crash, mất kết nối hoặc lưu vật rơi.

## 5. Trang bị và Thợ Rèn

**Giáp mới · [IF ngoại tuyến](review/scale-04b/if.json).** Mặc vào đúng ô rồi gõ `/ashen equip helmet` cho mũ. Thay helmet bằng chestplate, leggings hoặc boots cho ba ô còn lại. Lệnh xác nhận đúng món đang mặc. Vũ khí vẫn dùng `/ashen equip`. [IE](review/scale-04b/ie.json) xác nhận giao mũ trên Paper trước thay đổi này. Bonus giáp qua lệnh mới chưa được kiểm chứng trên client.

**Đã duyệt M3-Q02 đến Q07.** Chỉ chế tạo trực tiếp **T1** bằng hai nguyên liệu khác nhau và Gold. Nâng tuần tự T1 → T2 → T3 → T4 → T5 → T6 → T7 bằng đá, vàng, xác suất và Pity. Không còn gameplay +0…+10. Giữ trường cũ để tương thích. Weapon Power thay sát thương nền vũ khí cũ, không cộng hai nguồn. Các trị số [nâng cấp](src/main/resources/config/enhancement.yml) và [công thức](src/main/resources/config/recipes.yml) còn chờ duyệt.

- **Bảy vị trí** theo [EquipmentSlot](src/main/java/com/ashenrealms/rpg/items/EquipmentSlot.java) gồm vũ khí, mũ, giáp thân, quần, giày, nhẫn và dây chuyền. Có loại dùng chung, giới hạn theo lớp và Hybrid. Set Bonus theo 2/4/6 món phù hợp.
- **Độ hiếm** độc lập với Tier. [Rarity](src/main/java/com/ashenrealms/rpg/items/Rarity.java) dùng Common 1,00×, Uncommon 1,08×, Rare 1,18×, Epic 1,32×, Legendary 1,50× và Mythic 1,75×. Đây là hệ số trong mã, chưa chốt cân bằng P05.
- **Quyền sở hữu.** Vật phẩm RPG gắn với đời nhân vật. Khi nhặt lại, cần khớp stack vật lý với hồ sơ instance và lịch sử thay đổi trước khi bật hiệu lực. Thiếu stack đã giao không dẫn đến tự cấp lại. Giao dịch chưa rõ kết quả phải đối soát. Không hứa giao đúng một lần xuyên SQLite và inventory Paper.

| Tab [BlacksmithGui](src/main/java/com/ashenrealms/rpg/gui/BlacksmithGui.java) | Hành vi | Bằng chứng |
|---|---|---|
| CRAFT_T1 | A + B + vàng, tạo instance T1 | Đã kiểm thử GP với Greatsword |
| TIER_UPGRADE | Nâng một bậc, theo dõi Pity | Đã kiểm thử mẫu T2 → T3. Nhánh thất bại có commit mới đạt ngoại tuyến ở RT-11 |
| REPAIR | Phục hồi độ bền theo chi phí | Đã triển khai, P07 chờ duyệt |
| RUNE_INFUSION | Mở, khảm hoặc sửa ô hỏng | Đã triển khai, P05/P07 chờ duyệt |
| STONE_FUSION | Ghép đá 5:1 | Đã duyệt nguyên tắc, điều kiện mở chờ duyệt |
| STAT_PREVIEW | Dự tính thay đổi chỉ số, không tiêu hao hoặc đổi trang bị | [Đã kiểm Paper với Greatsword T1 → T2](review/scale-04b/gu-preview.png). Giáp ngực đã kiểm ngoại tuyến, các loại khác chưa đủ bằng chứng |

**HI · Lò Rèn.** Sáu thẻ tiếng Việt giữ nguyên vị trí và thao tác xác nhận. Thẻ đang xem có dấu hình thoi và ánh sáng. Ô vàng hiển thị số dư khi dựng trang. Core vẫn kiểm lại giao dịch. Mẫu Vanilla dùng kính nâu, vàng và trắng, chưa có nền giấy cổ hoặc chân dung tùy biến.

**GW–GX · Phản hồi giao dịch.** Khi nâng cấp hoặc khảm trượt, phí vẫn có thể bị trừ. Thợ Rèn phân biệt trường hợp này với từ chối trước khi quay và hiển thị nguy cơ hỏng ô Rune theo cấu hình. [Kiểm thử ngoại tuyến](review/scale-04b/gw.json) đã bao gồm trượt có tính phí. [Paper](review/scale-04b/gx.json) đã xác minh từ chối thiếu đá sau khi chọn món, người chơi đóng menu vẫn nhận kết quả trong cùng phiên. P05–P07 chưa đổi.

### Khả năng rèn vũ khí đầu tiên theo lớp

**Kết quả M4 trên Valthera V4, 21/12/2026.** [28 hành trình thử](review/m4/TOWER_JOURNEY.md#vũ-khí-đầu-tiên-tại-valthera) đi từ số dư 0 đến rèn T1 và nâng T2 bằng thưởng nhiệm vụ và săn quái. Cả bốn lớp đều có nguồn bù vàng khi đi chính tuyến. Sáu hồ sơ phải săn thêm sau khi nâng hụt. Đây là kết quả dịch vụ Core và SQLite với lượt hạ mô phỏng. Chưa chứng minh đủ bốn lớp có thể rèn ngay sau tập luyện hoặc đã thao tác được trên client. Giữ nguyên P07 về rèn ngay và giá hiện hành.

#### Hồ sơ M3 trước khi mở săn và thưởng chính tuyến

**[GZ ngoại tuyến](review/scale-04b/gz.json) · Chờ Owner P07.** Với số dư đầu 0 và thưởng thử GO, chỉ 4/12 công thức vũ khí dùng cả hai nguyên liệu thuộc Valthera. Tám công thức khác cần ít nhất một nguyên liệu được cấu hình ở tầng cao hơn. T1 là cấp trang bị, không đảm bảo mọi công thức đều làm được ở Tầng 1.

| Lớp | Vũ khí | Shard / Core cần | Vàng cần | Còn thiếu sau thưởng |
|---|---|---:|---:|---:|
| Vanguard | Greatsword | 4 / 2 | 150 | 0, đã thử GP |
| Arcanist | Staff | 3 / 2 | 160 | 10 vàng |
| Ranger | Longbow | 3 / 2 | 155 | 5 vàng |
| Warden | Tower Mace | 3 / 2 | 165 | 15 vàng |

[HA trên Paper](review/scale-04b/ha.json) xác nhận gợi ý Greatsword trên Vanguard và cảnh báo khác lớp khi tra Staff. Lệnh xem giá không trừ phí. Không thay đổi số vàng được cấp hoặc nguồn nguyên liệu.

[HB trên Paper](review/scale-04b/hb.json) xác nhận số thiếu trong bảng cho Ranger, Arcanist và Warden sau khi mỗi nhân vật nhận thưởng tập luyện một lần. Đã kiểm tra gợi ý và số dư sau thoát. Chưa rèn ba món này.

[JG ngoại tuyến](review/scale-04b/jg/result.json) đã kiểm 28 tổ hợp tộc và lớp qua rèn, gửi lại mã giao dịch, mở lại SQLite V4, trang bị và tháo. 21 tổ hợp thiếu vàng giữ nguyên số dư và nguyên liệu sau khi bị từ chối. Sau khi bù bằng fixture, cả 28 tổ hợp đạt khi đủ chi phí. Callback và quyền giữ vật phẩm được mô phỏng. Vẫn cần kiểm hành trình thật trên Paper và nguồn vàng trong game.

[HC ngoại tuyến](review/scale-04b/hc.json) bổ sung tên vũ khí và phần vàng còn thiếu vào mô tả từng lớp trước khi chọn. Số dư lấy từ hồ sơ lúc mở menu. [HD trên Paper](review/scale-04b/hd.json) xác nhận nội dung bốn ô theo quyền khi mở menu. Chưa xác minh trực quan độ dài tooltip trên client. Trong Core hiện tại, chưa tìm thấy hoạt động người chơi nào bù phần thiếu sau thưởng tập luyện.

Nếu mục tiêu là cả bốn lớp đều có thể rèn ngay, cần quyết định cách bù phần thiếu. Nếu muốn người chơi phải kiếm thêm, cần chứng minh có nguồn vàng tiếp cận được trước khi chặn tiến trình. Khoản thưởng hiện đến **trước** lúc chọn lớp, nên không thể dựa vào lớp tương lai để tính số dư ở bước đó.

**Rune · Chờ Owner.** Ô khảm có thể bị khóa, trống, đã khảm hoặc hỏng. Bảng giữ cả đề xuất ngày 16/12 và [runes.yml hiện tại](src/main/resources/config/runes.yml). Chưa thay đổi chỉ số.

| Rune | Bản cập nhật gameplay | Cấu hình hiện tại |
|---|---|---|
| Ruby | STR | STR +4 |
| Sapphire | INT | INT +4 |
| Emerald | HP | VIT +4, ảnh hưởng HP gián tiếp |
| Topaz | AGI / DEX | AGI +4, DEX +2 |
| Amethyst | CRIT | WIS +4, RES +2 |
| Diamond | DEF / RES | DEF +4, CRIT +1,5 |

## 6. Boss, kinh tế và chống farm

**Luật [Summit141](review/m4/OPEN141.md).** Bốn sân mini-boss mỗi tầng mở, không thu mảnh. Mảnh, phần chìa và hòm vẫn giao dịch được. Luật ghép bắt buộc ở Summit138–140 chỉ còn giá trị lịch sử.

**Solo và tổ đội.** Mỗi thành viên phải hoàn thành bước nhiệm vụ thứ tư và đủ điều kiện tầng để đăng ký Guardian thường. Tổ đội tối đa năm người. Xem ví bằng `/ashen hunt keys`. Tra hàng ở Nexus qua `/ah find t1` đến `/ah find t7`.

**Chiến lợi phẩm.** Mảnh và hòm đi theo người kết liễu, XP đội tính riêng. Tỉ lệ mảnh triệu hồi và hòm trước giảm là 25% và 3% với quái thường, 55% và 10% với tinh anh. Mỗi lượt mở hòm cho 1–2 mảnh cùng loại và 1 nguyên liệu của tầng. Hai mã nguyên liệu 01 và 02 đều thuộc Valthera. Mảnh chìa có tỉ lệ riêng. Cần đo thêm thời gian chờ và kinh tế khi có nhiều người cùng săn.

| Chênh lệch cấp người chơi trừ cấp quái | Hệ số dự kiến |
|---|---:|
| > 10 | 5% |
| 6 đến 10 | 25% |
| 1 đến 5 | 70% |
| 0 | 100% |
| −10 đến −5 | 110% |

Bản phát triển dùng quy tắc khớp đầu tiên trong `config/valthera.yml` và mặc định 100% nếu không khớp. Mảnh triệu hồi và hòm chỉ nhận phần giảm của hệ số, tối đa bằng tỉ lệ cơ sở. **P08** giữ mở cho quyết định cân bằng cuối.

## 7. Xã hội và giao diện

**M5–M6 trong sandbox.** Đã có [nhiệm vụ di sản](review/m5/HOMELANDS.md), nhóm, bang hội, `/trade` và `/ah` ở bản phát triển. Tình trạng nghiệm thu từng phần nằm ở mục 8. Chưa mở dịch vụ công khai.

| Phe phái | Động cơ |
|---|---|
| The Dawn Covenant | Bảo vệ phong ấn và trật tự |
| The Arcane Conclave | Nghiên cứu năng lượng Aetherion |
| The Dragon Throne | Khôi phục quyền lực Long tộc |
| The Veiled Order | Tìm sự thật bị thần linh che giấu |
| The Verdant Circle | Giữ cân bằng tự nhiên |
| The Ashen Choir | Giải phóng Aetherion |

**Đã duyệt Vanilla-first.** Client không bắt buộc modpack hay launcher riêng. Resource Pack tùy chọn. Khi từ chối hoặc tải lỗi, người chơi vẫn cần đọc được thông tin và dùng vật phẩm, GUI, kỹ năng. Core quyết định mọi thay đổi nhân vật. Animation chỉ thể hiện kết quả đã xác nhận, cần xử lý ưu tiên và kết thúc khi đổi trạng thái, chết, đổi thế giới hoặc thoát. Chưa chốt máy trạng thái animation chi tiết.

| Hạng mục | Hiện trạng và ranh giới |
|---|---|
| Ngoại hình | [14 nguồn V5](asset_workspace/characters_14_v5/Manifest.json) đã duyệt theo hồ sơ mới hơn. [28 texture R4](src/main/resources/r4) cho hai dáng tay. Duyệt nguồn không xác nhận gán skin động cho 100 người. |
| HUD và hồ sơ | [GL](review/scale-04b/gl.json) kiểm khả năng đọc ở 960×600 ngoài giao chiến. Mục tiêu vẫn là hồ sơ giấy cổ, portrait trái, thông tin trên, hướng dẫn, bốn thanh và hai bảng chỉ số. Chưa đồng nhất chat với GUI master. |
| Mỹ thuật | ASHEN_ART_MASTER_001 ưu tiên hơn khung tím cũ. Mực nâu `#49352D`, vàng cổ `#D4AF37`. Bronze `#B08D57` chỉ minh họa. Giữ bảng màu trang bị riêng. 31 icon, model theo Tier, tooltip đầy đủ và GUI thiết bị cần duyệt độc lập. |
| Thử nghiệm cũ | [Hồ sơ R5 và R4](PROJECT_REVIEW.md) ghi nhận BetterModel Player Disguise thuộc kiến trúc cũ, P0-01 PARTIAL, S5 HOLD. Chưa tích hợp Split01. Chỉ dẫn Human Male pilot và cấm sản xuất thêm 13 mẫu trong bản gửi thuộc mốc trước V5. Chưa mở lại camera hay sản xuất asset. |

## 8. Tiến độ và điều kiện nghiệm thu

| Mốc | Trạng thái | Phạm vi còn lại |
|---|---|---|
| M1 · Foundation | Đã triển khai, đã kiểm thử mẫu | Tài khoản online, chuyển dữ liệu thật và tải production chưa duyệt |
| M2.1 · Stat, Resource | Đã triển khai, đã kiểm thử mẫu | Chưa bao phủ mọi tổ hợp tộc, lớp, trang bị |
| M2.2 · Combat, Skill | [Owner chấp nhận đóng với ngoại lệ](review/m2-close/README.md) | ADM-03 PARTIAL, callback cũ không quan sát được tự nhiên |
| M3 · Items, Blacksmith | Đang nghiệm thu | SCALE-04A được chấp nhận tại sandbox với ngoại lệ. RT-11 PAPER NOT_RUN cho thất bại có commit, INT-02 PARTIAL, INT-05/08/09/10 PAPER NOT_RUN tại mốc 04A. Không quy đổi sang chứng nhận toàn bộ 04B |
| M3 UX | Một phần | R4 có mẫu hai client localhost. Cần chứng minh identity, fallback nhiều viewer và tải. Giữ tùy chọn tắt hiển thị |
| M4 · Boss, Loot | [Bản thử Paper](review/m4/README.md) | Nghiệm thu chiến đấu, nhịp săn và loot theo đội thật |
| M5 · Eternal Tower | [Chín world đã qua thử nạp và khởi động lại](review/m5/nexus04/COLD_START.md) | Chưa nghiệm thu hành trình thật qua cổng, nhiệm vụ, Sanctuary và các kết cục |
| M6 · Social, Economy | [Party](review/m4/PARTY.md), [Guild](review/m4/GUILD.md), [trao đổi](review/m4/TRADE.md), [đấu giá](review/m4/AUCTION.md), [phe phái](review/m4/COUNCIL.md) có bản phát triển | Kiểm người chơi thật, tải và đối soát vận hành |

Năm nhóm quản lý đề xuất gồm Core RPG, trang bị và kinh tế, mỹ thuật và trải nghiệm, PvE và thế giới, xã hội và endgame. Chúng không đổi thứ tự milestone. [Báo cáo tiến độ](SCALE_04B_PROGRESS.md) ghi phạm vi từng lượt. Không dùng tỷ lệ test hoặc số model làm phần trăm hoàn thành dự án.

## 9. Quyết định còn mở

| Quyết định | Cần chốt | Trước khi chốt |
|---|---|---|
| P05 | Hệ số Tier, ngưỡng cân bằng, Rune và Set Bonus. Đặc biệt ba dòng khác biệt trong bảng Rune | Giữ cấu hình hiện có |
| P06 | Sáu bước nâng Tier, loại đá, số lượng, vàng, xác suất, hậu quả thất bại và Pity | Không dùng tỷ lệ sandbox làm cam kết |
| P07 | Công thức A+B, giới hạn độ hiếm, Repair, socket và Fusion. Xem xét riêng khoản thưởng tập luyện GO | Giữ thưởng mặc định tắt |
| P08 | Nguồn nguyên liệu, đá, loot, đóng góp và chống farm | Chờ mở M4 |
| Phát hành | Phạm vi xác thực, kiểm tải phân tán và tập trung, phục hồi sự cố và vận hành | RELEASE HOLD. Không triển khai production, không migration dữ liệu thật |

**Ưu tiên tiếp theo trong M3.** Kiểm tra trực tiếp hành trình rèn của ba lớp còn lại sau khi chốt nguồn vàng Tầng 1. Xác minh thao tác GUI thực và các ca combat còn thiếu. Giữ riêng [các blocker lịch sử](design_workspace/M3_MIXED_ITEMS_AND_BLACKSMITH/M3_ACTIVE_BLOCKERS.md) và bằng chứng hiện hành. Bản tổng hợp này không cấp quyền mở milestone mới.
