# Tập tính và khu phân bố · Bảy tầng

## Kiếm lại hai đá T1 ở Valthera

Sau khi nâng hụt, kiểm tra `/ashen hunt wallet`. Nếu thiếu đá, mở bảng săn và chọn **Tìm đá nâng cấp T1** (mảnh thạch anh tím). Ưu tiên bãi vừa cấp, đánh quái thường trên đường và thêm tinh anh nếu đủ sức. Mở lại bảng khi lên cấp. Đừng chờ riêng tinh anh tại điểm sinh. Chúng chỉ chiếm 2–6% lượt chọn loài ở sáu bãi.

| Cấp đầu | Bãi gợi ý từ Dawnwatch | Ở Rừng thông | Theo gợi ý, đánh cả hai loại | Theo gợi ý, chỉ đánh thường | Chỉ tinh anh, số hạ / số gặp |
|---|---|---:|---:|---:|---:|
| 2 | Phế tích vịnh | 40 | 31 | 39 | 4 / 128 |
| 4 | Bến cảng | 49 | 26 | 32 | 5 / 115 |
| 6 | Bến cảng | 49 | 33 | 40 | 6 / 144 |
| 8 | Đèo cổ ngữ | 79 | 28 | 40 | 5 / 72 |

Số trong bảng là trung vị để có hai đá từ số dư 0. Số gặp gồm cả loài bỏ qua. Với cách đánh hỗn hợp theo gợi ý, phân vị 90 ở bốn cấp lần lượt là 69, 65, 78 và 67 lượt hạ. Vẫn có 2,04–3,61% mẫu cần hơn 100 lượt. Chưa đủ cơ sở đổi tỷ lệ rơi.

[Kết quả đủ sáu bãi](stone-routes71.json) · [Mô phỏng](../../tools/m4/StoneRoutes.java) · [Chạy lại](../../tools/m4/check_stone_routes.py) bằng `python -B tools/m4/check_stone_routes.py` với cache QA71. Mỗi cấp đầu thử sáu bãi cố định và ba chiến thuật theo gợi ý, mỗi tổ hợp 10.000 lần. Dùng layout V4, bắt đầu từ 0 XP trong cấp, cập nhật cấp theo XP solo và tính lại gợi ý từ Dawnwatch khi lên cấp. Dùng bộ chọn loài, cấp quái, giảm thưởng và rơi đồ của JAR QA71. Không tính sự kiện, tổ đội, di chuyển, khả năng thắng, giới hạn quái sống hoặc thời gian chờ sinh. Đây là mô phỏng số lượt sau khi có quái, không phải tốc độ kiếm đá thực tế.

## Bản đồ phân bố

Dữ liệu từ bản khóa 8e9c072. Kết quả trên Paper cô lập và giới hạn từng phép đo nằm trong [Valthera](VALTHERA.md), [Sylvaris](SYLVARIS.md), [Khazrund](KHAZRUND.md), [Drak’Gor](DRAKGOR.md) và [ba tầng cuối](SUMMIT.md). Xem [bản đồ xây dựng](MAP_BUILDER.html) để tra tọa độ và kích thước sàn.

★ là loài thuộc mục tiêu nhiệm vụ chính. Thuộc tính trong ngoặc lấy từ hồ sơ gốc. Bảng đầu ghi nguồn loài theo hồ sơ gốc. Khi xây map dùng bảng khu săn và bãi riêng phía dưới mỗi tầng. Mỗi tầng có sáu bãi săn hỗn hợp. Bốn lãnh địa mini boss dành riêng theo bộ chiêu. Guardian xuất hiện qua thử thách riêng.

## 1 · Valoria (Valthera) · cấp 1–8

