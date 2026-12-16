# ASHEN REALMS: THE ETERNAL TOWER
## M4 CUSTOM MOB ECOSYSTEM — OWNER LOCK & CODEX HANDOVER MANIFEST (161 / 161 MODELS)

- **Lock Date:** 2026-12-17
- **Approval Status:** **OWNER LOCKED (Art Direction + Silhouettes + 1,463 Animations + Movement/Skill/Boss Mechanics)**
- **Engine Target:** Paper `1.21.4` (Java 21) + BetterModel `2.2.0` (Blockbench `.bbmodel 4.10`, `128×128` nearest-neighbor pixel-art atlases)
- **Verification Proof:** All **161 / 161 `.bbmodel`** files compiled cleanly in BetterModel `2.2.0` (`build.zip = 9,933,534 bytes`, `13,599` entries, `bad = None`, `0` errors).

---

## 1. Complete 7-World Inventory (161 Models · 1,463 Clips)

| World | Folder (`asset_workspace/m4_mobs/...`) | Theme & Materials | Normal | Elite | Mini Boss | World Guardian | Total | Clips | Status |
| :-: | :--- | :--- | :-: | :-: | :-: | :-: | :-: | :-: | :---: |
| **W01** | `world_01_valthera/` | Medieval High Fantasy (steel, leather, timber, fur) | 12 | 6 | 4 | 1 (`#23 The Fallen Guardian`) | **23** | **209** | **OWNER LOCKED** |
| **W02** | `world_02_sylvaris/` | Ancient Nature Fantasy (bark, moss, amber, spirit crystal) | 12 | 6 | 4 | 1 (`#23 Ancient Forest Warden`) | **23** | **209** | **OWNER LOCKED** |
| **W03** | `world_03_khazdrumm/` | Runic Forge Fantasy (blackstone, bronze, lava, gemstones) | 12 | 6 | 4 | 1 (`#23 The Iron Colossus`) | **23** | **209** | **OWNER LOCKED** |
| **W04** | `world_04_drakgor/` | Primal Tribal Fantasy (bone, fangs, hides, sandstone) | 12 | 6 | 4 | 1 (`#23 Khor-Vakh, Chimera-Titan`) | **23** | **209** | **OWNER LOCKED** |
| **W05** | `world_05_noctharis/` | Gothic Dark Fantasy (corroded iron, ossuary bone, soul-fire) | 12 | 6 | 4 | 1 (`#23 The Veiled Prophet`) | **23** | **209** | **OWNER LOCKED** |
| **W06** | `world_06_draconis/` | Draconic Elemental Fantasy (dragon scales, obsidian, crystals) | 12 | 6 | 4 | 1 (`#23 Ignarion, Crimson Dragon Lord`) | **23** | **209** | **OWNER LOCKED** |
| **W07** | `world_07_aetherion/` | Divine Astral Fantasy (ivory marble, white-gold, starlight) | 12 | 6 | 4 | 1 (`#23 Aetherion, Celestial Sovereign`) | **23** | **209** | **OWNER LOCKED** |
| **ALL** | **`asset_workspace/m4_mobs/`** | **7 Independent Worlds** | **84** | **42** | **28** | **7** | **161** | **1,463** | **100% LOCKED** |

---

## 2. Standard Directory Layout per World (For Codex Integration)

Each `world_0X_*/` directory contains:
- `bbmodel/*.bbmodel`: **23 production-ready BetterModel 2.2.0 models**, each with embedded `128×128` texture atlas and full animation clips (`idle`, `walk`, `run`, `hurt`, `death`, `spawn/leap`, `attack`, `skill_1`, `skill_2`, plus 4 bespoke Mini Boss skill clips and 8 bespoke 3-phase World Guardian clips).
- `textures/*_128.png`: Source `128×128` organic pixel-art texture atlases.
- `renders/<mob_id>/`: 4-view orthographic/hero renders (`front`, `side`, `back`, `three_quarter`, `qa_sheet`) + 23-mob overview grids.
- `scripts/`: Deterministic Python/Blender 5.3.1 build, animation, and validation scripts.
- `WORLD_0X_*_MOVEMENT_SKILL_AND_BOSS_MECHANICS.md`: Full gameplay design spec (basic attacks, skills, Mini Boss unique mechanics, 3-phase World Guardian fights, Soulslike Dodge i-frame counterplay, Poise break windows, Dynamic Boss Scaling 1–5 players).

---

## 3. Codex Integration Notes

1. **BetterModel Deployment:** Copy all `161` files matching `asset_workspace/m4_mobs/world_0*/bbmodel/*.bbmodel` into `plugins/BetterModel/models/` and run `/bm reload` (or server boot) to compile the server Resource Pack (`build.zip`).
2. **Dynamic Spawn Weights (Master Design V1.0 Baseline):**
   - Outside Safe Zone: `Normal = 95.5%`, `Elite = 4.0%`, `Mini Boss = 0.5%` (with per-zone entity cap & Mini Boss cooldown).
   - `World Guardian (#23)` spawns exclusively inside each world's dedicated Boss Arena via Challenge Key.
3. **Combat Authority Rule:** BetterModel handles 3D rendering and animation clip playback ONLY; `AshenRPG` remains the sole authoritative engine for HP, Damage, Poise/Stagger, Zero-RNG Dodge (`0.4s` i-frames, `25 STA` / `22.5 STA` Umbrakin), Cooldowns, Loot, and Floor Seal progression.
4. **Scope Guardrail:** This LOCK commits assets and design specs strictly inside `asset_workspace/m4_mobs/`. No changes were made to `src/`, `MASTER_BLUEPRINT.md`, or `asset_workspace/m3_ux/`.
