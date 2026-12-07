# M3_UX_87_R4_TECHNICAL_EXPORT_QA_REPORT.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#186`, `asset_workspace/m3_ux/r4/manifests/R4_PARSER_VERIFICATION_LOG.txt`, `R4_CLIENT_TEST_COMMANDS.txt`

---

## 1. Resource Pack Verification (`ASHEN_REALMS_M3_UX_S0_R4_PROTOTYPE_PACK.zip`)

- **Pack Format:** `46` (Minecraft Java 1.21.4)
- **File Count:** `254` files (`145` JSON/`.mcmeta` validated with `0` syntax errors, `0` missing refs)
- **Archive Integrity:** `zipfile.testzip() == None`
- **SHA-256:** `686f1f293ea8f3af5b860a3afba9db942125dad2ce48d8a704fb6945e0bad18b`
- **Asset Bounds & Textures:**
  - `14/14` `ashen:character/*` (`STATIC_DISPLAY_ONLY`) within `[-16, 32]` MC bounds & valid rotations.
  - `9/9` R4 pilot weapons within `[-16, 32]`.
  - `8/8` R4 armor items (`human_vanguard_t1`, `human_vanguard_t7`) + `16/16` `64x32` `humanoid/` & `16/16` `humanoid_leggings/` equipment textures (`alpha=0` face cutouts verified, `0` checkerboards).
  - `31/31` preserved R3.1 `64x64` skill icons + `7` overlays + `18` `ashen:bronze` tooltip sprites.

## 2. Test Datapack & Paper 1.21.4 Sandbox Verification (`ASHEN_REALMS_M3_UX_S0_R4_TEST_DATAPACK.zip`)

- **Pack Format:** `61` (`9` files, `testzip() == None`)
- **SHA-256:** `593759cbb0b6a3785f19b620767006dace8e28ddb4ac2ae8cb51aa42c687b7f3`
- **Functions Verified (`8/8` loaded & executed, `0` parse errors in isolated Paper 1.21.4 headless sandbox with `0` plugins):**
  - `ashen_r3:ping`, `ashen_r3:weapons` (9), `ashen_r3:armor` (8), `ashen_r3:characters` (14), `ashen_r3:skills` (31), `ashen_r3:tooltips_all` (31 Vietnamese `ashen:bronze` tooltips), `ashen_r3:spawn_character_gallery` (non-overlapping 6.0m Race bays / 2.2m M-F / staggered labels, `tag=ashen_r4_gallery`), `ashen_r3:clear_gallery` (kills ONLY `tag=ashen_r4_gallery` and `tag=ashen_r3_gallery`).
- **Live Client Status:** `CLIENT_TEST_PENDING` (not yet run in a live Minecraft 1.21.4 client).