Nguyên liệu và đá theo tầng · mat_floor_01 · mat_floor_02 · stone_t1

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Pine Coast & Bay Ruins (Lv. 1-3) | ★ Ash Boar (PHYSICAL)<br>★ Ash Cultist (PHYSICAL)<br>★ Ashen Wolf (PHYSICAL)<br>★ Fallen Militia (PHYSICAL)<br>Hollow Archer (PHYSICAL)<br>Moss Crawler (PHYSICAL) |
| Haunted Graveyard & Harbor Outpost (Lv. 3-6) | Pebble Golem (PHYSICAL)<br>Rotting Hound (PHYSICAL)<br>Rusted Rat (PHYSICAL)<br>Scavenger Crow (PHYSICAL)<br>Starving Brigand (PHYSICAL)<br>Timber Bear (PHYSICAL) |
| Deep Taiga & Mini Boss Highlands (Lv. 5-8) | ★ Briar Stalker (PHYSICAL)<br>★ Hollow Sharpshooter (PHYSICAL)<br>★ Mercenary Halberdier (PHYSICAL)<br>Moss Sentinel (PHYSICAL)<br>Oathbreaker Knight (PHYSICAL)<br>Runic Warden Corrupt (PHYSICAL) |
| Hang mini boss · XYZ | ★ Armored Warbear (PHYSICAL) · -280, 72, -320<br>★ Crimson Executioner (PHYSICAL) · 340, 72, -280<br>★ Gilded Warhound (PHYSICAL) · -340, 70, 260<br>★ Wardstone Colossus (PHYSICAL) · 260, 72, 320 |
| Đấu trường · XYZ | ★ Fallen Guardian (PHYSICAL) · 480, 74, 480 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Rừng thông | Ash Boar, Ashen Wolf, Hollow Archer, Moss Crawler | Briar Stalker | 2% |
| Phế tích vịnh | Ash Cultist, Fallen Militia, Hollow Archer, Moss Crawler | Hollow Sharpshooter | 3% |
| Mộ cổ | Pebble Golem, Rotting Hound, Rusted Rat, Scavenger Crow | Moss Sentinel | 4% |
| Bến cảng | Rusted Rat, Scavenger Crow, Starving Brigand, Timber Bear | Oathbreaker Knight | 4% |
| Rừng tuyết | Ash Boar, Ash Cultist, Pebble Golem, Rotting Hound | Mercenary Halberdier | 5% |
| Đèo cổ ngữ | Ashen Wolf, Fallen Militia, Starving Brigand, Timber Bear | Runic Warden Corrupt | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Armored Warbear | 60 | Trục lao dài, hai lối né ngang |
| Crimson Executioner | 48 | Lối lùi sau cú kéo, vòng ngoài rộng |
| Gilded Warhound | 60 | Trục lao dài, hai lối né ngang |
| Wardstone Colossus | 52 | Các vòng đồng tâm để né chấn động |

## 2 · Sylvaris · cấp 9–16

Nguyên liệu và đá theo tầng · mat_floor_03 · mat_floor_04 · stone_t2

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Firefly Glade (East) | ★ Amber Beetle (NATURE)<br>★ Bloom Weaver (NATURE)<br>★ Blossom Mantis (NATURE)<br>★ Canopy Owl (NATURE)<br>Grove Moth (NATURE)<br>Lantern Wisp (NATURE) |
| Spore Marsh (West) | Moss Tortoise (NATURE)<br>Silk Weaver (NATURE)<br>Snaptrap Flora (NATURE)<br>Spore Crawler (NATURE)<br>Vine Serpent (NATURE)<br>Wild Stag (NATURE) |
| Corrupted Sanctum Grove (North) | ★ Antler Alpha (NATURE)<br>★ Canopy Wyvern (NATURE)<br>★ Elder Treant (NATURE)<br>Grove Sentinel (NATURE)<br>Mycelium Brute (NATURE)<br>Spirit Fox (NATURE) |
| Hang mini boss · XYZ | ★ Ancient Shellback (NATURE) · -420, 70, -620<br>★ Archdruid Queen (NATURE) · 380, 70, -650<br>★ Heartwood Hydra (NATURE) · -640, 70, 120<br>★ Verdant Stag Lord (NATURE) · 640, 70, 140 |
| Đấu trường · XYZ | ★ Ancient Forest Warden (NATURE) · 0, 72, 850 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Trảng đom đóm | Amber Beetle, Blossom Mantis, Grove Moth, Lantern Wisp | Antler Alpha | 2% |
| Tán hoa | Bloom Weaver, Canopy Owl, Grove Moth, Lantern Wisp | Canopy Wyvern | 3% |
| Đầm bào tử | Moss Tortoise, Silk Weaver, Snaptrap Flora, Spore Crawler | Grove Sentinel | 4% |
| Lạch rễ | Snaptrap Flora, Spore Crawler, Vine Serpent, Wild Stag | Mycelium Brute | 4% |
| Rừng thiêng | Amber Beetle, Bloom Weaver, Moss Tortoise, Silk Weaver | Elder Treant | 5% |
| Hốc cây mục | Blossom Mantis, Canopy Owl, Vine Serpent, Wild Stag | Spirit Fox | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Ancient Shellback | 60 | Trục lao dài, hai lối né ngang |
| Archdruid Queen | 62 | Vòm trời thoáng, chừa hành lang né đạn |
| Heartwood Hydra | 52 | Các vòng đồng tâm để né chấn động |
| Verdant Stag Lord | 60 | Trục lao dài, hai lối né ngang |

