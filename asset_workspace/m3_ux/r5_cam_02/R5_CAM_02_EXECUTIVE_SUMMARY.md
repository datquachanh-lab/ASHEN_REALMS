# R5-CAM-02 Executive Summary

**Result: client integration is conditionally feasible as an architecture, but a prototype is required before full implementation. No camera fix was implemented in this research phase.** The proposed client name `ASHEN REALMS Client Companion` and technical ID `ashen_client` remain provisional.

| Problem | Evidence now | Architecture response | Remaining gate |
|---|---|---|---|
| P01 custom geometry blocks first person | R5-CAM-01 screenshots; owner `selfhide` clears stationary view | Read actual 1.21.4 perspective and filter only exact owner BetterModel display IDs locally | Exact IDs, same-frame hook, movement and other-entity proof |
| P02 Vanilla hands/held items disappear | R5-CAM-01 client comparison; BetterModel original metadata invisibility/equipment blanking confirmed | Preserve true owner hand/item path through narrow bridge correction; third-person duplicate Vanilla body filtered locally if needed | Exact client hand branch and owner-only correction unproven |
| P03 selected hotbar item disappears | BetterModel 2.2.0 bytecode rewrites owner selected/offhand/armor container slots to `EMPTY_ITEM` | Restore normal server-authoritative inventory synchronization, never fake client items | Packet order, shared-list aliasing and safe repair proof |
| P04 F5 does not change server tracker state | Existing `hide/show` lacks client perspective; Yarn perspective API verified | Local render decision from `GameOptions.getPerspective()`, including remapped control | Actual render hook and rapid switch runtime proof |

Architecture A (client-only filter) is incomplete because the server withholds item data. Architecture C (perspective signal + server hide/show) is incomplete for hands/hotbar and adds network latency. Architecture B (companion plus narrow Paper bridge, with local perspective filtering) is the **conditional recommendation**. The bridge needs source/prototype proof before any claim of full correctness.

The provisional toolchain is Minecraft 1.21.4 / Java 21 / Loader 0.16.9 / Loom 1.9.2 / Yarn 1.21.4+build.8 / Fabric API 0.119.2+1.21.4 / Gradle 8.11.1. Each artifact/version surface was researched; the combined tuple was not compiled or installed. The 36-case future matrix is specified, with zero runtime cases executed. Two-client isolation, no duplicate body, hand restoration and unmodded fallback remain open.

Protected baseline check: all 435 files in the R5.4.3.1 manifest match their stored hashes, including 76 original visual references, 14 character identities and R5.4.2 assets. The historical JAR matches `26EBEB84831FCAD2CEAA8A78E52136D281E541FA2AB8A9981A98B8487EA175B1`. No production source/POM/JAR or Resource Pack was changed. No build, dependency installation, runtime test, Git commit/push or production integration was performed.

Six Owner choices remain `PENDING_OWNER`. See the decision package and independent review before authorizing a limited 02A/02B/P0 prototype. Full implementation readiness is `NOT_READY`; technical freeze and artistic lock remain not granted.
