# R5_RESOURCE_PACK_COMPATIBILITY_REPORT.md

**Milestone:** M3-UX-S0 (Revision R5)  
**Source Evidence:** `board:#204`, `asset_workspace/m3_ux/r5/scripts/compose_r5_pack.py`, `R5_RUNTIME_AND_PERFORMANCE_METRICS.json`  
**QA Status (`RESOURCE_PACK_COMPATIBILITY_QA`):** `PASS` (`0` collisions, `testzip()==None`, `pack_format: 46`) | **Client Rendering (`REAL_CLIENT_QA`):** `PENDING`

---

## 1. Merged Prototype Pack Specification

`asset_workspace/m3_ux/r5/scripts/compose_r5_pack.py` merges BetterModel 2.2.0's generated `build.zip` (`3,039,947` bytes, `6,287` entries) with `prototype_pack_r4/` (`253` R4 entries) into a single Minecraft Java `1.21.4` resource pack:

| Property | Verified Value |
| :--- | :--- |
| **Output Archive** | `ASHEN_REALMS_M3_UX_S0_R5_BETTERMODEL_PROTOTYPE_PACK.zip` |
| **Size** | `3,739,633` bytes |
| **Total Entries** | `6,540` (`6,286` BetterModel + `253` R4 + `1` merged `pack.mcmeta`) |
| **Path Collisions** | `0` |
| **ZIP Integrity (`testzip()`)** | `None` (0 corrupt entries) |
| **Pack Format & Overlays** | `pack_format: 46` with merged overlays |
| **SHA-256** | `fe43f6b91c62c541c177462446a7971317780f1c96979090af03bc3201799a7b` |
| **SHA-1** | `8d2f7c7d372fab8980f79d2b2feb24f698ebf415` |

---

## 2. Preserved R4 Content Inside Merged R5 Pack

- All `253` R4 resource pack entries (9 reformed Pilot weapons, 31 preserved 64x64 skill icons + 7 overlays, 31 native `1.21.4` `ashen:bronze` tooltips, 8 Human Vanguard T1/T7 armor items + `64x32` worn textures, and UI textures) remain intact alongside BetterModel's `6,286` generated model/item/atlas entries with `0` namespace or path conflicts.