## 3 · Khazrund (Khaz Drumm) · cấp 17–23

Nguyên liệu và đá theo tầng · mat_floor_05 · mat_floor_06 · stone_t3

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Thermal Mines (East) | ★ Basalt Crab (EARTH_FIRE)<br>★ Clockwork Scarab (EARTH_FIRE)<br>★ Crystal Bat (EARTH_FIRE)<br>★ Ember Salamander (EARTH_FIRE)<br>Forge Imp (EARTH_FIRE)<br>Magma Worm (EARTH_FIRE) |
| Clockwork Foundry (West) | Pickaxe Revenant (EARTH_FIRE)<br>Rune Sentry (EARTH_FIRE)<br>Runic Wisp (EARTH_FIRE)<br>Slag Slime (EARTH_FIRE)<br>Steam Hound (EARTH_FIRE)<br>Tunnel Mole (EARTH_FIRE) |
| Deep Runic Galleries (North) | ★ Clockwork Valkyrie (EARTH_FIRE)<br>★ Crystal Drake (EARTH_FIRE)<br>★ Magma Elemental (EARTH_FIRE)<br>Obsidian Gargoyle (EARTH_FIRE)<br>Runesmith Guard (EARTH_FIRE)<br>Steam Juggernaut (EARTH_FIRE) |
| Hang mini boss · XYZ | ★ Clockwork Sovereign (EARTH_FIRE) · -420, 62, -620<br>★ Crystal Wyrm (EARTH_FIRE) · 380, 62, -650<br>★ Forge Scorpion (EARTH_FIRE) · -640, 62, 120<br>★ Furnace Behemoth (EARTH_FIRE) · 640, 62, 140 |
| Đấu trường · XYZ | ★ Iron Colossus (EARTH_FIRE) · 0, 62, 860 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Mỏ nhiệt | Basalt Crab, Crystal Bat, Forge Imp, Magma Worm | Clockwork Valkyrie | 2% |
| Hang pha lê | Clockwork Scarab, Ember Salamander, Forge Imp, Magma Worm | Crystal Drake | 3% |
| Xưởng bánh răng | Pickaxe Revenant, Rune Sentry, Runic Wisp, Slag Slime | Obsidian Gargoyle | 4% |
| Kênh xỉ | Runic Wisp, Slag Slime, Steam Hound, Tunnel Mole | Runesmith Guard | 4% |
| Hầm cổ ngữ | Basalt Crab, Clockwork Scarab, Pickaxe Revenant, Rune Sentry | Magma Elemental | 5% |
| Thành máy | Crystal Bat, Ember Salamander, Steam Hound, Tunnel Mole | Steam Juggernaut | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Clockwork Sovereign | 48 | Lối lùi sau cú kéo, vòng ngoài rộng |
| Crystal Wyrm | 52 | Các vòng đồng tâm để né chấn động |
| Forge Scorpion | 52 | Các vòng đồng tâm để né chấn động |
| Furnace Behemoth | 60 | Trục lao dài, hai lối né ngang |

