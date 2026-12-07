---
name: bettermodel-integration
description: Configure, validate, and troubleshoot BetterModel 2.2.0 on Paper 1.21.4 (Java 21) for ASHEN REALMS: THE ETERNAL TOWER. Covers .bbmodel loading, Resource Pack generation (build.zip), and Java 21 compatibility constraints.
license: MIT
compatibility: Paper 1.21.4 (V1_21_R3), Java 21 (BetterModel 2.2.0).
metadata:
  author: ashen-realms
  version: "1.0.0"
---

# BetterModel Integration (Paper 1.21.4 + Java 21)

Use this skill when testing or integrating `.bbmodel` entities, bosses, NPCs, or player attachments with **BetterModel** on Paper 1.21.4.

## Verified Version Constraint (CRITICAL)
- **Use BetterModel `2.2.0` (`BetterModel-2.2.0-paper.jar`)** for **Java 21 + Paper 1.21.4 (`V1_21_R3`)**.
- **Do NOT use BetterModel `3.0.0–3.8.0` on Java 21**: their class files are compiled with `MajorVersion=69` (**Java 25**), which will fail with `UnsupportedClassVersionError` on JDK 21.

## Sandbox & Resource Pack Workflow
- Place `.bbmodel` files (`format_version: "4.10"`, `model_format: "bedrock"`) in `plugins/BetterModel/models/`.
- BetterModel compiles models into `plugins/BetterModel/build.zip` (`generate-modern-model: true` for `>= 1.21.4`).
- During debugging, set `debug.exception: true` and `pack.use-obfuscation: false` in `plugins/BetterModel/config.yml` so generated model JSONs and textures can be inspected inside `build.zip`.

## Verification Rules
- Never declare BetterModel integration `PASS` on startup logs alone.
- Distinguish **Server-side Load/Reload** (`bettermodel reload`, `build.zip` inspection) from **In-Game Client Rendering & Multiplayer Sync** (`MANUAL OWNER TEST REQUIRED` when no Minecraft Client is attached).
