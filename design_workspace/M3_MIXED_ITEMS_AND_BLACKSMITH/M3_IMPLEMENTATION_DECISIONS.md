# M3_IMPLEMENTATION_DECISIONS.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Date:** 2026-12-06

---

## 1. Locked Owner Decisions (`APPROVED` — Option Level)

| Code | Decision | Summary |
|---|---|---|
| `GIT-01` | **B** | Local-only; no Git push; packaging does not depend on Git. |
| `M3-Q01` | **A** | Independent SQLite Migration V3 (`V3ItemsAndEquipmentMigration`); NEVER touch `V1InitialSchemaMigration` or `V2CharacterResourcesMigration`. |
| `M3-Q02` | **A** | Remove `+0..+10` enhancement gameplay completely; preserve `enhancement_level` legacy column in DB for data safety; keep Stone Fusion `5:1`. |
| `M3-Q03` | **B** | Tier upgrade (`T1 -> T7`) has probabilistic failure and Pity system. |
| `M3-Q04` | **B** | Craft `T1` only via Material `A + B`; upgrade step-by-step from `T1` to `T7` using enhancement stones. |
| `M3-Q05` | **A** | Weapon Power replaces legacy base attack power (no double-counting). |
| `M3-Q06` | **B** | 12 weapon lines total (3 per class): Vanguard (`GREATSWORD`, `LONGSWORD`, `WARHAMMER`), Arcanist (`STAFF`, `GRIMOIRE`, `WAND`), Ranger (`LONGBOW`, `CROSSBOW`, `TWIN_DAGGERS`), Warden (`TOWER_MACE`, `HALBERD`, `RUNIC_BLADE`). |
| `M3-Q07` | **B** | Full scope: Weapons, Armor (`HELMET`, `CHESTPLATE`, `LEGGINGS`, `BOOTS`), Accessories (`RING`, `AMULET`), Repair, Rune Infusion, Broken Socket, and Set Bonus (`2/4/6`). |
| `M3-Q08` | **A** | Parallel code & 3D workflow: Pure-Java uses Bukkit-independent `placeholderKey`, `modelKey`, `armorLayerKey` strings; keep existing `LOCK` assets intact. |

---

## 2. Locked Master Blueprint Constants

- **Rarity Multipliers (EXACT):**
  - `COMMON` = `1.00`
  - `UNCOMMON` = `1.08`
  - `RARE` = `1.18`
  - `EPIC` = `1.32`
  - `LEGENDARY` = `1.50`
  - `MYTHIC` = `1.75`
- **Tiers:** `T1..T7` (`1..7`)
- **Runes:** `RUBY`, `SAPPHIRE`, `EMERALD`, `TOPAZ`, `AMETHYST`, `DIAMOND` (6 rune types)

---

## 3. Technical & Architectural Guardrails

- **Pure-Java Domain Layer:** `0` `import org.bukkit.*` / `io.papermc.*`, `0` `Thread.sleep`, `0` `System.currentTimeMillis()`, `0` `Statement.setQueryTimeout()`.
- **WP05-S5-EX-01:** Never name any production class or nested interface `*Test.class`.
- **SQLite Testing:** Use `@TempDir` isolated SQLite databases only; never touch `test_runtime_server/plugins/AshenRPG/ashen_realms.db`.

---

## 4. Google Drive Asset Folder Inventories (Reference for `M3_ASSET_INTEGRATION_CONTRACT.md`)

| Category | Description | Google Drive Folder ID | Intended Mapping Role |
|---|---|---|---|
| **Weapon Models** | `model vu khi` | `1yuLx29yWteESAWElRPmL5s95vualiuYl` | Maps to `AssetDescriptor.modelKey` / `placeholderKey` for the 12 weapon lines (`GREATSWORD`, `LONGSWORD`, `WARHAMMER`, `STAFF`, `GRIMOIRE`, `WAND`, `LONGBOW`, `CROSSBOW`, `TWIN_DAGGERS`, `TOWER_MACE`, `HALBERD`, `RUNIC_BLADE`) |
| **Models & Game UI** | `model + UI game` | `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN` | Maps to Blacksmith GUI textures, item/rune/stone icons, and general UI/model assets |
| **Armor Models** | `model giap` | `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7` | Maps to `AssetDescriptor.armorLayerKey` / `modelKey` for `HELMET`, `CHESTPLATE`, `LEGGINGS`, `BOOTS` |

> Note: These 3 Drive folder IDs are recorded here as the authoritative reference for authoring `M3_ASSET_INTEGRATION_CONTRACT.md` in Stage M3-S4.

---

## 5. Final M3 Governance State (Post-S4)

- **Option-Level Decisions (`9/9 APPROVED`):** `GIT-01=B`, `M3-Q01=A`, `M3-Q02=A`, `M3-Q03=B`, `M3-Q04=B`, `M3-Q05=A`, `M3-Q06=B`, `M3-Q07=B`, `M3-Q08=A`.
- **Numeric Economy Defaults (`P05..P08`):** Stored in `config/{items,runes,recipes,enhancement}.yml` tagged `# PROPOSED / PENDING_OWNER`; awaiting Owner sign-off via `M3_FINAL_OWNER_REVIEW.md`.
- **Local-Only & Baseline Preservation:** `GIT-01=B` (no Git push) and `BASE-08 B` (no live `server/` deploy) preserved; `server/plugins/AshenRPG.jar` & `test_runtime_server/plugins/AshenRPG/ashen_realms.db` untouched.