## 4 · Drak'Gor · cấp 24–30

Nguyên liệu và đá theo tầng · mat_floor_07 · mat_floor_08 · stone_t4

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Scorpion Dunes (East) | ★ Bone Vulture (PRIMAL)<br>★ Desert Raptor (PRIMAL)<br>★ Dune Hyena (PRIMAL)<br>★ Dune Mantis (PRIMAL)<br>Dune Scarab (PRIMAL)<br>Fossil Centipede (PRIMAL) |
| Ancient Bone Canyon (West) | Horned Lizard (PRIMAL)<br>Razor Boar (PRIMAL)<br>Sand Cobra (PRIMAL)<br>Totem Wisp (PRIMAL)<br>Tribal Shaman (PRIMAL)<br>Tribal Spearman (PRIMAL) |
| Tribal Blood Grounds (North) | ★ Mammoth Brute (PRIMAL)<br>★ Sand Basilisk (PRIMAL)<br>★ Sand Golem (PRIMAL)<br>Sand Rhino (PRIMAL)<br>Sun Chieftain (PRIMAL)<br>Tribal Berserker (PRIMAL) |
| Hang mini boss · XYZ | ★ Bone Leviathan (PRIMAL) · -420, 66, -620<br>★ Dread Scorpion (PRIMAL) · 380, 66, -650<br>★ Sabretooth Alpha (PRIMAL) · -640, 66, 120<br>★ Warlord Chieftain (PRIMAL) · 640, 66, 140 |
| Đấu trường · XYZ | ★ Primal Behemoth (PRIMAL) · 0, 66, 860 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Cồn bọ cạp | Bone Vulture, Dune Hyena, Dune Scarab, Fossil Centipede | Mammoth Brute | 2% |
| Đồi hóa thạch | Desert Raptor, Dune Mantis, Dune Scarab, Fossil Centipede | Sand Basilisk | 3% |
| Khe xương | Horned Lizard, Razor Boar, Sand Cobra, Totem Wisp | Sand Rhino | 4% |
| Trại săn | Sand Cobra, Totem Wisp, Tribal Shaman, Tribal Spearman | Sun Chieftain | 4% |
| Đất tế | Bone Vulture, Desert Raptor, Horned Lizard, Razor Boar | Sand Golem | 5% |
| Vách máu | Dune Hyena, Dune Mantis, Tribal Shaman, Tribal Spearman | Tribal Berserker | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Bone Leviathan | 52 | Các vòng đồng tâm để né chấn động |
| Dread Scorpion | 60 | Trục lao dài, hai lối né ngang |
| Sabretooth Alpha | 56 | Bãi bật nhảy và đường né chéo |
| Warlord Chieftain | 48 | Lối lùi sau cú kéo, vòng ngoài rộng |

## 5 · Noctharis · cấp 31–37

