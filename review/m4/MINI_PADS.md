# M4 · Nền sinh của 28 mini boss

Dùng tâm X Y Z mặc định của [hunting_atlas.yml](../../src/main/resources/config/hunting_atlas.yml). Đặt lớp nền đặc ở Y nền, để trống từ Y chân trở lên đủ chiều cao trong bảng. Không dùng magma, không đặt đèn, cột hoặc lửa trong khoảng trống. Số đo là phần sinh bắt buộc tại tâm. Mở rộng thêm cho chiến đấu, đường né và điểm đứng cách tâm 31 khối trong sân. Nếu muốn giữ khả năng dịch tâm sinh tối đa 6 khối, thêm 6 khối mỗi phía và giữ cùng chiều cao trống.

| Tầng | Mã loài | X Y Z chân | Y nền | Nền tối thiểu | Cao trống |
|---|---|---|---:|---|---:|
| 1 | valthera_armored_warbear | -280 72 -320 | 71 | 5x5 | 4 |
| 1 | valthera_crimson_executioner | 340 72 -280 | 71 | 3x3 | 4 |
| 1 | valthera_gilded_warhound | -340 70 260 | 69 | 5x5 | 3 |
| 1 | valthera_wardstone_colossus | 260 72 320 | 71 | 5x5 | 5 |
| 2 | sylvaris_ancient_shellback | -420 70 -620 | 69 | 7x7 | 6 |
| 2 | sylvaris_archdruid_queen | 380 70 -650 | 69 | 7x7 | 6 |
| 2 | sylvaris_heartwood_hydra | -640 70 120 | 69 | 5x5 | 5 |
| 2 | sylvaris_verdant_stag_lord | 640 70 140 | 69 | 7x7 | 6 |
| 3 | khazdrumm_clockwork_sovereign | -420 62 -620 | 61 | 5x5 | 6 |
| 3 | khazdrumm_crystal_wyrm | 380 62 -650 | 61 | 7x7 | 6 |
| 3 | khazdrumm_forge_scorpion | -640 62 120 | 61 | 7x7 | 5 |
| 3 | khazdrumm_furnace_behemoth | 640 62 140 | 61 | 7x7 | 5 |
| 4 | drakgor_bone_leviathan | -420 66 -620 | 65 | 7x7 | 6 |
| 4 | drakgor_dread_scorpion | 380 66 -650 | 65 | 9x9 | 5 |
| 4 | drakgor_sabretooth_alpha | -640 66 120 | 65 | 9x9 | 4 |
| 4 | drakgor_warlord_chieftain | 640 66 140 | 65 | 5x5 | 6 |
| 5 | noctharis_belfry_leviathan | -420 70 -620 | 69 | 5x5 | 8 |
| 5 | noctharis_cathedral_reaper | 380 70 -650 | 69 | 11x11 | 6 |
| 5 | noctharis_dullahan_rider | -640 70 120 | 69 | 9x9 | 5 |
| 5 | noctharis_iron_ophanim | 640 70 140 | 69 | 7x7 | 6 |
| 6 | draconis_glacius_leviathan | -420 80 -620 | 79 | 17x17 | 7 |
| 6 | draconis_ignis_hydra | 380 80 -650 | 79 | 9x9 | 5 |
| 6 | draconis_obsidian_juggernaut | -640 80 120 | 79 | 13x13 | 7 |
| 6 | draconis_tempest_sovereign | 640 80 140 | 79 | 5x5 | 8 |
| 7 | aetherion_astral_sphinx | -420 108 -620 | 107 | 21x21 | 6 |
| 7 | aetherion_cosmic_orrery | 380 108 -650 | 107 | 11x11 | 7 |
| 7 | aetherion_fallen_archangel | -640 108 120 | 107 | 17x17 | 8 |
| 7 | aetherion_solaris_phoenix | 640 108 140 | 107 | 21x21 | 7 |

[Quy tắc chọn sân và giới hạn](QUEST_ROUTE.md) · [Số đo Paper](dens-paper.json)

Lượt thử đầu với nền cố định 9×9 dừng tại sân 2 tầng 5. Cathedral Reaper cần 11×11 và cao 6. Log gốc giữ ở `.runtime_sandbox/m4_dens/play/paper.log`. Hai lượt kế tiếp dùng cùng JAR và nền theo từng loài. Cả 28 đồng hồ từ 12.000 tick còn 11.850 tick sau restart khi đo lại. 16 bảng SQLite khớp dữ liệu đầu vào ở cả hai lần tắt. Sandbox offline không lấy được khóa Yggdrasil. Chưa xác minh xác thực online hay địa hình xây thật.
