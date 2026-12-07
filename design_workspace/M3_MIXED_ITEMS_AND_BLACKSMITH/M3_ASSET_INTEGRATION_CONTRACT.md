# M3_ASSET_INTEGRATION_CONTRACT.md

> **Project:** ASHEN REALMS: THE ETERNAL TOWER · Milestone 3 (`M3-CR-001`)
> **Decision Basis:** `M3-Q08 = Option A` (Parallel code & 3D workflow; placeholder Vanilla + `modelKey` / `armorLayerKey` strings; keep existing `LOCK` assets intact)
> **Date:** 2026-12-06

---

## 1. Google Drive Asset Folder Inventories (Authoritative Source References)

| Category | Label | Google Drive Folder ID | Target Domain Mapping |
|---|---|---|---|
| **Weapon Models** | `model vu khi` | `1yuLx29yWteESAWElRPmL5s95vualiuYl` | `AssetDescriptor.modelKey` / `placeholderKey` for the 12 weapon lines (`M3-Q06=B`) |
| **Models & Game UI** | `model + UI game` | `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN` | Blacksmith GUI textures (`#49352D` theme), rune/stone/material icons, shared UI models |
| **Armor Models** | `model giap` | `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7` | `AssetDescriptor.armorLayerKey` / `modelKey` for `HELMET`, `CHESTPLATE`, `LEGGINGS`, `BOOTS` |

---

## 2. Pure-Java to Paper Adapter Contract

- **Pure-Java Record (`com.ashenrealms.rpg.items.AssetDescriptor`):**
  - `placeholderKey` (required non-blank string; e.g., Vanilla material name)
  - `modelKey` (optional `NamespacedKey` string; e.g., `ashenrealms:<line>_t<1..7>`)
  - `armorLayerKey` (optional armor layer texture key; checked via `hasArmorLayer()`)
- **Paper Adapter (`com.ashenrealms.rpg.listeners.PaperAssetResolver`):**
  - `resolveMaterial(AssetDescriptor, Material fallback)` / `resolveMaterial(String placeholderKey, Material fallback)` — resolves Vanilla `Material` (excluding `AIR`, `CAVE_AIR`, `VOID_AIR`) without triggering `RegistryAccess` initialization in unit tests.
  - `resolveModelKey(AssetDescriptor)` / `resolveModelKey(String modelKey)` — resolves `Optional<NamespacedKey>` via `NamespacedKey.fromString(...)` when `hasCustomModel()` is true.

---

## 3. 8-Layer Asset Separation & `T1..T7` `modelKey` Contract

1. **8-Layer Separation:**
   - Layer 1: `UNARMED / LEGACY` (Vanilla baseline fallback; `4` default materials in `PaperHotbar` preserved)
   - Layer 2: `TUTORIAL` (`tutorial_blade` preserved)
   - Layer 3: `WEAPON_MODEL` (12 weapon lines × `T1..T7` via `modelKey`, sourced from `1yuLx29yWteESAWElRPmL5s95vualiuYl`)
   - Layer 4: `ARMOR_ITEM_MODEL` (`HELMET`, `CHESTPLATE`, `LEGGINGS`, `BOOTS` inventory icons via `modelKey`)
   - Layer 5: `ARMOR_EQUIPPED_LAYER` (equipped armor visual layer via `armorLayerKey`, sourced from `1cpDA2PWxVTotjYzawW2jOeeHNVO3TLs7`)
   - Layer 6: `ACCESSORY_ICON` (`RING`, `AMULET` inventory/GUI icons via `modelKey`)
   - Layer 7: `CONSUMABLE_MATERIAL_RUNE_STONE` (14 floor materials, `T1..T7` enhancement stones, 6 rune types via `modelKey`)
   - Layer 8: `UI_CHROME` (Blacksmith GUI tabs, buttons, status overlays, sourced from `14u1-TdOVs4ylOCmGvq6sRbYDzpTO7MUN`)

2. **`T1..T7` `modelKey` Naming Contract:**
   - Format: `ashenrealms:<category>/<line_or_id>_t<1..7>` (e.g., `ashenrealms:weapon/greatsword_t1` .. `ashenrealms:weapon/greatsword_t7`).
   - **No `+0..+10` model variants (`M3-Q02=A`):** Tier visual progression is strictly `T1..T7` (`7` tiers), with zero `+0..+10` model keys or overlays.
   - **Fallback Guarantee:** When a resourcepack asset is not yet mounted in the client/sandbox, `PaperAssetResolver.resolveMaterial` guarantees a valid Vanilla `placeholderKey` `Material` so gameplay and tests remain 100% functional.