Nguyên liệu và đá theo tầng · mat_floor_09 · mat_floor_10 · stone_t5

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Bell-Toll Graveyard (East) | ★ Bell Acolyte (SHADOW)<br>★ Chime Chandelier (SHADOW)<br>★ Coffin Mimic (SHADOW)<br>★ Crawling Hand (SHADOW)<br>Crypt Ghoul (SHADOW)<br>Gargoyle Imp (SHADOW) |
| Shrouded Old Quarter (West) | Grave Bell Crawler (SHADOW)<br>Grimoire Mimic (SHADOW)<br>Hourglass Phantom (SHADOW)<br>Lantern Wraith (SHADOW)<br>Soul Leech (SHADOW)<br>Weeping Banshee (SHADOW) |
| Cursed Grand Cathedral (North) | ★ Blood Mirror (SHADOW)<br>★ Crypt Vampire (SHADOW)<br>★ Hearse Wraith (SHADOW)<br>Iron Executioner (SHADOW)<br>Iron Maiden (SHADOW)<br>Pendulum Wraith (SHADOW) |
| Hang mini boss · XYZ | ★ Belfry Leviathan (SHADOW) · -420, 70, -620<br>★ Cathedral Reaper (SHADOW) · 380, 70, -650<br>★ Dullahan Rider (SHADOW) · -640, 70, 120<br>★ Iron Ophanim (SHADOW) · 640, 70, 140 |
| Đấu trường · XYZ | ★ Veiled Prophet (SHADOW) · 0, 70, 860 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Nghĩa địa chuông | Bell Acolyte, Coffin Mimic, Crypt Ghoul, Gargoyle Imp | Blood Mirror | 2% |
| Mộ thất | Chime Chandelier, Crawling Hand, Crypt Ghoul, Gargoyle Imp | Crypt Vampire | 3% |
| Phố sương | Grave Bell Crawler, Grimoire Mimic, Hourglass Phantom, Lantern Wraith | Iron Executioner | 4% |
| Hẻm linh hồn | Hourglass Phantom, Lantern Wraith, Soul Leech, Weeping Banshee | Iron Maiden | 4% |
| Giáo đường | Bell Acolyte, Chime Chandelier, Grave Bell Crawler, Grimoire Mimic | Hearse Wraith | 5% |
| Tháp tử thần | Coffin Mimic, Crawling Hand, Soul Leech, Weeping Banshee | Pendulum Wraith | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Belfry Leviathan | 52 | Các vòng đồng tâm để né chấn động |
| Cathedral Reaper | 48 | Lối lùi sau cú kéo, vòng ngoài rộng |
| Dullahan Rider | 60 | Trục lao dài, hai lối né ngang |
| Iron Ophanim | 54 | Đường chạy vòng tránh vùng xoáy |

## 6 · Draconis · cấp 38–45

Nguyên liệu và đá theo tầng · mat_floor_11 · mat_floor_12 · stone_t6

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Lava Slopes (East) | ★ Ash Cobra (ELEMENTAL)<br>★ Basalt Tortoise (ELEMENTAL)<br>★ Cinder Imp (ELEMENTAL)<br>★ Crystal Crab (ELEMENTAL)<br>Ember Drakeling (ELEMENTAL)<br>Flame Jelly (ELEMENTAL) |
| Elemental Spire Cliffs (West) | Frost Basilisk (ELEMENTAL)<br>Obsidian Salamander (ELEMENTAL)<br>Prism Moth (ELEMENTAL)<br>Rune Obelisk (ELEMENTAL)<br>Scale Sentinel (ELEMENTAL)<br>Volt Wyrmling (ELEMENTAL) |
| Valley of Four Elements (North) | ★ Elemental Archon (ELEMENTAL)<br>★ Frost Drake (ELEMENTAL)<br>★ Magma Behemoth (ELEMENTAL)<br>Obsidian Warden (ELEMENTAL)<br>Storm Serpent (ELEMENTAL)<br>Volcanic Wyvern (ELEMENTAL) |
| Hang mini boss · XYZ | ★ Glacius Leviathan (ELEMENTAL) · -420, 80, -620<br>★ Ignis Hydra (ELEMENTAL) · 380, 80, -650<br>★ Obsidian Juggernaut (ELEMENTAL) · -640, 80, 120<br>★ Tempest Sovereign (ELEMENTAL) · 640, 80, 140 |
| Đấu trường · XYZ | ★ Crimson Dragon Lord (ELEMENTAL) · 0, 82, 880 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Sườn dung nham | Ash Cobra, Cinder Imp, Ember Drakeling, Flame Jelly | Elemental Archon | 2% |
| Hồ tro | Basalt Tortoise, Crystal Crab, Ember Drakeling, Flame Jelly | Frost Drake | 3% |
| Vách băng | Frost Basilisk, Obsidian Salamander, Prism Moth, Rune Obelisk | Obsidian Warden | 4% |
| Trụ sét | Prism Moth, Rune Obelisk, Scale Sentinel, Volt Wyrmling | Storm Serpent | 4% |
| Thung lũng lửa | Ash Cobra, Basalt Tortoise, Frost Basilisk, Obsidian Salamander | Magma Behemoth | 5% |
| Đỉnh bão | Cinder Imp, Crystal Crab, Scale Sentinel, Volt Wyrmling | Volcanic Wyvern | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Glacius Leviathan | 62 | Vòm trời thoáng, chừa hành lang né đạn |
| Ignis Hydra | 60 | Trục lao dài, hai lối né ngang |
| Obsidian Juggernaut | 60 | Trục lao dài, hai lối né ngang |
| Tempest Sovereign | 60 | Trục lao dài, hai lối né ngang |

