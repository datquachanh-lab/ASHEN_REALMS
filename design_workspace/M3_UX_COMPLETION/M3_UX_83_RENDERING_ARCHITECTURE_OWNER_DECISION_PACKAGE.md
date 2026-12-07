# M3_UX_83_RENDERING_ARCHITECTURE_OWNER_DECISION_PACKAGE.md

**Milestone:** M3-UX-S0 (Revision R4)  
**Source Evidence:** `board:#170`, `asset_workspace/m3_ux/r4/manifests/R4_RENDERING_ARCHITECTURE_DECISION.json`  
**Status:** `OPEN_DECISION` (`PENDING_OWNER_APPROVAL_AND_LIVE_VALIDATION`)

---

## 1. Decision Context

Vanilla Minecraft Java 1.21.4 (`pack_format 46`) natively supports custom 3D handheld items, 3D helmets, 2D `64x32` worn armor textures, 64x64 skill icons, and `ashen:bronze` tooltips — **but cannot render custom 3D race geometry (wings, horns, tails) or 3D worn chest/leg/boot armor on live players**.

## 2. Six-Option Evaluation Summary (16 Criteria)

| Option | Architecture | Vanilla Client | 3D Player Race / Worn Armor | License / Cost | Assessment |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A** | Native 1.21.4 Resource Pack (`items/*.json`, `equipment/*.json`, `tooltip_style`) | 100% Vanilla | Not Supported (Helmet slot & 2D `64x32` armor only) | `$0` / Mojang EULA | **Verified Baseline** for weapons, 3D helmets, 2D armor, skills, tooltips |
| **B** | Server-Side Display Entities (`item_display` + PacketEvents 2.x) | 100% Vanilla | Brittle / Manual matrix & self-culling re-engineering | `$0` / GPL-3.0-only | **Rejected** (high engineering friction + GPL-3.0 copyleft) |
| **C** | **BetterModel 2.2.0** (Paper 1.21.4 + Java 21, `.bbmodel` 4.10) | 100% Vanilla | Supported via `.bbmodel` player/mob rigs & bone armor | `$0` / MIT | **Strongest 3D Candidate** (requires Java 21-pinned v2.2.0; v3.x requires Java 25) |
| **D** | ModelEngine 4 (MythicCraft) | 100% Vanilla | Supported, but `hidearmor=true` breaks Elytra & `seeself` lags | `~$18.99` Proprietary | **Disfavored** (proprietary lock-in + Elytra/self-view issues) |
| **E** | ItemsAdder / Oraxen / Nexo / CraftEngine / AnimatedJava | 100% Vanilla | Does not solve live player 3D race/armor rigs natively | Paid / Mixed | **Insufficient** for player replacement |
| **F** | Client-Side Mods (GeckoLib / Figura / CPM) | Breaks Vanilla | Full 3D rigs & animations | MIT / LGPL | **Comparison Only** (violates 100% vanilla client requirement) |

## 3. Open Owner Decision (`OPEN_DECISION`)

- **Candidate Choice:** **Hybrid Architecture (Option A + Option C: BetterModel 2.2.0)** vs. **Pure Option A Scope** (accepting `64x32` 2D worn armor + `STATIC_DISPLAY_ONLY` character previews).
- **Recommended Validation Experiments (if Hybrid Option A+C is approved):**
  - `EXP-01`: BetterModel 2.2.0 startup & `build.zip` compilation check on Paper 1.21.4 + Java 21.
  - `EXP-02`: `.bbmodel` (4.10) conversion & 1st-person self-view / armor-swap test on 1 pilot race (`umbrakin_female`).
  - `EXP-03`: Multiplayer sync, relog, and world-change lifecycle check.