## 7 · Aetherion · cấp 46–50

Nguyên liệu và đá theo tầng · mat_floor_13 · mat_floor_14 · stone_t6

| Sinh cảnh | Loài và thuộc tính |
|---|---|
| Starlight Isles (East) | ★ Astral Stag (ASTRAL)<br>★ Astrolabe Wisp (ASTRAL)<br>★ Celestial Owl (ASTRAL)<br>★ Eclipse Ophanim (ASTRAL)<br>Fallen Acolyte (ASTRAL)<br>Ivory Sentinel (ASTRAL) |
| Shattered Observatory (West) | Lunar Moth (ASTRAL)<br>Marble Lion (ASTRAL)<br>Nebula Manta (ASTRAL)<br>Prism Harp (ASTRAL)<br>Solar Phoenix (ASTRAL)<br>Starlight Cherub (ASTRAL) |
| Zodiac Ring (North) | ★ Astral Pegasus (ASTRAL)<br>★ Fallen Seraph (ASTRAL)<br>★ Radiant Paladin (ASTRAL)<br>Star Leviathan (ASTRAL)<br>Valkyrie Justicar (ASTRAL)<br>Zodiac Arbiter (ASTRAL) |
| Hang mini boss · XYZ | ★ Astral Sphinx (ASTRAL) · -420, 108, -620<br>★ Cosmic Orrery (ASTRAL) · 380, 108, -650<br>★ Fallen Archangel (ASTRAL) · -640, 108, 120<br>★ Solaris Phoenix (ASTRAL) · 640, 108, 140 |
| Đấu trường · XYZ | ★ Celestial Sentinel (ASTRAL) · 0, 110, 900 |

| Khu săn | Thường | Tinh anh | Tỷ lệ tinh anh |
|---|---|---|---:|
| Đảo sao | Astral Stag, Celestial Owl, Fallen Acolyte, Ivory Sentinel | Astral Pegasus | 2% |
| Vườn thiên giới | Astrolabe Wisp, Eclipse Ophanim, Fallen Acolyte, Ivory Sentinel | Fallen Seraph | 3% |
| Đài quan sát | Lunar Moth, Marble Lion, Nebula Manta, Prism Harp | Star Leviathan | 4% |
| Thềm trăng | Nebula Manta, Prism Harp, Solar Phoenix, Starlight Cherub | Valkyrie Justicar | 4% |
| Vành hoàng đạo | Astral Stag, Astrolabe Wisp, Lunar Moth, Marble Lion | Radiant Paladin | 5% |
| Cổng nhật thực | Celestial Owl, Eclipse Ophanim, Solar Phoenix, Starlight Cherub | Zodiac Arbiter | 6% |

| Mini boss | Bán kính | Đặc điểm bãi riêng |
|---|---:|---|
| Astral Sphinx | 56 | Bãi bật nhảy và đường né chéo |
| Cosmic Orrery | 52 | Các vòng đồng tâm để né chấn động |
| Fallen Archangel | 48 | Lối lùi sau cú kéo, vòng ngoài rộng |
| Solaris Phoenix | 62 | Vòm trời thoáng, chừa hành lang né đạn |
